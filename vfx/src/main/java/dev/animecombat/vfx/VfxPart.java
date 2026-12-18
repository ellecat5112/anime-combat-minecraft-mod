package dev.animecombat.vfx;

public sealed interface VfxPart permits VfxPart.Slash, VfxPart.Ring, VfxPart.Projectile, VfxPart.Aura, VfxPart.Burst, VfxPart.Sound, VfxPart.Camera {
   int delayTicks();

   VfxPart.Anchor anchor();

   public static enum Anchor {
      ORIGIN,
      SOURCE,
      TARGET;
   }

   public record Aura(
      int delayTicks, VfxPart.Anchor anchor, double radius, double height, int durationTicks, String particle, int color, int density, boolean follow
   ) implements VfxPart {
   }

   public record Burst(int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, String particle, int count, double spread, double speed, int color)
      implements VfxPart {
   }

   public record Camera(int delayTicks, VfxPart.Anchor anchor, double shakeIntensity, int shakeTicks, double fovPunch, int hitstopTicks, double radius)
      implements VfxPart {
   }

   public record Projectile(
      int delayTicks,
      VfxPart.Anchor anchor,
      VfxPart.Vec offset,
      double speed,
      int lifetimeTicks,
      String headParticle,
      String trailParticle,
      int trailDensity,
      int color,
      double size,
      double gravity
   ) implements VfxPart {
   }

   public record Ring(
      int delayTicks,
      VfxPart.Anchor anchor,
      VfxPart.Vec offset,
      double startRadius,
      double endRadius,
      int durationTicks,
      int segments,
      String particle,
      int color,
      double tiltDegrees
   ) implements VfxPart {
   }

   public record Slash(
      int delayTicks,
      VfxPart.Anchor anchor,
      VfxPart.Vec offset,
      double radius,
      double arcDegrees,
      double rollDegrees,
      int durationTicks,
      int segments,
      String particle,
      int color,
      double thickness,
      int glowColor,
      int edgeColor
   ) implements VfxPart {
   }

   public record Sound(int delayTicks, VfxPart.Anchor anchor, String sound, float volume, float pitch, float pitchVariance) implements VfxPart {
   }

   public record Vec(double x, double y, double z) {
      public static final VfxPart.Vec ZERO = new VfxPart.Vec(0.0, 0.0, 0.0);
   }
}
