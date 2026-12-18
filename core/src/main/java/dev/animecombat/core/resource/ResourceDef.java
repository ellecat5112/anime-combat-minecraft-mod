package dev.animecombat.core.resource;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.text.Display;

public record ResourceDef(
   ContentId id,
   Display display,
   ContentId stat,
   double base,
   double perPoint,
   double regenPerSecond,
   int regenDelayTicks,
   boolean regenInMode,
   double gainOnHit,
   double gainOnHurt,
   boolean startFull,
   int color
) {
   public double max(StatBlock effective) {
      return Math.max(1.0, this.base + this.perPoint * effective.get(this.stat));
   }

   public double initial(StatBlock effective) {
      return this.startFull ? this.max(effective) : 0.0;
   }
}
