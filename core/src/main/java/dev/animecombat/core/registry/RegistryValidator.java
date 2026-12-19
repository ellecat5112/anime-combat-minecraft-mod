package dev.animecombat.core.registry;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.content.QuestlineDef;
import dev.animecombat.core.content.Reward;
import dev.animecombat.core.content.UnlockPath;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.stat.StatDef;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.stat.StatRequirements;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.Map.Entry;
import java.util.function.Function;

final class RegistryValidator {
   private final ContentRegistry.Builder b;
   private final Set<ValidationIssue> issues = new LinkedHashSet<>();
   private boolean changed;

   RegistryValidator(ContentRegistry.Builder builder) {
      this.b = builder;
   }

   List<ValidationIssue> run() {
      this.validateStats();
      this.validateResources();
      int guard = 0;

      do {
         this.changed = false;
         this.removeIf(this.b.buffs, ContentType.BUFF, buff -> this.modifierErrors(buff.modifiers()));
         this.validatePowers();
         this.validateStyles();
         this.validateWeapons();
         this.validateCatalysts();
         this.validateQuests();
         this.validateQuestlines();
         this.validateMilestoneDefs();
         this.removeQuestCycles();
         if (++guard > 1000) {
            throw new IllegalStateException("Validation did not converge");
         }
      } while (this.changed);

      this.validateRaces();
      this.warnUnreachable();
      return new ArrayList<>(this.issues);
   }

   private void validateRaces() {
      for (dev.animecombat.core.content.RaceDef r : this.b.races.values()) {
         for (String e : this.modifierErrors(r.modifiers())) {
            this.issues.add(ValidationIssue.warning(ContentType.RACE, r.id(), e));
         }

         for (ContentId p : r.powers()) {
            if (!this.b.powers.containsKey(p)) {
               this.issues.add(ValidationIssue.warning(ContentType.RACE, r.id(), "Unknown racial power " + p));
            }
         }

         for (ContentId p : r.transformations()) {
            PowerDef def = this.b.powers.get(p);
            if (def == null) {
               this.issues.add(ValidationIssue.warning(ContentType.RACE, r.id(), "Unknown transformation " + p));
            } else if (def.modes().isEmpty()) {
               this.issues.add(ValidationIssue.warning(ContentType.RACE, r.id(), "Transformation " + p + " has no mode stages"));
            }
         }
      }
   }

   private void validateStats() {
      Iterator<StatDef> it = this.b.stats.values().iterator();

      while (it.hasNext()) {
         StatDef s = it.next();
         if (s.min() > s.max() || s.defaultBase() < s.min() || s.defaultBase() > s.max()) {
            this.issues
               .add(
                  ValidationIssue.error(
                     ContentType.STAT, s.id(), "Require min <= default_base <= max (got " + s.min() + ", " + s.defaultBase() + ", " + s.max() + ")"
                  )
               );
            it.remove();
         }
      }
   }

   private void validateResources() {
      this.removeIf(this.b.resources, ContentType.RESOURCE, r -> {
         List<String> errs = new ArrayList<>();
         if (!this.b.stats.containsKey(r.stat())) {
            errs.add("Linked stat " + r.stat() + " does not exist");
         }

         if (r.base() < 0.0 || r.perPoint() < 0.0 || r.regenPerSecond() < 0.0 || r.regenDelayTicks() < 0 || r.gainOnHit() < 0.0 || r.gainOnHurt() < 0.0) {
            errs.add("Resource numbers must be >= 0");
         }

         return errs;
      });
   }

