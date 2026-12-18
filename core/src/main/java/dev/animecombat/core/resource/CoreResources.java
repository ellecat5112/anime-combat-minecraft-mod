package dev.animecombat.core.resource;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.CoreStats;
import dev.animecombat.core.text.Display;
import java.util.List;

public final class CoreResources {
   public static final ContentId STAMINA = ContentId.of("animecombat", "stamina");
   public static final ContentId SPIRIT = ContentId.of("animecombat", "spirit");
   public static final ContentId MODE = ContentId.of("animecombat", "mode");

   private CoreResources() {
   }

   public static List<ResourceDef> defaults() {
      return List.of(
         new ResourceDef(STAMINA, Display.defaults(ContentType.RESOURCE, STAMINA), CoreStats.STAMINA, 50.0, 5.0, 15.0, 20, true, 0.0, 0.0, true, -26081),
         new ResourceDef(SPIRIT, Display.defaults(ContentType.RESOURCE, SPIRIT), CoreStats.SPIRIT, 50.0, 5.0, 4.0, 40, true, 0.0, 0.0, true, -12604929),
         new ResourceDef(MODE, Display.defaults(ContentType.RESOURCE, MODE), CoreStats.MODE, 50.0, 5.0, 1.0, 60, false, 3.0, 2.0, false, -6140417)
      );
   }
}
