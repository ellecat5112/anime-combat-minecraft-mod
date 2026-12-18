package dev.animecombat.vfx;

import dev.animecombat.core.id.ContentId;

public record VfxCue(
   ContentId vfx, double x, double y, double z, double dirX, double dirY, double dirZ, int sourceEntity, int targetEntity, long seed, float scale
) {
   public static final int NO_ENTITY = -1;
}