   private void validatePowers() {
      Set<ContentId> seen = new HashSet<>();
      Map<ContentId, PowerDef> rebuilt = new HashMap<>();
      Iterator<PowerDef> it = this.b.powers.values().iterator();

      while (it.hasNext()) {
         PowerDef p = it.next();
         List<String> errs = new ArrayList<>(this.requirementErrors(p.requirements()));
         errs.addAll(this.pathErrors(p.unlockPath()));
         if (!errs.isEmpty()) {
            this.reject(ContentType.POWER, p.id(), errs);
            it.remove();
            this.changed = true;
         } else {
            List<ModeStageDef> modes = new ArrayList<>();

            for (ModeStageDef m : p.modes()) {
               List<String> mErr = new ArrayList<>(this.requirementErrors(m.requirements()));
               mErr.addAll(this.modifierErrors(m.modifiers()));
               mErr.addAll(this.pathErrors(m.unlockPath()));
               if (!seen.add(m.id())) {
                  mErr.add("Id is declared more than once");
               }

               if (!mErr.isEmpty()) {
                  this.reject(ContentType.MODE, m.id(), mErr);
                  p.modes()
                     .subList(m.stage(), p.modes().size())
                     .forEach(later -> this.reject(ContentType.MODE, later.id(), List.of("Removed because an earlier stage of " + p.id() + " is invalid")));
                  break;
               }

               modes.add(m);
            }

            List<AbilityDef> abilities = new ArrayList<>();

            for (AbilityDef a : p.abilities()) {
               List<String> aErr = new ArrayList<>(this.requirementErrors(a.requirements()));
               aErr.addAll(this.costErrors(a.costs()));
               aErr.addAll(this.pathErrors(a.unlockPath()));
               if (!seen.add(a.id())) {
                  aErr.add("Id is declared more than once");
               }

               if (a.modeStage() > modes.size()) {
                  aErr.add("Mode skill needs stage " + a.modeStage() + " but " + p.id() + " has " + modes.size());
               }

               if (aErr.isEmpty()) {
                  abilities.add(a);
               } else {
                  this.reject(ContentType.ABILITY, a.id(), aErr);
               }
            }

            if (abilities.size() != p.abilities().size() || modes.size() != p.modes().size()) {
               rebuilt.put(p.id(), p.withAbilities(abilities).withModes(modes));
               this.changed = true;
            }

            if (abilities.isEmpty()) {
               this.issues.add(ValidationIssue.warning(ContentType.POWER, p.id(), "Power has no valid skills"));
            }
         }
      }

      this.b.powers.putAll(rebuilt);
   }

   private void validateStyles() {
      this.removeIf(this.b.styles, ContentType.FIGHTING_STYLE, s -> {
         List<String> errs = new ArrayList<>(this.requirementErrors(s.requirements()));
         errs.addAll(this.modifierErrors(s.passives()));
         errs.addAll(this.pathErrors(s.unlockPath()));

         for (FightingStyleDef.ComboDef c : s.combos()) {
            this.requirementErrors(c.requirements()).forEach(e -> errs.add("combo '" + c.key() + "': " + e));
         }

         return errs;
      });
   }

   private void validateWeapons() {
      this.removeIf(this.b.weapons, ContentType.WEAPON, w -> {
         List<String> errs = new ArrayList<>(this.requirementErrors(w.requirements()));
         errs.addAll(this.pathErrors(w.unlockPath()));
         if (w.items().isEmpty()) {
            errs.add("Weapon matches no items");
         }

         for (WeaponDef.Synergy s : w.synergies()) {
            errs.addAll(this.modifierErrors(s.statBonus()));
            if (!this.targetExists(s.with())) {
               this.issues.add(ValidationIssue.warning(ContentType.WEAPON, w.id(), "Synergy references unknown " + s.with()));
            }
         }

         return errs;
      });
   }

   private void validateCatalysts() {
      this.removeIf(this.b.catalysts, ContentType.CATALYST, c -> {
         List<String> errs = new ArrayList<>(this.requirementErrors(c.requirements()));
         if (c.unlocks().isEmpty()) {
            errs.add("Catalyst unlocks nothing");
         }

         for (UnlockTarget t : c.unlocks()) {
            if (!this.targetExists(t)) {
               errs.add("Unlock target " + t + " does not exist");
            }
         }

         return errs;
      });
   }

   private void validateQuests() {
      this.removeIf(this.b.quests, ContentType.QUEST, q -> {
         List<String> errs = new ArrayList<>(this.requirementErrors(q.requirements()));

         for (ContentId pre : q.prerequisites()) {
            if (!this.b.quests.containsKey(pre)) {
               errs.add("Prerequisite quest " + pre + " does not exist");
            }
         }

         for (QuestDef.Objective o : q.objectives()) {
            if (o.type().equals(ObjectiveTypes.REACH_STAT)) {
               ContentId stat = o.target() == null ? null : ContentId.tryParse(o.target()).orElse(null);
               if (stat == null || !this.b.stats.containsKey(stat)) {
                  errs.add("Objective '" + o.key() + "' reaches unknown stat " + o.target());
               }
            }
         }

         errs.addAll(this.rewardErrors(q.rewards()));
         return errs;
      });
   }

