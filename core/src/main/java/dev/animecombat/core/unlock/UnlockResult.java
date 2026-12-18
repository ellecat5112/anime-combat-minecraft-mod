package dev.animecombat.core.unlock;

import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.text.Feedback;
import java.util.List;

public record UnlockResult(UnlockResult.Status status, List<UnlockTarget> newlyUnlocked, List<Feedback> feedback) {
   public UnlockResult(UnlockResult.Status status, List<UnlockTarget> newlyUnlocked, List<Feedback> feedback) {
      newlyUnlocked = List.copyOf(newlyUnlocked);
      feedback = List.copyOf(feedback);
      this.status = status;
      this.newlyUnlocked = newlyUnlocked;
      this.feedback = feedback;
   }

   public boolean success() {
      return this.status == UnlockResult.Status.UNLOCKED;
   }

   public boolean consumeCatalyst() {
      return this.status == UnlockResult.Status.UNLOCKED;
   }

   public static enum Status {
      UNLOCKED,
      NOTHING_NEW,
      REQUIREMENTS_UNMET,
      MISSING_PREREQUISITE,
      UNKNOWN;
   }
}
