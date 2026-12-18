package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;
import java.util.Objects;

public record StatModifier(ContentId stat, StatModifier.Operation operation, double amount) {
   public StatModifier(ContentId stat, StatModifier.Operation operation, double amount) {
      Objects.requireNonNull(stat, "stat");
      Objects.requireNonNull(operation, "operation");
      this.stat = stat;
      this.operation = operation;
      this.amount = amount;
   }

   public StatModifier scaled(int factor) {
      return new StatModifier(this.stat, this.operation, this.amount * factor);
   }

   public static enum Operation {
      ADD,
      MULTIPLY;
   }
}
