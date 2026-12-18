package dev.animecombat.core.content;

import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.text.TextRef;
import java.util.List;

public record UnlockPath(List<UnlockPath.Stage> stages) {
   public static final UnlockPath NONE = new UnlockPath(List.of());

   public UnlockPath(List<UnlockPath.Stage> stages) {
      stages = List.copyOf(stages);
      this.stages = stages;
   }

   public boolean isEmpty() {
      return this.stages.isEmpty();
   }

   public record Stage(Milestone milestone, int count, TextRef hint) {
      public Stage(Milestone milestone, int count, TextRef hint) {
         if (count <= 0) {
            throw new IllegalArgumentException("stage count must be > 0");
         } else {
            this.milestone = milestone;
            this.count = count;
            this.hint = hint;
         }
      }
   }
}
