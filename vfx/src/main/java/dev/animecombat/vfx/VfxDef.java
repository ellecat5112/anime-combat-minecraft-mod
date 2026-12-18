package dev.animecombat.vfx;

import dev.animecombat.core.id.ContentId;
import java.util.List;

public record VfxDef(ContentId id, List<VfxPart> parts, boolean loop) {
   public VfxDef(ContentId id, List<VfxPart> parts, boolean loop) {
      parts = List.copyOf(parts);
      this.id = id;
      this.parts = parts;
      this.loop = loop;
   }

   public int totalTicks() {
      int max = 0;

      for (VfxPart p : this.parts) {
         int len = switch (p) {
            case VfxPart.Slash s -> s.durationTicks();
            case VfxPart.Ring r -> r.durationTicks();
            case VfxPart.Projectile pr -> pr.lifetimeTicks();
            case VfxPart.Aura a -> a.durationTicks();
            case VfxPart.Camera c -> Math.max(c.shakeTicks(), c.hitstopTicks());
            case VfxPart.Burst b -> 1;
            case VfxPart.Sound sx -> 1;
            default -> throw new MatchException(null, null);
         };
         max = Math.max(max, p.delayTicks() + len);
      }

      return Math.max(1, max);
   }
}
