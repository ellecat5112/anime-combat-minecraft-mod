package dev.animecombat.core.quest;

import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.id.ContentId;
import java.util.Set;

public record QuestEvent(ContentId type, String target, Set<String> aliases, int amount) {
   public QuestEvent(ContentId type, String target, Set<String> aliases, int amount) {
      aliases = Set.copyOf(aliases);
      if (amount <= 0) {
         throw new IllegalArgumentException("amount must be > 0");
      } else {
         this.type = type;
         this.target = target;
         this.aliases = aliases;
         this.amount = amount;
      }
   }

   public static QuestEvent of(ContentId type, String target) {
      return new QuestEvent(type, target, Set.of(), 1);
   }

   public boolean matches(QuestDef.Objective objective) {
      if (!objective.type().equals(this.type)) {
         return false;
      } else {
         String t = objective.target();
         return t == null || t.equals(this.target) || this.aliases.contains(t);
      }
   }
}