   private void validateQuestlines() {
      Map<ContentId, ContentId> owner = new HashMap<>();
      this.removeIf(this.b.questlines, ContentType.QUESTLINE, ql -> {
         List<String> errs = new ArrayList<>(this.requirementErrors(ql.requirements()));

         for (ContentId step : ql.steps()) {
            if (!this.b.quests.containsKey(step)) {
               errs.add("Step quest " + step + " does not exist");
            } else {
               ContentId prev = owner.putIfAbsent(step, ql.id());
               if (prev != null && !prev.equals(ql.id())) {
                  errs.add("Quest " + step + " is already a step of questline " + prev);
               }
            }
         }

         errs.addAll(this.rewardErrors(ql.rewards()));
         return errs;
      });
   }

   private void validateMilestoneDefs() {
      this.removeIf(this.b.bosses, ContentType.BOSS, d -> this.rewardErrors(d.rewards()));
      this.removeIf(this.b.structures, ContentType.STRUCTURE, d -> this.rewardErrors(d.rewards()));
      this.removeIf(this.b.crafts, ContentType.CRAFT, d -> {
         List<String> errs = new ArrayList<>(this.rewardErrors(d.rewards()));
         if (d.catalyst() != null && !this.b.catalysts.containsKey(d.catalyst())) {
            errs.add("Craft matches unknown catalyst " + d.catalyst());
         }

         return errs;
      });
   }

   private void removeQuestCycles() {
      Map<ContentId, Set<ContentId>> deps = new LinkedHashMap<>();
      this.b.quests.values().forEach(q -> deps.put(q.id(), new LinkedHashSet<>(q.prerequisites())));

      for (QuestlineDef ql : this.b.questlines.values()) {
         for (int i = 1; i < ql.steps().size(); i++) {
            Set<ContentId> d = deps.get(ql.steps().get(i));
            if (d != null) {
               d.add(ql.steps().get(i - 1));
            }
         }
      }

      Set<ContentId> done = new HashSet<>();
      Set<ContentId> inCycle = new LinkedHashSet<>();

      for (ContentId id : deps.keySet()) {
         this.findCycles(id, deps, new LinkedHashSet<>(), done, inCycle);
      }

      for (ContentId id : inCycle) {
         this.reject(ContentType.QUEST, id, List.of("Circular quest prerequisites (including questline order)"));
         this.b.quests.remove(id);
         this.changed = true;
      }
   }

   private void findCycles(ContentId id, Map<ContentId, Set<ContentId>> deps, LinkedHashSet<ContentId> path, Set<ContentId> done, Set<ContentId> inCycle) {
      if (!done.contains(id)) {
         if (!path.add(id)) {
            boolean collecting = false;

            for (ContentId p : path) {
               if (p.equals(id)) {
                  collecting = true;
               }

               if (collecting) {
                  inCycle.add(p);
               }
            }
         } else {
            for (ContentId pre : deps.getOrDefault(id, Set.of())) {
               this.findCycles(pre, deps, path, done, inCycle);
            }

            path.remove(id);
            done.add(id);
         }
      }
   }

   private void warnUnreachable() {
      ContentRegistry reg = new ContentRegistry(this.b);

      for (Lockable l : reg.allLockables()) {
         if (l.unlockPath().isEmpty() && reg.catalystsUnlocking(l.target()).isEmpty() && reg.rewardSourcesUnlocking(l.target()).isEmpty()) {
            this.issues.add(ValidationIssue.warning(l.type(), l.id(), "Nothing unlocks this (no unlock path, catalyst or reward)"));
         }
      }
   }

   private List<String> rewardErrors(List<Reward> rewards) {
      List<String> errs = new ArrayList<>();

      for (Reward r : rewards) {
         switch (r) {
            case Reward.StatPoints sp:
               if (sp.amount() <= 0) {
                  errs.add("Stat point reward must be positive");
               }
               break;
            case Reward.BaseStat bs:
               if (!this.b.stats.containsKey(bs.stat())) {
                  errs.add("Reward raises unknown stat " + bs.stat());
               }
               break;
            case Reward.GrantBuff gb:
               if (!this.b.buffs.containsKey(gb.buff())) {
                  errs.add("Reward grants unknown buff " + gb.buff());
               }
               break;
            case Reward.GrantCatalyst gc:
               if (!this.b.catalysts.containsKey(gc.catalyst())) {
                  errs.add("Reward grants unknown catalyst " + gc.catalyst());
               }

               if (gc.count() <= 0) {
                  errs.add("Catalyst reward count must be positive");
               }
               break;
            case Reward.Unlock u:
               if (!this.targetExists(u.target())) {
                  errs.add("Reward unlocks unknown " + u.target());
               }
               break;
            case Reward.RestoreResource rr:
               if (!this.b.resources.containsKey(rr.resource())) {
                  errs.add("Reward restores unknown resource " + rr.resource());
               }
               break;
            case Reward.Custom var13:
               break;
            default:
               throw new MatchException(null, null);
         }
      }

      return errs;
   }

