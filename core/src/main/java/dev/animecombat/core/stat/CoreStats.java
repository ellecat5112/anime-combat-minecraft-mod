package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.text.Display;
import java.util.List;

public final class CoreStats {
   public static final ContentId STAMINA = ContentId.of("animecombat", "stamina");
   public static final ContentId SPIRIT = ContentId.of("animecombat", "spirit");
   public static final ContentId HP = ContentId.of("animecombat", "hp");
   public static final ContentId DEFENSE = ContentId.of("animecombat", "defense");
   public static final ContentId MODE = ContentId.of("animecombat", "mode");
   public static final int DEFAULT_BASE = 10;
   public static final int DEFAULT_MAX = 200;

   private CoreStats() {
   }

   public static List<StatDef> defaults() {
      return List.of(def(STAMINA), def(SPIRIT), def(HP), def(DEFENSE), def(MODE));
   }

   private static StatDef def(ContentId id) {
      return new StatDef(id, Display.defaults(ContentType.STAT, id), 10, 0, 200);
   }
}
