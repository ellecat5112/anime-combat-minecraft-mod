package dev.animecombat.core.text;

import java.util.List;

public record Feedback(Feedback.Severity severity, String key, List<Object> args) {
   public Feedback(Feedback.Severity severity, String key, List<Object> args) {
      args = List.copyOf(args);
      this.severity = severity;
      this.key = key;
      this.args = args;
   }

   public static Feedback info(String key, Object... args) {
      return new Feedback(Feedback.Severity.INFO, key, List.of(args));
   }

   public static Feedback success(String key, Object... args) {
      return new Feedback(Feedback.Severity.SUCCESS, key, List.of(args));
   }

   public static Feedback warning(String key, Object... args) {
      return new Feedback(Feedback.Severity.WARNING, key, List.of(args));
   }

   public static Feedback error(String key, Object... args) {
      return new Feedback(Feedback.Severity.ERROR, key, List.of(args));
   }

   public static enum Severity {
      INFO,
      SUCCESS,
      WARNING,
      ERROR;
   }
}
