package dev.animecombat.core.progression;

import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.MilestoneDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.quest.RewardSink;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.core.unlock.LockStatus;
import dev.animecombat.core.unlock.UnlockResult;
import dev.animecombat.core.unlock.UnlockService;
import java.util.ArrayList;
import java.util.List;

public final class UnlockLoopService {
   private final ContentRegistry registry;
   private final UnlockService unlocks;
   private final RewardService rewards;
   private final UnlockLoopService.QuestPoster questPoster;

   public UnlockLoopService(ContentRegistry registry, UnlockService unlocks, RewardService rewards, UnlockLoopService.QuestPoster questPoster) {
      this.registry = registry;
      this.unlocks = unlocks;
      this.rewards = rewards;
      this.questPoster = questPoster;
   }

   public List<Feedback> record(CharacterSlot slot, Milestone milestone, RewardSink sink) {
      if (!this.registry.milestoneExists(milestone)) {
         return List.of();
      } else {
         int before = slot.milestones().count(milestone);
         slot.milestones().increment(milestone, 1);
         List<Feedback> out = new ArrayList<>();
         MilestoneDef def = this.registry.milestoneDef(milestone).orElse(null);
         if (def != null) {
            out.add(Feedback.success("animecombat.feedback.milestone.recorded", milestone.kind().contentType(), milestone.id()));
            if (before == 0 || def.repeatRewards()) {
               out.addAll(this.rewards.grantAll(slot, def.rewards(), milestone.kind().serialName(), sink));
            }
         }

         out.addAll(this.questPoster.post(slot, QuestEvent.of(ObjectiveTypes.forMilestone(milestone.kind()), milestone.id().toString()), sink));
         out.addAll(this.evaluate(slot, sink));
         return out;
      }
   }

   public List<Feedback> evaluate(CharacterSlot slot, RewardSink sink) {
      List<Feedback> out = new ArrayList<>();
      boolean progress = true;
      int guard = 0;

      while (progress && guard++ < 64) {
         progress = false;

         for (Lockable l : this.registry.allLockables()) {
            if (!l.unlockPath().isEmpty() && !slot.isUnlocked(l.target())) {
               LockStatus status = this.unlocks.lockStatus(slot, l.target());
               if (status.pathComplete() && !status.missingPrerequisite().isPresent()) {
                  UnlockResult r = this.unlocks.grant(slot, l.target());
                  if (r.success()) {
                     out.add(Feedback.success("animecombat.feedback.unlock.path_complete", l.type(), l.id()));
                     out.addAll(this.rewards.afterUnlock(slot, r, sink).feedback());
                     progress = true;
                  }
               }
            }
         }
      }

      return out;
   }

   public List<UnlockTarget> unlockedBy(Milestone milestone) {
      return this.registry
         .allLockables()
         .stream()
         .filter(l -> l.unlockPath().stages().stream().anyMatch(s -> s.milestone().equals(milestone)))
         .map(Lockable::target)
         .toList();
   }

   @FunctionalInterface
   public interface QuestPoster {
      List<Feedback> post(CharacterSlot var1, QuestEvent var2, RewardSink var3);
   }
}
