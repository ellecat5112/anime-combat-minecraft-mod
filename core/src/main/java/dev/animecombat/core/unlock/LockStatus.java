package dev.animecombat.core.unlock;

import dev.animecombat.core.content.CatalystDef;
import dev.animecombat.core.content.UnlockPath;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public record LockStatus(
   UnlockTarget target,
   boolean unlocked,
   List<LockStatus.StageStatus> stages,
   Optional<UnlockTarget> missingPrerequisite,
   List<CatalystDef> catalysts,
   List<ContentRegistry.RewardSource> rewardSources
) {
   public static final String NO_SOURCE = "animecombat.feedback.locked.no_source";

   public LockStatus(
      UnlockTarget target,
      boolean unlocked,
      List<LockStatus.StageStatus> stages,
      Optional<UnlockTarget> missingPrerequisite,
      List<CatalystDef> catalysts,
      List<ContentRegistry.RewardSource> rewardSources
   ) {
      stages = List.copyOf(stages);
      catalysts = List.copyOf(catalysts);
      rewardSources = List.copyOf(rewardSources);
      this.target = target;
      this.unlocked = unlocked;
      this.stages = stages;
      this.missingPrerequisite = missingPrerequisite;
      this.catalysts = catalysts;
      this.rewardSources = rewardSources;
   }

   public int currentStage() {
      for (int i = 0; i < this.stages.size(); i++) {
         if (!this.stages.get(i).done()) {
            return i;
         }
      }

      return -1;
   }

   public int stagesDone() {
      return (int)this.stages.stream().filter(LockStatus.StageStatus::done).count();
   }

   public boolean pathComplete() {
      return !this.stages.isEmpty() && this.currentStage() < 0;
   }

   public List<Feedback> hints() {
      List<Feedback> out = new ArrayList<>();
      if (this.unlocked) {
         return out;
      } else {
         this.missingPrerequisite
            .ifPresent(p -> out.add(Feedback.info("animecombat.feedback.unlock.missing_prerequisite", this.target.id(), p.type(), p.id())));
         int cur = this.currentStage();
         if (cur >= 0) {
            LockStatus.StageStatus s = this.stages.get(cur);
            out.add(
               Feedback.info(
                  "animecombat.feedback.unlock.path_stage",
                  cur + 1,
                  this.stages.size(),
                  s.stage().milestone().kind().contentType(),
                  s.stage().milestone().id(),
                  s.progress(),
                  s.stage().count()
               )
            );
            if (s.stage().hint() != null) {
               out.add(Feedback.info("animecombat.feedback.locked.hint_text", s.stage().hint()));
            }
         }

         for (CatalystDef c : this.catalysts) {
            out.add(Feedback.info("animecombat.feedback.locked.hint", c.id(), c.hint() != null ? c.hint() : c.display().name()));
         }

         for (ContentRegistry.RewardSource src : this.rewardSources) {
            out.add(Feedback.info("animecombat.feedback.locked.source", src.type(), src.id()));
         }

         if (out.isEmpty()) {
            out.add(Feedback.info("animecombat.feedback.locked.no_source"));
         }

         return out;
      }
   }

   public record StageStatus(UnlockPath.Stage stage, int progress) {
      public boolean done() {
         return this.progress >= this.stage.count();
      }
   }
}
