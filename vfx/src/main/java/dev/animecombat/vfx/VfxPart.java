package dev.animecombat.vfx;

public sealed interface VfxPart permits VfxPart.Slash, VfxPart.Ring, VfxPart.Projectile, VfxPart.Aura, VfxPart.Burst, VfxPart.Sound, VfxPart.Camera,
   VfxPart.Beam, VfxPart.Lightning, VfxPart.Dome, VfxPart.Vortex, VfxPart.Pillar, VfxPart.Shockwave, VfxPart.Orbit, VfxPart.Screen {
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

   /** A straight energy beam fired along the cue direction: glowing shell, white-hot core, spiral rings and a blast at the far end. */
   public record Beam(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double length, double width, int durationTicks, int color, int coreColor, double spiral
   ) implements VfxPart {
   }

   /** A jagged, branching lightning bolt. With {@code fromSky} it strikes down onto the anchor, otherwise it arcs along the cue direction. */
   public record Lightning(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double length, int branches, int durationTicks, int color, double jitter, boolean fromSky
   ) implements VfxPart {
   }

   /** A Domain Expansion style barrier: a sphere that unfolds over {@code expandTicks}, a glyph circle on the floor and a lingering shimmer. */
   public record Dome(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double radius, int durationTicks, int expandTicks, int color, int secondaryColor, int segments
   ) implements VfxPart {
   }

   /** A spiralling vortex: arms of light that swirl in ({@code inward}) or out, rising through {@code height}. */
   public record Vortex(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double radius, double height, int durationTicks, int color, int arms, double spin, boolean inward
   ) implements VfxPart {
   }

   /** A column of energy erupting skyward, the classic transformation and release shot. */
   public record Pillar(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double radius, double height, int durationTicks, int color, int coreColor
   ) implements VfxPart {
   }

   /** A ground-hugging shockwave that tears up the floor: dust wall, flying block debris and radial cracks. */
   public record Shockwave(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double radius, int durationTicks, int color, int debris, int cracks
   ) implements VfxPart {
   }

   /** Glowing motes that orbit the anchor. */
   public record Orbit(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Vec offset, double radius, int count, int durationTicks, int color, double speed, double height
   ) implements VfxPart {
   }

   /** A full-screen effect for players who are involved or nearby: flash, impact frame, tint, vignette, speed lines or letterbox. */
   public record Screen(
      int delayTicks, VfxPart.Anchor anchor, VfxPart.Screen.Effect effect, int durationTicks, int color, double intensity, double radius
   ) implements VfxPart {
      public static enum Effect {
         FLASH,
         IMPACT,
         TINT,
         VIGNETTE,
         SPEEDLINES,
         LETTERBOX;
      }
   }
}
