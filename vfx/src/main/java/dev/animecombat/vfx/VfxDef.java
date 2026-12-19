package dev.animecombat.vfx;

import dev.animecombat.core.id.ContentId;
import java.util.List;

/**
 * A parsed VFX definition. {@code pose} names the body pose a caster strikes while it plays
 * ("slash", "thrust", "cast", "sign", "power_up", "slam", "throw"); empty means "work it out from the parts".
 */
public record VfxDef(ContentId id, List<VfxPart> parts, boolean loop, String pose) {
   public VfxDef {
      parts = List.copyOf(parts);
      pose = pose == null ? "" : pose;
   }

   public VfxDef(ContentId id, List<VfxPart> parts, boolean loop) {
      this(id, parts, loop, "");
   }

   public int totalTicks() {
      int max = 0;

      for (VfxPart p : this.parts) {
         max = Math.max(max, p.delayTicks() + length(p));
      }

      return Math.max(1, max);
   }

   public static int length(VfxPart p) {
      return switch (p) {
         case VfxPart.Slash s -> s.durationTicks();
         case VfxPart.Ring r -> r.durationTicks();
         case VfxPart.Projectile pr -> pr.lifetimeTicks();
         case VfxPart.Aura a -> a.durationTicks();
         case VfxPart.Camera c -> Math.max(c.shakeTicks(), c.hitstopTicks());
         case VfxPart.Burst b -> 1;
         case VfxPart.Sound sx -> 1;
         case VfxPart.Beam b -> b.durationTicks();
         case VfxPart.Lightning l -> l.durationTicks();
         case VfxPart.Dome d -> d.durationTicks();
         case VfxPart.Vortex v -> v.durationTicks();
         case VfxPart.Pillar p2 -> p2.durationTicks();
         case VfxPart.Shockwave w -> w.durationTicks();
         case VfxPart.Orbit o -> o.durationTicks();
         case VfxPart.Screen sc -> 1;
      };
   }

   /** The pose to play: the explicit one, or one inferred from the strongest part. */
   public String resolvedPose() {
      if (!this.pose.isEmpty()) {
         return this.pose;
      }

      String best = "";
      int rank = 0;

      for (VfxPart p : this.parts) {
         String pose = switch (p) {
            case VfxPart.Dome d -> "sign";
            case VfxPart.Pillar pl -> "power_up";
            case VfxPart.Beam b -> "thrust";
            case VfxPart.Vortex v -> "cast";
            case VfxPart.Shockwave w -> "slam";
            case VfxPart.Lightning l -> "cast";
            case VfxPart.Projectile pr -> "throw";
            case VfxPart.Slash s -> "slash";
            default -> "";
         };
         int r = switch (pose) {
            case "sign" -> 7;
            case "power_up" -> 6;
            case "thrust" -> 5;
            case "slam" -> 4;
            case "cast" -> 3;
            case "throw" -> 2;
            case "slash" -> 1;
            default -> 0;
         };
         if (r > rank) {
            rank = r;
            best = pose;
         }
      }

      return best;
   }
}
