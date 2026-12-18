package dev.animecombat.core.text;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;

public record Display(TextRef name, TextRef description, String icon) {
   public static Display defaults(ContentType type, ContentId id) {
      String base = "animecombat." + type.serialName() + "." + id.toKeySuffix();
      return new Display(TextRef.key(base), TextRef.key(base + ".desc"), null);
   }
}