   private List<String> pathErrors(UnlockPath path) {
      List<String> errs = new ArrayList<>();

      for (UnlockPath.Stage s : path.stages()) {
         if (!this.milestoneExists(s.milestone())) {
            errs.add("Unlock stage references unknown " + s.milestone());
         }
      }

      return errs;
   }

   private boolean milestoneExists(Milestone m) {
      return switch (m.kind()) {
         case QUEST -> this.b.quests.containsKey(m.id());
         case QUESTLINE -> this.b.questlines.containsKey(m.id());
         case BOSS -> this.b.bosses.containsKey(m.id());
         case STRUCTURE -> this.b.structures.containsKey(m.id());
         case CRAFT -> this.b.crafts.containsKey(m.id());
      };
   }

   // ability and mode ids of every power, rebuilt when the power set changes: scanning all powers per target is quadratic
   private Set<ContentId> abilityIds = Set.of();
   private Set<ContentId> modeIds = Set.of();
   private int indexedPowers = -1;

   private void indexPowers() {
      // powers are only ever removed during validation, so a size change means the index is stale
      if (this.indexedPowers == this.b.powers.size()) {
         return;
      }
      Set<ContentId> abilities = new HashSet<>();
      Set<ContentId> modes = new HashSet<>();
      for (PowerDef p : this.b.powers.values()) {
         for (AbilityDef a : p.abilities()) {
            abilities.add(a.id());
         }
         for (ModeStageDef m : p.modes()) {
            modes.add(m.id());
         }
      }
      this.abilityIds = abilities;
      this.modeIds = modes;
      this.indexedPowers = this.b.powers.size();
   }

   private boolean targetExists(UnlockTarget t) {
      return switch (t.type()) {
         case POWER -> this.b.powers.containsKey(t.id());
         case ABILITY -> {
            this.indexPowers();
            yield this.abilityIds.contains(t.id());
         }
         case MODE -> {
            this.indexPowers();
            yield this.modeIds.contains(t.id());
         }
         case FIGHTING_STYLE -> this.b.styles.containsKey(t.id());
         case WEAPON -> this.b.weapons.containsKey(t.id());
         default -> false;
      };
   }

   private List<String> requirementErrors(StatRequirements req) {
      List<String> out = new ArrayList<>();
      req.minimums().forEach((stat, min) -> {
         StatDef def = this.b.stats.get(stat);
         if (def == null) {
            out.add("Requires unknown stat " + stat);
         } else if (min > def.max()) {
            out.add("Requires " + stat + " " + min + " but the stat caps at " + def.max());
         }
      });
      return out;
   }

   private List<String> costErrors(ResourceCosts costs) {
      List<String> out = new ArrayList<>();
      costs.amounts().keySet().forEach(r -> {
         if (!this.b.resources.containsKey(r)) {
            out.add("Costs unknown resource " + r);
         }
      });
      return out;
   }

   private List<String> modifierErrors(List<StatModifier> mods) {
      List<String> out = new ArrayList<>();

      for (StatModifier m : mods) {
         if (!this.b.stats.containsKey(m.stat())) {
            out.add("Modifies unknown stat " + m.stat());
         }
      }

      return out;
   }

   private void reject(ContentType type, ContentId id, List<String> errors) {
      errors.forEach(e -> this.issues.add(ValidationIssue.error(type, id, e)));
   }

   private <V> void removeIf(Map<ContentId, V> map, ContentType type, Function<V, List<String>> check) {
      Iterator<Entry<ContentId, V>> it = map.entrySet().iterator();

      while (it.hasNext()) {
         Entry<ContentId, V> e = it.next();
         List<String> errs = check.apply(e.getValue());
         if (!errs.isEmpty()) {
            this.reject(type, e.getKey(), errs);
            it.remove();
            this.changed = true;
         }
      }
   }
}
