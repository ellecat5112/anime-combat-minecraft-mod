package dev.animecombat.core.registry;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;

public record ValidationIssue(ValidationIssue.Severity severity, ContentType type, ContentId id, String message) {
   public static ValidationIssue error(ContentType type, ContentId id, String message) {
      return new ValidationIssue(ValidationIssue.Severity.ERROR, type, id, message);
   }

   public static ValidationIssue warning(ContentType type, ContentId id, String message) {
      return new ValidationIssue(ValidationIssue.Severity.WARNING, type, id, message);
   }

   @Override
   public String toString() {
      return this.severity + " [" + this.type.serialName() + " " + this.id + "] " + this.message;
   }

   public static enum Severity {
      WARNING,
      ERROR;
   }
}
