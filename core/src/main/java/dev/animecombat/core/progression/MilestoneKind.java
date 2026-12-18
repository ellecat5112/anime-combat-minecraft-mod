package dev.animecombat.core.progression;

import dev.animecombat.core.id.ContentType;
import java.util.Locale;
import java.util.Optional;

public enum MilestoneKind {
   QUEST(ContentType.QUEST),
   QUESTLINE(ContentType.QUESTLINE),
   BOSS(ContentType.BOSS),
   STRUCTURE(ContentType.STRUCTURE),
   CRAFT(ContentType.CRAFT);

   private final ContentType contentType;

   private MilestoneKind(ContentType contentType) {
      this.contentType = contentType;
   }

   public ContentType contentType() {
      return this.contentType;
   }

   public String serialName() {
      return this.contentType.serialName();
   }

   public static Optional<MilestoneKind> bySerialName(String name) {
      String n = name.toLowerCase(Locale.ROOT);

      for (MilestoneKind k : values()) {
         if (k.serialName().equals(n)) {
            return Optional.of(k);
         }
      }

      return Optional.empty();
   }
}
