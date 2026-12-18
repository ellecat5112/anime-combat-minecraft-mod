package dev.animecombat.core.result;

import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;

public record Outcome(boolean success, List<Feedback> feedback) {
   public Outcome(boolean success, List<Feedback> feedback) {
      feedback = List.copyOf(feedback);
      this.success = success;
      this.feedback = feedback;
   }

   public static Outcome ok(Feedback... feedback) {
      return new Outcome(true, List.of(feedback));
   }

   public static Outcome fail(Feedback... feedback) {
      return new Outcome(false, List.of(feedback));
   }

   public static Outcome fail(List<Feedback> feedback) {
      return new Outcome(false, feedback);
   }

   public Outcome plus(List<Feedback> more) {
      List<Feedback> all = new ArrayList<>(this.feedback);
      all.addAll(more);
      return new Outcome(this.success, all);
   }
}
