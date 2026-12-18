package dev.animecombat.core.unlock;

import dev.animecombat.core.content.CatalystDef;
import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.UnlockPath;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.gate.Denial;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatCalculator;
import dev.animecombat.core.stat.StatShortfall;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;

public final class UnlockService {
   private final ContentRegistry registry;
   private final StatCalculator stats;

   public UnlockService(ContentRegistry registry, StatCalculator stats) {
      this.registry = registry;
      this.stats = stats;
   }

   public UnlockResult applyCatalyst(CharacterSlot slot, ContentId catalystId) {
      CatalystDef c = this.registry.catalyst(catalystId).orElse(null);
      if (c == null) {
         return new UnlockResult(UnlockResult.Status.UNKNOWN, List.of(), new Denial.Unknown(ContentType.CATALYST, catalystId).feedback());
      } else {
         List<StatShortfall> shortfalls = c.requirements().check(this.stats.effective(slot));
         if (!shortfalls.isEmpty()) {
            List<Feedback> fb = new ArrayList<>();
            fb.add(Feedback.error("animecombat.feedback.unlock.catalyst_requirements", c.id()));
            shortfalls.forEach(s -> fb.addAll(new Denial.Stats(s).feedback()));
            return new UnlockResult(UnlockResult.Status.REQUIREMENTS_UNMET, List.of(), fb);
         } else {
            return this.unlockAll(slot, c.unlocks());
         }
      }
   }

   public UnlockResult grant(CharacterSlot slot, UnlockTarget target) {
      return this.unlockAll(slot, List.of(target));
   }

   public UnlockResult grantPowerWithEverything(CharacterSlot slot, ContentId powerId) {
      PowerDef p = this.registry.power(powerId).orElse(null);
      if (p == null) {
         return new UnlockResult(UnlockResult.Status.UNKNOWN, List.of(), new Denial.Unknown(ContentType.POWER, powerId).feedback());
      } else {
         List<UnlockTarget> targets = new ArrayList<>();
         targets.add(p.target());
         p.abilities().forEach(a -> targets.add(a.target()));
         p.modes().forEach(m -> targets.add(m.target()));
         return this.unlockAll(slot, targets);
      }
   }

   public UnlockResult unlockAll(CharacterSlot slot, List<UnlockTarget> requested) {
      List<UnlockTarget> targets = requested.stream().sorted().distinct().toList();

      for (UnlockTarget t : targets) {
         if (!this.registry.exists(t)) {
            return new UnlockResult(UnlockResult.Status.UNKNOWN, List.of(), new Denial.Unknown(t.type(), t.id()).feedback());
         }
      }

      Set<UnlockTarget> batch = new HashSet<>(targets);

      for (UnlockTarget tx : targets) {
         for (UnlockTarget pre : this.prerequisites(tx)) {
            if (!slot.isUnlocked(pre) && !batch.contains(pre)) {
               return new UnlockResult(
                  UnlockResult.Status.MISSING_PREREQUISITE,
                  List.of(),
                  List.of(Feedback.error("animecombat.feedback.unlock.missing_prerequisite", tx.id(), pre.type(), pre.id()))
               );
            }
         }
      }

      List<UnlockTarget> fresh = targets.stream().filter(tx -> !slot.isUnlocked(tx)).toList();
      if (fresh.isEmpty()) {
         return new UnlockResult(UnlockResult.Status.NOTHING_NEW, List.of(), List.of(Feedback.info("animecombat.feedback.unlock.nothing_new")));
      } else {
         List<Feedback> fb = new ArrayList<>();

         for (UnlockTarget tx : fresh) {
            slot.addUnlock(tx);
            fb.add(Feedback.success("animecombat.feedback.unlock.unlocked", tx.type(), tx.id()));
         }

         return new UnlockResult(UnlockResult.Status.UNLOCKED, fresh, fb);
      }
   }

   public List<UnlockTarget> prerequisites(UnlockTarget target) {
      return switch (target.type()) {
         case ABILITY -> (List)this.registry.ability(target.id()).map(a -> List.of(UnlockTarget.power(a.powerId()))).orElse(List.of());
         case MODE -> (List)this.registry.mode(target.id()).map(m -> {
            List<UnlockTarget> out = new ArrayList<>();
            out.add(UnlockTarget.power(m.powerId()));
            this.registry.power(m.powerId()).flatMap(p -> p.modeStage(m.stage() - 1)).ifPresent(prev -> out.add(prev.target()));
            return out;
         }).orElse(List.of());
         default -> List.of();
      };
   }

   public LockStatus lockStatus(CharacterSlot slot, UnlockTarget target) {
      Optional<? extends Lockable> entry = this.registry.lockable(target);
      UnlockPath path = entry.map(Lockable::unlockPath).orElse(UnlockPath.NONE);
      List<LockStatus.StageStatus> stages = path.stages()
         .stream()
         .map(s -> new LockStatus.StageStatus(s, Math.min(s.count(), slot.milestones().count(s.milestone()))))
         .toList();
      Optional<UnlockTarget> missing = this.prerequisites(target).stream().filter(p -> !slot.isUnlocked(p)).findFirst();
      return new LockStatus(
         target, slot.isUnlocked(target), stages, missing, this.registry.catalystsUnlocking(target), this.registry.rewardSourcesUnlocking(target)
      );
   }

   public List<UnlockTarget> revoke(CharacterSlot slot, UnlockTarget target) {
      List<UnlockTarget> removed = new ArrayList<>();
      if (slot.removeUnlock(target)) {
         removed.add(target);
      }

      if (target.type() == ContentType.POWER) {
         this.registry.power(target.id()).ifPresent(p -> {
            p.abilities().forEach(a -> {
               if (slot.removeUnlock(a.target())) {
                  removed.add(a.target());
               }
            });
            p.modes().forEach(m -> {
               if (slot.removeUnlock(m.target())) {
                  removed.add(m.target());
               }
            });
         });
      } else if (target.type() == ContentType.MODE) {
         this.registry
            .mode(target.id())
            .flatMap(m -> this.registry.power(m.powerId()).map(p -> p.modes().stream().filter(x -> x.stage() > m.stage()).toList()))
            .orElse(List.of())
            .forEach(m -> {
               if (slot.removeUnlock(m.target())) {
                  removed.add(m.target());
               }
            });
      }

      for (UnlockTarget r : removed) {
         switch (r.type()) {
            case ABILITY:
               slot.unbindAbility(r.id());
            case MODE:
            default:
               break;
            case POWER:
               slot.loadout().power().filter(r.id()::equals).ifPresent(x -> slot.equipPower(null));
               break;
            case FIGHTING_STYLE:
               slot.loadout().style().filter(r.id()::equals).ifPresent(x -> slot.equipStyle(null));
         }
      }

      return removed;
   }
}
