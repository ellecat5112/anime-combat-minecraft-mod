package dev.animecombat.vfx;

import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;

/**
 * Turns VFX parts into particles, one tick at a time, without touching Minecraft. The client feeds the
 * result to the particle engine; the preview tool feeds it to an offline renderer, so both show the same thing.
 *
 * <p>Every effect is built from layers the way anime effects are drawn: a coloured glow, a white-hot core,
 * sparks that fly off, and smoke or debris where it meets the ground. {@link Frame#density()} scales the
 * particle counts for the player's particle setting.
 */
public final class VfxEmitter {
   private static final double TAU = Math.PI * 2.0;

   private VfxEmitter() {
   }

   /** What a spawned particle looks like. The client maps each kind to its own sprite and motion. */
   public static enum Kind {
      /** Soft, full-bright glow that fades from {@code color} to {@code fade} and shrinks. */
      GLOW,
      /** Small white-hot glow, short-lived: the bright centre of a beam, blade or blast. */
      CORE,
      /** Tiny bright spark with gravity and drag. */
      SPARK,
      /** Translucent puff that grows and drifts: smoke and dust. */
      SMOKE,
      /** A chip of the block under the effect. */
      DEBRIS,
      /** A vanilla particle by id ({@code vanilla}). */
      VANILLA;
   }

   public interface Sink {
      void spawn(VfxEmitter.Kind kind, String vanilla, V3 pos, V3 vel, int color, int fade, float size, int life, float gravity);

      /** The height of the ground surface at or below {@code at}; the default treats the anchor height as the floor. */
      default double groundY(V3 at) {
         return at.y();
      }
   }

   /**
    * Where a part plays this tick. {@code anchor} is the resolved anchor position (before the part's offset),
    * {@code dir} the normalised cue direction, {@code target} the target's centre or null.
    */
   public record Frame(V3 anchor, V3 dir, V3 target, double scale, double density) {
   }

   /**
    * Emits one tick of a part. Returns whether the part still has ticks left. Sound, camera and screen parts
    * emit nothing here and return false; the caller plays them.
    */
   public static boolean emit(VfxPart part, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      return switch (part) {
         case VfxPart.Slash s -> slash(s, age, f, rnd, sink);
         case VfxPart.Ring r -> ring(r, age, f, rnd, sink);
         case VfxPart.Projectile p -> projectile(p, age, f, rnd, sink);
         case VfxPart.Aura a -> aura(a, age, f, rnd, sink);
         case VfxPart.Burst b -> burst(b, f, rnd, sink);
         case VfxPart.Beam b -> beam(b, age, f, rnd, sink);
         case VfxPart.Lightning l -> lightning(l, age, f, rnd, sink);
         case VfxPart.Dome d -> dome(d, age, f, rnd, sink);
         case VfxPart.Vortex v -> vortex(v, age, f, rnd, sink);
         case VfxPart.Pillar p -> pillar(p, age, f, rnd, sink);
         case VfxPart.Shockwave w -> shockwave(w, age, f, rnd, sink);
         case VfxPart.Orbit o -> orbit(o, age, f, rnd, sink);
         case VfxPart.Sound sx -> false;
         case VfxPart.Camera c -> false;
         case VfxPart.Screen sc -> false;
      };
   }

   // ---------------------------------------------------------------- existing part types, redrawn

   static boolean slash(VfxPart.Slash s, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      int duration = s.durationTicks();
      V3 dir = f.dir();
      V3 center = f.anchor().add(V3.of(s.offset()));
      V3 right = dir.cross(V3.UP);
      if (right.lengthSqr() < 1.0E-6) {
         right = new V3(1.0, 0.0, 0.0);
      }

      right = right.normalize();
      V3 localUp = right.cross(dir).normalize();
      double roll = Math.toRadians(s.rollDegrees());
      V3 r = right.scale(Math.cos(roll)).add(localUp.scale(Math.sin(roll)));
      V3 normal = dir.cross(r).normalize();
      double arc = Math.toRadians(s.arcDegrees());
      double radius = s.radius() * f.scale();
      int color = VfxColor.or(s.color(), s.particle());
      int glow = s.glowColor() != 0 ? s.glowColor() : color;
      double thick = Math.max(0.08, s.thickness()) * f.scale();
      // the blade sweeps from t0 to t1 this tick; sample densely so the crescent reads as one solid stroke
      double t0 = (double)age / duration;
      double t1 = (double)(age + 1) / duration;
      int samples = count(Math.max(6, (int)Math.ceil(s.segments() * 1.6 / duration)) + 2, f.density());
      double sweepSign = Math.signum(arc) == 0.0 ? 1.0 : 1.0;

      for (int i = 0; i < samples; i++) {
         double t = t0 + (t1 - t0) * (i + rnd.nextDouble()) / samples;
         if (t > 1.0) {
            break;
         }

         double a = -arc / 2.0 + arc * t;
         double taper = Math.sin(Math.PI * Math.min(1.0, t));
         V3 radial = dir.scale(Math.cos(a)).add(r.scale(Math.sin(a)));
         V3 tangent = dir.scale(-Math.sin(a)).add(r.scale(Math.cos(a))).scale(sweepSign);
         double width = thick * (0.6 + 3.2 * taper);
         // body of the crescent: glow spread across the blade width, thicker in the middle of the swing
         for (int k = 0; k < 3; k++) {
            double across = (rnd.nextDouble() - 0.35) * width;
            V3 p = center.add(radial.scale(radius + across)).add(normal.scale((rnd.nextDouble() - 0.5) * thick * 0.6));
            sink.spawn(VfxEmitter.Kind.GLOW, null, p, tangent.scale(0.04), color, VfxColor.shade(color, 0.35), (float)(0.32 + 0.38 * taper), 7 + rnd.nextInt(4), 0.0F);
         }

         // white-hot cutting edge on the outside of the arc
         V3 edge = center.add(radial.scale(radius + width * 0.62));
         sink.spawn(VfxEmitter.Kind.CORE, null, edge, tangent.scale(0.02), VfxColor.hot(color, 0.75), color, (float)(0.16 + 0.22 * taper), 4 + rnd.nextInt(2), 0.0F);
         if (s.glowColor() != 0 || rnd.nextDouble() < 0.5) {
            V3 halo = center.add(radial.scale(radius + width * 0.9));
            sink.spawn(VfxEmitter.Kind.GLOW, null, halo, tangent.scale(0.06), glow, glow, (float)(0.55 + 0.45 * taper), 6, 0.0F);
         }

         if (s.edgeColor() != 0) {
            V3 inner = center.add(radial.scale(radius - width * 0.3));
            sink.spawn(VfxEmitter.Kind.GLOW, null, inner, V3.ZERO, s.edgeColor(), s.edgeColor(), (float)(0.22 + 0.2 * taper), 6, 0.0F);
         }

         if (s.color() == 0 && i % 2 == 0) {
            sink.spawn(VfxEmitter.Kind.VANILLA, s.particle(), center.add(radial.scale(radius)), V3.ZERO, 0, 0, 1.0F, 0, 0.0F);
         }
      }

      // sparks fly off the leading tip of the blade
      double tip = Math.min(1.0, t1);
      double a = -arc / 2.0 + arc * tip;
      V3 radial = dir.scale(Math.cos(a)).add(r.scale(Math.sin(a)));
      V3 tangent = dir.scale(-Math.sin(a)).add(r.scale(Math.cos(a)));
      V3 tipPos = center.add(radial.scale(radius + thick));
      int sparks = count(3, f.density());

      for (int i = 0; i < sparks; i++) {
         V3 v = tangent.scale(0.25 + rnd.nextDouble() * 0.3).add(radial.scale(0.08)).add(randomUnit(rnd).scale(0.08));
         sink.spawn(VfxEmitter.Kind.SPARK, null, tipPos, v, VfxColor.hot(color, 0.5), color, 0.09F, 8 + rnd.nextInt(6), 0.03F);
      }

      return age + 1 < duration;
   }

   static boolean ring(VfxPart.Ring rg, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 center = f.anchor().add(V3.of(rg.offset()));
      double lin = rg.durationTicks() <= 1 ? 1.0 : (double)age / (rg.durationTicks() - 1);
      double t = easeOutCubic(lin);
      double radius = (rg.startRadius() + (rg.endRadius() - rg.startRadius()) * t) * f.scale();
      V3 flat = new V3(f.dir().x(), 0.0, f.dir().z());
      V3 fwd = flat.lengthSqr() < 1.0E-6 ? new V3(0.0, 0.0, 1.0) : flat.normalize();
      V3 side = new V3(-fwd.z(), 0.0, fwd.x());
      double tilt = Math.toRadians(rg.tiltDegrees());
      V3 axisB = fwd.scale(Math.cos(tilt)).add(0.0, Math.sin(tilt), 0.0);
      int color = VfxColor.or(rg.color(), rg.particle());
      boolean smoky = rg.color() == 0 && VfxColor.isSmoky(rg.particle());
      int segments = count(Math.max(8, (int)(rg.segments() * 1.4)), f.density());
      double phase = rnd.nextDouble() * TAU / segments;
      double growth = (rg.endRadius() - rg.startRadius()) / Math.max(1, rg.durationTicks());
      boolean grounded = Math.abs(rg.tiltDegrees()) < 1.0 && rg.offset().y() < 0.6;

      for (int i = 0; i < segments; i++) {
         double a = phase + TAU * i / segments;
         V3 out = side.scale(Math.cos(a)).add(axisB.scale(Math.sin(a)));
         V3 p = center.add(out.scale(radius));
         V3 v = out.scale(growth * 0.5);
         if (smoky) {
            sink.spawn(VfxEmitter.Kind.SMOKE, null, p, v.add(0.0, 0.02, 0.0), VfxColor.dust(color, 0.2), VfxColor.dust(color, 0.6), (float)(0.7 - 0.3 * t), 14 + rnd.nextInt(6), 0.0F);
         } else {
            sink.spawn(VfxEmitter.Kind.GLOW, null, p, v, color, VfxColor.shade(color, 0.4), (float)(0.55 - 0.3 * t), 5 + rnd.nextInt(3), 0.0F);
            if (i % 2 == 0) {
               sink.spawn(VfxEmitter.Kind.CORE, null, p, v, VfxColor.hot(color, 0.7), color, (float)(0.22 - 0.1 * t), 3, 0.0F);
            }
         }

         if (rg.color() == 0 && i % 4 == 0) {
            sink.spawn(VfxEmitter.Kind.VANILLA, rg.particle(), p, V3.ZERO, 0, 0, 1.0F, 0, 0.0F);
         }

         if (rnd.nextDouble() < 0.12) {
            sink.spawn(VfxEmitter.Kind.GLOW, null, p, new V3(0.0, 0.06 + rnd.nextDouble() * 0.06, 0.0), color, VfxColor.hot(color, 0.3), 0.18F, 10 + rnd.nextInt(6), -0.002F);
         }
      }

      // a grounded ring kicks up a skirt of dust on its first ticks
      if (grounded && age < 3) {
         int puffs = count(8, f.density());

         for (int i = 0; i < puffs; i++) {
            double a = rnd.nextDouble() * TAU;
            V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
            V3 p = new V3(center.x(), sink.groundY(center) + 0.15, center.z()).add(out.scale(radius * 0.9));
            sink.spawn(VfxEmitter.Kind.SMOKE, null, p, out.scale(0.12 + rnd.nextDouble() * 0.08).add(0.0, 0.03, 0.0), VfxColor.dust(color, 0.75), 0xFF5A5A5A, 0.9F, 18 + rnd.nextInt(10), 0.0F);
         }
      }

      return age + 1 < rg.durationTicks();
   }

   static boolean projectile(VfxPart.Projectile p, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 start = f.anchor().add(V3.of(p.offset()));
      int life = p.lifetimeTicks();
      V3 dir = f.dir();
      if (f.target() != null) {
         dir = f.target().sub(start).normalize();
         if (dir.lengthSqr() < 1.0E-6) {
            dir = f.dir();
         }

         life = Math.max(1, Math.min(life, (int)Math.ceil(f.target().distance(start) / Math.max(0.05, p.speed()))));
      }

      double t = age;
      V3 pos = start.add(dir.scale(p.speed() * t)).add(0.0, -0.5 * p.gravity() * t * t, 0.0);
      V3 vel = dir.scale(p.speed()).add(0.0, -p.gravity() * t, 0.0);
      int color = p.color() != 0 ? p.color() : VfxColor.ofParticle(p.headParticle());
      double size = Math.max(0.2, p.size()) * f.scale();
      double pulse = 1.0 + 0.18 * Math.sin(age * 1.7);
      // head: white-hot core inside a pulsing halo
      sink.spawn(VfxEmitter.Kind.CORE, null, pos, V3.ZERO, VfxColor.hot(color, 0.85), color, (float)(size * 0.9 * pulse), 2, 0.0F);
      sink.spawn(VfxEmitter.Kind.GLOW, null, pos, V3.ZERO, color, color, (float)(size * 2.0 * pulse), 2, 0.0F);
      sink.spawn(VfxEmitter.Kind.VANILLA, p.headParticle(), pos, V3.ZERO, 0, 0, 1.0F, 0, 0.0F);
      // two-strand helix trail streaming behind the head
      V3 side = dir.cross(V3.UP);
      if (side.lengthSqr() < 1.0E-6) {
         side = new V3(1.0, 0.0, 0.0);
      }

      side = side.normalize();
      V3 up = side.cross(dir).normalize();
      int steps = count(Math.max(3, (int)Math.ceil(p.speed() * 3.0)), f.density());

      for (int i = 0; i < steps; i++) {
         double back = p.speed() * i / steps;
         double ang = (age + (double)i / steps) * 1.3;

         for (int strand = 0; strand < 2; strand++) {
            double aa = ang + strand * Math.PI;
            V3 off = side.scale(Math.cos(aa) * size * 0.55).add(up.scale(Math.sin(aa) * size * 0.55));
            V3 q = pos.sub(dir.scale(back)).add(off);
            sink.spawn(VfxEmitter.Kind.GLOW, null, q, V3.ZERO, VfxColor.hot(color, 0.25), VfxColor.shade(color, 0.5), (float)(size * 0.55), 9 + rnd.nextInt(4), 0.0F);
         }
      }

      for (int i = 0; i < p.trailDensity(); i++) {
         V3 back = pos.sub(dir.scale(p.speed() * i / Math.max(1, p.trailDensity())));
         sink.spawn(VfxEmitter.Kind.VANILLA, p.trailParticle(), back.add(randomUnit(rnd).scale(size * 0.3)), V3.ZERO, 0, 0, 1.0F, 0, 0.0F);
      }

      if (rnd.nextDouble() < 0.6) {
         sink.spawn(VfxEmitter.Kind.SPARK, null, pos, vel.scale(-0.15).add(randomUnit(rnd).scale(0.1)), VfxColor.hot(color, 0.5), color, 0.08F, 8 + rnd.nextInt(5), 0.02F);
      }

      boolean alive = age + 1 < life;
      if (!alive) {
         impact(pos, dir, color, size, f, rnd, sink);
      }

      return alive;
   }

   /** The pop at the end of a projectile: flash, spherical burst, sparks and a flat ring. */
   static void impact(V3 at, V3 dir, int color, double size, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      sink.spawn(VfxEmitter.Kind.CORE, null, at, V3.ZERO, VfxEmitter.whiteish(color), color, (float)(size * 4.0), 3, 0.0F);
      int n = count(14, f.density());

      for (int i = 0; i < n; i++) {
         V3 v = randomUnit(rnd).scale(0.12 + rnd.nextDouble() * 0.2 * Math.max(1.0, size));
         sink.spawn(VfxEmitter.Kind.GLOW, null, at, v, color, VfxColor.shade(color, 0.5), (float)(size * 0.9), 8 + rnd.nextInt(5), 0.0F);
         sink.spawn(VfxEmitter.Kind.SPARK, null, at, v.scale(2.2).sub(dir.scale(0.1)), VfxColor.hot(color, 0.6), color, 0.08F, 10 + rnd.nextInt(8), 0.04F);
      }

      int ring = count(16, f.density());

      for (int i = 0; i < ring; i++) {
         double a = TAU * i / ring;
         V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
         sink.spawn(VfxEmitter.Kind.GLOW, null, at, out.scale(0.28 * Math.max(1.0, size)), VfxColor.hot(color, 0.3), color, (float)(size * 0.6), 6, 0.0F);
      }
   }

   static boolean aura(VfxPart.Aura a, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 base = f.anchor();
      int color = VfxColor.or(a.color(), a.particle());
      boolean smoky = a.color() == 0 && VfxColor.isSmoky(a.particle());
      double radius = a.radius() * f.scale();
      double height = a.height() * f.scale();
      int n = count(Math.max(2, (int)Math.round(a.density() * 1.3)), f.density());

      for (int i = 0; i < n; i++) {
         double ang = rnd.nextDouble() * TAU;
         double rr = radius * (0.55 + rnd.nextDouble() * 0.5);
         V3 out = new V3(Math.cos(ang), 0.0, Math.sin(ang));
         V3 swirl = new V3(-out.z(), 0.0, out.x());
         V3 p = base.add(out.scale(rr)).add(0.0, rnd.nextDouble() * height * 0.55, 0.0);
         // flame tongues: rise, lean into the swirl and pull slightly inward so the aura tapers like a fire
         V3 v = new V3(0.0, 0.07 + rnd.nextDouble() * 0.07, 0.0).add(swirl.scale(0.035)).add(out.scale(-0.012));
         if (smoky) {
            sink.spawn(VfxEmitter.Kind.SMOKE, null, p, v.scale(0.6), VfxColor.dust(color, 0.2), VfxColor.dust(color, 0.7), 0.55F, 18 + rnd.nextInt(8), 0.0F);
         } else {
            sink.spawn(VfxEmitter.Kind.GLOW, null, p, v, color, VfxColor.hot(color, 0.45), (float)(0.3 + rnd.nextDouble() * 0.3), 12 + rnd.nextInt(8), -0.002F);
         }

         if (a.color() == 0 && i % 2 == 0) {
            sink.spawn(VfxEmitter.Kind.VANILLA, a.particle(), p, new V3(0.0, 0.02, 0.0), 0, 0, 1.0F, 0, 0.0F);
         }
      }

      // bright embers that shoot up through the aura
      if (rnd.nextDouble() < 0.5 * f.density() + 0.1) {
         double ang = rnd.nextDouble() * TAU;
         V3 p = base.add(Math.cos(ang) * radius * 0.7, rnd.nextDouble() * height * 0.3, Math.sin(ang) * radius * 0.7);
         sink.spawn(VfxEmitter.Kind.SPARK, null, p, new V3(0.0, 0.18 + rnd.nextDouble() * 0.15, 0.0), VfxColor.hot(color, 0.7), color, 0.07F, 14 + rnd.nextInt(8), -0.004F);
      }

      // a glowing ring pulses around the feet every few ticks
      if (age % 5 == 0 && !smoky) {
         int ring = count(14, f.density());

         for (int i = 0; i < ring; i++) {
            double ang = TAU * i / ring + age * 0.2;
            V3 out = new V3(Math.cos(ang), 0.0, Math.sin(ang));
            sink.spawn(VfxEmitter.Kind.GLOW, null, base.add(out.scale(radius * 0.9)).add(0.0, 0.06, 0.0), out.scale(0.03), color, VfxColor.shade(color, 0.3), 0.26F, 8, 0.0F);
         }
      }

      return age + 1 < a.durationTicks();
   }

   static boolean burst(VfxPart.Burst b, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 at = f.anchor().add(V3.of(b.offset()));
      int color = VfxColor.or(b.color(), b.particle());
      boolean smoky = b.color() == 0 && VfxColor.isSmoky(b.particle());
      double spread = b.spread() * f.scale();
      double speed = b.speed() * f.scale();

      for (int i = 0; i < b.count(); i++) {
         V3 v = randomUnit(rnd).scale(speed);
         V3 o = randomUnit(rnd).scale(spread * rnd.nextDouble());
         if (b.color() == 0) {
            sink.spawn(VfxEmitter.Kind.VANILLA, b.particle(), at.add(o), v, 0, 0, 1.0F, 0, 0.0F);
         } else {
            sink.spawn(VfxEmitter.Kind.GLOW, null, at.add(o), v.scale(1.2), color, VfxColor.shade(color, 0.45), (float)(0.3 + rnd.nextDouble() * 0.3), 8 + rnd.nextInt(6), 0.0F);
         }
      }

      if (smoky) {
         return false;
      } else {
         // flash, a sphere of glow that blows outward, and a spray of sparks
         double big = Math.min(3.0, 0.6 + spread * 1.4 + b.count() / 60.0);
         sink.spawn(VfxEmitter.Kind.CORE, null, at, V3.ZERO, VfxEmitter.whiteish(color), color, (float)(big * 1.4), 3, 0.0F);
         sink.spawn(VfxEmitter.Kind.GLOW, null, at, V3.ZERO, color, VfxColor.shade(color, 0.5), (float)(big * 2.2), 5, 0.0F);
         int glow = count(Math.max(4, b.count() / 2), f.density());

         for (int i = 0; i < glow; i++) {
            V3 v = randomUnit(rnd).scale(Math.max(0.12, speed * 1.5) * (0.6 + rnd.nextDouble() * 0.6));
            sink.spawn(VfxEmitter.Kind.GLOW, null, at.add(randomUnit(rnd).scale(spread * 0.3)), v, VfxColor.hot(color, 0.2), VfxColor.shade(color, 0.6), (float)(0.35 + rnd.nextDouble() * 0.35), 9 + rnd.nextInt(6), 0.0F);
         }

         int sparks = count(Math.max(4, b.count() / 2), f.density());

         for (int i = 0; i < sparks; i++) {
            V3 v = randomUnit(rnd).scale(Math.max(0.25, speed * 2.6) * (0.5 + rnd.nextDouble()));
            sink.spawn(VfxEmitter.Kind.SPARK, null, at, v.add(0.0, 0.08, 0.0), VfxColor.hot(color, 0.6), color, 0.08F, 10 + rnd.nextInt(10), 0.04F);
         }

         return false;
      }
   }

   // ---------------------------------------------------------------- new part types

   static boolean beam(VfxPart.Beam b, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      int duration = b.durationTicks();
      V3 dir = f.dir();
      V3 start = f.anchor().add(V3.of(b.offset())).add(dir.scale(0.6));
      int color = b.color() != 0 ? b.color() : 0xFF80D0FF;
      int core = b.coreColor() != 0 ? b.coreColor() : VfxColor.hot(color, 0.85);
      // shoot out over three ticks, hold, then thin to nothing over the last four
      double reach = b.length() * f.scale() * Math.min(1.0, (age + 1) / 3.0);
      double fade = age >= duration - 4 ? Math.max(0.15, (duration - age) / 4.0) : 1.0;
      double width = b.width() * f.scale() * fade * (1.0 + 0.12 * Math.sin(age * 2.3));
      V3 side = dir.cross(V3.UP);
      if (side.lengthSqr() < 1.0E-6) {
         side = new V3(1.0, 0.0, 0.0);
      }

      side = side.normalize();
      V3 up = side.cross(dir).normalize();
      double step = Math.max(0.35, reach / count(48, f.density()));

      for (double d = 0.0; d <= reach; d += step) {
         V3 p = start.add(dir.scale(d));
         V3 j = side.scale((rnd.nextDouble() - 0.5) * width * 0.4).add(up.scale((rnd.nextDouble() - 0.5) * width * 0.4));
         sink.spawn(VfxEmitter.Kind.GLOW, null, p.add(j), dir.scale(0.05), color, VfxColor.shade(color, 0.3), (float)(width * 1.9), 3, 0.0F);
         sink.spawn(VfxEmitter.Kind.CORE, null, p, V3.ZERO, core, color, (float)(width * 0.8), 2, 0.0F);
      }

      // two spiral strands wrapping the beam
      if (b.spiral() > 0.0) {
         double sstep = Math.max(0.5, step * 1.5);

         for (double d = 0.0; d <= reach; d += sstep) {
            for (int strand = 0; strand < 2; strand++) {
               double ang = d * 0.9 * b.spiral() + age * 0.8 + strand * Math.PI;
               V3 off = side.scale(Math.cos(ang) * width * 1.3).add(up.scale(Math.sin(ang) * width * 1.3));
               sink.spawn(VfxEmitter.Kind.GLOW, null, start.add(dir.scale(d)).add(off), off.scale(0.05), VfxColor.hot(color, 0.35), color, (float)(width * 0.5), 6, 0.0F);
            }
         }
      }

      // rings that travel down the beam
      for (double d = age * 1.4 % 4.0; d <= reach; d += 4.0) {
         int pts = count(10, f.density());

         for (int i = 0; i < pts; i++) {
            double ang = TAU * i / pts;
            V3 out = side.scale(Math.cos(ang)).add(up.scale(Math.sin(ang)));
            sink.spawn(VfxEmitter.Kind.GLOW, null, start.add(dir.scale(d)).add(out.scale(width * 1.6)), out.scale(0.06), color, VfxColor.shade(color, 0.4), (float)(width * 0.45), 4, 0.0F);
         }
      }

      // muzzle flare and the blast where the beam lands
      sink.spawn(VfxEmitter.Kind.CORE, null, start, V3.ZERO, VfxEmitter.whiteish(color), color, (float)(width * 3.0), 2, 0.0F);
      if (reach >= b.length() * f.scale() * 0.99) {
         V3 end = start.add(dir.scale(reach));
         sink.spawn(VfxEmitter.Kind.GLOW, null, end, V3.ZERO, color, color, (float)(width * 4.5), 3, 0.0F);
         int n = count(6, f.density());

         for (int i = 0; i < n; i++) {
            V3 v = randomUnit(rnd).scale(0.2 + rnd.nextDouble() * 0.3).sub(dir.scale(0.15));
            sink.spawn(VfxEmitter.Kind.SPARK, null, end, v, VfxColor.hot(color, 0.6), color, 0.09F, 10 + rnd.nextInt(8), 0.04F);
         }

         if (age % 3 == 0) {
            sink.spawn(VfxEmitter.Kind.SMOKE, null, end, randomUnit(rnd).scale(0.05).add(0.0, 0.05, 0.0), VfxColor.dust(color, 0.6), 0xFF404040, (float)(width * 2.5), 24, 0.0F);
         }
      }

      return age + 1 < duration;
   }

   static boolean lightning(VfxPart.Lightning l, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      int color = l.color() != 0 ? l.color() : 0xFFA8E4FF;
      // lightning flickers: it skips a frame now and then, but always shows on the first
      if (age > 0 && rnd.nextDouble() < 0.3) {
         return age + 1 < l.durationTicks();
      } else {
         double len = l.length() * f.scale();
         V3 base = f.anchor().add(V3.of(l.offset()));
         V3 from;
         V3 to;
         if (l.fromSky()) {
            from = base.add((rnd.nextDouble() - 0.5) * len * 0.3, len, (rnd.nextDouble() - 0.5) * len * 0.3);
            to = base;
         } else {
            from = base;
            to = f.target() != null ? f.target() : base.add(f.dir().scale(len));
         }

         List<V3> bolt = bolt(from, to, l.jitter(), rnd);
         trace(bolt, color, 1.0, f, rnd, sink);

         for (int b = 0; b < l.branches(); b++) {
            V3 at = bolt.get(1 + rnd.nextInt(bolt.size() - 2));
            V3 heading = to.sub(from).normalize().add(randomUnit(rnd).scale(0.9)).normalize();
            List<V3> branch = bolt(at, at.add(heading.scale(len * (0.15 + rnd.nextDouble() * 0.2))), l.jitter() * 0.8, rnd);
            trace(branch, color, 0.55, f, rnd, sink);
         }

         sink.spawn(VfxEmitter.Kind.CORE, null, to, V3.ZERO, VfxColor.WHITE, color, 2.6F, 2, 0.0F);
         int n = count(8, f.density());

         for (int i = 0; i < n; i++) {
            V3 v = randomUnit(rnd).scale(0.25 + rnd.nextDouble() * 0.25).add(0.0, 0.12, 0.0);
            sink.spawn(VfxEmitter.Kind.SPARK, null, to, v, VfxColor.hot(color, 0.7), color, 0.08F, 8 + rnd.nextInt(8), 0.05F);
         }

         return age + 1 < l.durationTicks();
      }
   }

   private static void trace(List<V3> path, int color, double weight, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      double spacing = 0.28 / Math.max(0.35, f.density());

      for (int i = 0; i + 1 < path.size(); i++) {
         V3 a = path.get(i);
         V3 b = path.get(i + 1);
         double d = a.distance(b);
         int n = Math.max(1, (int)Math.ceil(d / spacing));

         for (int k = 0; k < n; k++) {
            V3 p = a.add(b.sub(a).scale((double)k / n));
            sink.spawn(VfxEmitter.Kind.CORE, null, p, V3.ZERO, VfxColor.WHITE, color, (float)(0.2 * weight), 2, 0.0F);
            if (k % 2 == 0) {
               sink.spawn(VfxEmitter.Kind.GLOW, null, p, V3.ZERO, color, VfxColor.shade(color, 0.3), (float)(0.65 * weight), 3, 0.0F);
            }
         }
      }
   }

   /** Midpoint displacement: a jagged path from a to b. */
   static List<V3> bolt(V3 a, V3 b, double jitter, SplittableRandom rnd) {
      List<V3> pts = new ArrayList<>();
      pts.add(a);
      pts.add(b);
      double offset = a.distance(b) * 0.22 * jitter;

      for (int depth = 0; depth < 5; depth++) {
         List<V3> next = new ArrayList<>(pts.size() * 2);

         for (int i = 0; i + 1 < pts.size(); i++) {
            V3 p = pts.get(i);
            V3 q = pts.get(i + 1);
            next.add(p);
            next.add(p.add(q).scale(0.5).add(randomUnit(rnd).scale(offset * (rnd.nextDouble() - 0.5) * 2.0)));
         }

         next.add(pts.getLast());
         pts = next;
         offset *= 0.55;
      }

      return pts;
   }

   static boolean dome(VfxPart.Dome d, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 center = f.anchor().add(V3.of(d.offset()));
      double floor = sink.groundY(center) + 0.05;
      int color = d.color() != 0 ? d.color() : 0xFF9040FF;
      int second = d.secondaryColor() != 0 ? d.secondaryColor() : VfxColor.hot(color, 0.5);
      double full = d.radius() * f.scale();
      int expand = Math.max(1, d.expandTicks());
      boolean opening = expand > 1 && age < expand;
      double radius = opening ? full * easeOutBack((double)(age + 1) / expand) : full;
      int closing = d.durationTicks() - age;
      double fadeOut = closing < 12 ? closing / 12.0 : 1.0;
      int seg = Math.max(8, d.segments());
      // barrier shell: meridians and parallels of a hemisphere, drawn a slice at a time so it shimmers
      int shell = count(opening ? 150 : (int)(70 * fadeOut) + 6, f.density());

      for (int i = 0; i < shell; i++) {
         boolean meridian = rnd.nextBoolean();
         double theta;
         double phi;
         if (meridian) {
            theta = TAU * rnd.nextInt(seg) / seg + age * 0.004;
            phi = rnd.nextDouble() * Math.PI / 2.0;
         } else {
            theta = rnd.nextDouble() * TAU;
            phi = Math.PI / 2.0 * (rnd.nextInt(Math.max(2, seg / 4)) + 1) / (Math.max(2, seg / 4) + 1);
         }

         V3 n = new V3(Math.cos(theta) * Math.cos(phi), Math.sin(phi), Math.sin(theta) * Math.cos(phi));
         V3 p = new V3(center.x(), floor, center.z()).add(n.scale(radius));
         int c = rnd.nextDouble() < 0.25 ? second : color;
         sink.spawn(VfxEmitter.Kind.GLOW, null, p, V3.ZERO, c, VfxColor.shade(c, 0.5), (float)(0.55 * Math.max(0.4, fadeOut)), opening ? 6 : 12, 0.0F);
      }

      if (opening) {
         // the white-hot edge of the unfolding barrier, and the floor tearing at its foot
         int edge = count(28, f.density());

         for (int i = 0; i < edge; i++) {
            double theta = TAU * i / edge + rnd.nextDouble() * 0.1;
            V3 out = new V3(Math.cos(theta), 0.0, Math.sin(theta));
            V3 p = new V3(center.x(), floor + 0.2, center.z()).add(out.scale(radius));
            sink.spawn(VfxEmitter.Kind.CORE, null, p, out.scale(0.1), VfxColor.WHITE, color, 0.5F, 4, 0.0F);
            if (i % 3 == 0) {
               sink.spawn(VfxEmitter.Kind.SMOKE, null, p, out.scale(0.15).add(0.0, 0.05, 0.0), VfxColor.dust(color, 0.6), 0xFF303030, 1.3F, 20, 0.0F);
               sink.spawn(VfxEmitter.Kind.DEBRIS, null, p, out.scale(0.1).add(0.0, 0.3 + rnd.nextDouble() * 0.2, 0.0), 0, 0, 1.0F, 30, 0.08F);
            }
         }

         // a spike of light up the middle as the domain opens
         if (age < 4) {
            for (double y = 0.0; y < full * 0.8; y += 0.6) {
               sink.spawn(VfxEmitter.Kind.CORE, null, new V3(center.x(), floor + y, center.z()), new V3(0.0, 0.3, 0.0), VfxColor.WHITE, color, 0.9F, 4, 0.0F);
            }
         }
      }

      // floor sigil: two circles and a rotating star, refreshed every few ticks
      if (age % 4 == 0 && fadeOut > 0.3) {
         double rot = age * 0.03;
         double sigil = Math.min(radius, full);
         int pts = count(40, f.density());

         for (int i = 0; i < pts; i++) {
            double a = TAU * i / pts;
            sink.spawn(VfxEmitter.Kind.GLOW, null, new V3(center.x() + Math.cos(a) * sigil * 0.95, floor + 0.08, center.z() + Math.sin(a) * sigil * 0.95), V3.ZERO, second, second, 0.35F, 8, 0.0F);
            sink.spawn(VfxEmitter.Kind.GLOW, null, new V3(center.x() + Math.cos(-a) * sigil * 0.55, floor + 0.08, center.z() + Math.sin(-a) * sigil * 0.55), V3.ZERO, color, color, 0.3F, 8, 0.0F);
         }

         for (int k = 0; k < 5; k++) {
            double a0 = rot + TAU * k / 5.0;
            double a1 = rot + TAU * (k + 2) / 5.0;
            V3 p0 = new V3(center.x() + Math.cos(a0) * sigil * 0.95, floor + 0.08, center.z() + Math.sin(a0) * sigil * 0.95);
            V3 p1 = new V3(center.x() + Math.cos(a1) * sigil * 0.95, floor + 0.08, center.z() + Math.sin(a1) * sigil * 0.95);
            int n = count(10, f.density());

            for (int i = 0; i <= n; i++) {
               sink.spawn(VfxEmitter.Kind.GLOW, null, p0.add(p1.sub(p0).scale((double)i / n)), V3.ZERO, VfxColor.hot(second, 0.3), second, 0.28F, 8, 0.0F);
            }
         }
      }

      // motes drifting up inside the domain
      int motes = count(5, f.density());

      for (int i = 0; i < motes; i++) {
         double a = rnd.nextDouble() * TAU;
         double r = Math.sqrt(rnd.nextDouble()) * radius * 0.9;
         V3 p = new V3(center.x() + Math.cos(a) * r, floor + rnd.nextDouble() * radius * 0.3, center.z() + Math.sin(a) * r);
         sink.spawn(VfxEmitter.Kind.GLOW, null, p, new V3(0.0, 0.04 + rnd.nextDouble() * 0.04, 0.0), second, color, 0.22F, 30, -0.001F);
      }

      return age + 1 < d.durationTicks();
   }

   static boolean vortex(VfxPart.Vortex v, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 center = f.anchor().add(V3.of(v.offset()));
      int color = v.color() != 0 ? v.color() : 0xFF70C8FF;
      double radius = v.radius() * f.scale();
      double height = v.height() * f.scale();
      int arms = Math.max(1, v.arms());
      int per = count(10, f.density());
      double grow = Math.min(1.0, (age + 1) / 5.0);
      double fade = Math.min(1.0, (v.durationTicks() - age) / 5.0);

      for (int arm = 0; arm < arms; arm++) {
         for (int i = 0; i < per; i++) {
            double u = (i + rnd.nextDouble()) / per;
            double spiralR = radius * grow * (v.inward() ? 1.0 - u * 0.85 : 0.15 + u * 0.85);
            double ang = age * 0.45 * v.spin() + TAU * arm / arms + u * TAU * 1.25;
            V3 out = new V3(Math.cos(ang), 0.0, Math.sin(ang));
            V3 tangent = new V3(-out.z(), 0.0, out.x()).scale(v.spin() >= 0.0 ? 1.0 : -1.0);
            V3 p = center.add(out.scale(spiralR)).add(0.0, height * (v.inward() ? u * 0.4 : u) - height * 0.2, 0.0);
            V3 vel = tangent.scale(0.12 * Math.abs(v.spin())).add(out.scale(v.inward() ? -0.05 : 0.05));
            sink.spawn(VfxEmitter.Kind.GLOW, null, p, vel, VfxColor.lerp(color, VfxColor.hot(color, 0.6), u), VfxColor.shade(color, 0.4), (float)(0.32 * fade + 0.08), 5, 0.0F);
         }
      }

      // the dense, white-hot ball at the eye of the vortex
      double pulse = 1.0 + 0.2 * Math.sin(age * 1.3);
      sink.spawn(VfxEmitter.Kind.CORE, null, center.add(0.0, height * 0.1, 0.0), V3.ZERO, VfxColor.hot(color, 0.85), color, (float)(radius * 0.55 * pulse * grow * fade + 0.1), 2, 0.0F);
      sink.spawn(VfxEmitter.Kind.GLOW, null, center.add(0.0, height * 0.1, 0.0), V3.ZERO, color, color, (float)(radius * 1.2 * pulse * grow * fade + 0.2), 2, 0.0F);
      // debris and sparks sucked into the eye
      if (v.inward() && rnd.nextDouble() < 0.8) {
         V3 from = center.add(randomUnit(rnd).scale(radius * 2.2));
         sink.spawn(VfxEmitter.Kind.SPARK, null, from, center.sub(from).scale(0.14), VfxColor.hot(color, 0.5), color, 0.07F, 7, 0.0F);
      }

      return age + 1 < v.durationTicks();
   }

   static boolean pillar(VfxPart.Pillar p, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 base = f.anchor().add(V3.of(p.offset()));
      double floor = sink.groundY(base);
      base = new V3(base.x(), Math.min(base.y(), floor + 0.05), base.z());
      int color = p.color() != 0 ? p.color() : 0xFFFFD060;
      int core = p.coreColor() != 0 ? p.coreColor() : VfxColor.hot(color, 0.8);
      int duration = p.durationTicks();
      double rise = easeOutCubic(Math.min(1.0, (age + 1) / 4.0));
      double fade = age >= duration - 6 ? Math.max(0.1, (duration - age) / 6.0) : 1.0;
      double height = p.height() * f.scale() * rise;
      double radius = p.radius() * f.scale() * fade * (1.0 + 0.1 * Math.sin(age * 1.9));
      int n = count(36, f.density());

      for (int i = 0; i < n; i++) {
         double y = rnd.nextDouble() * height;
         double a = rnd.nextDouble() * TAU;
         V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
         // the column narrows toward the top
         double r = radius * (1.0 - 0.35 * y / Math.max(1.0, height)) * (0.75 + rnd.nextDouble() * 0.35);
         sink.spawn(VfxEmitter.Kind.GLOW, null, base.add(out.scale(r)).add(0.0, y, 0.0), new V3(0.0, 0.5 + rnd.nextDouble() * 0.4, 0.0), color, VfxColor.shade(color, 0.3), (float)(0.5 + rnd.nextDouble() * 0.4), 5, 0.0F);
         if (i % 2 == 0) {
            sink.spawn(VfxEmitter.Kind.CORE, null, base.add(out.scale(r * 0.3)).add(0.0, y, 0.0), new V3(0.0, 0.7, 0.0), core, color, (float)(0.45 * fade + 0.1), 4, 0.0F);
         }
      }

      // the base: a swirling skirt of light, dust rolling outward and sparks thrown up
      int skirt = count(10, f.density());

      for (int i = 0; i < skirt; i++) {
         double a = TAU * i / skirt + age * 0.5;
         V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
         sink.spawn(VfxEmitter.Kind.GLOW, null, base.add(out.scale(radius * 1.3)).add(0.0, 0.1, 0.0), out.scale(0.15).add(0.0, 0.05, 0.0), color, VfxColor.shade(color, 0.5), 0.45F, 7, 0.0F);
         if (age < 8 && i % 2 == 0) {
            sink.spawn(VfxEmitter.Kind.SMOKE, null, base.add(out.scale(radius * 1.5)).add(0.0, 0.2, 0.0), out.scale(0.2), VfxColor.dust(color, 0.7), 0xFF383838, 1.2F, 22, 0.0F);
         }
      }

      if (age < 3) {
         int chunks = count(10, f.density());

         for (int i = 0; i < chunks; i++) {
            double a = rnd.nextDouble() * TAU;
            V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
            sink.spawn(VfxEmitter.Kind.DEBRIS, null, base.add(out.scale(radius * 1.4)), out.scale(0.15).add(0.0, 0.45 + rnd.nextDouble() * 0.3, 0.0), 0, 0, 1.0F, 30, 0.08F);
         }
      }

      int sparks = count(4, f.density());

      for (int i = 0; i < sparks; i++) {
         double a = rnd.nextDouble() * TAU;
         V3 p0 = base.add(Math.cos(a) * radius, rnd.nextDouble() * height * 0.5, Math.sin(a) * radius);
         sink.spawn(VfxEmitter.Kind.SPARK, null, p0, new V3(Math.cos(a) * 0.08, 0.5 + rnd.nextDouble() * 0.5, Math.sin(a) * 0.08), VfxColor.hot(color, 0.6), color, 0.09F, 12 + rnd.nextInt(8), 0.02F);
      }

      return age + 1 < duration;
   }

   static boolean shockwave(VfxPart.Shockwave w, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 c0 = f.anchor().add(V3.of(w.offset()));
      double floor = sink.groundY(c0) + 0.1;
      V3 center = new V3(c0.x(), floor, c0.z());
      int color = w.color() != 0 ? w.color() : 0xFFFFE0B0;
      double full = w.radius() * f.scale();
      double t = easeOutCubic((double)(age + 1) / w.durationTicks());
      double radius = full * t;
      double speed = full / w.durationTicks();
      if (age == 0) {
         // cracks shoot out from the point of impact and glow for a moment
         for (int k = 0; k < w.cracks(); k++) {
            double a = TAU * k / Math.max(1, w.cracks()) + rnd.nextDouble() * 0.5;
            double len = full * (0.45 + rnd.nextDouble() * 0.45);
            V3 heading = new V3(Math.cos(a), 0.0, Math.sin(a));
            V3 p = center;

            for (double d = 0.0; d < len; d += 0.35) {
               heading = heading.add((rnd.nextDouble() - 0.5) * 0.35, 0.0, (rnd.nextDouble() - 0.5) * 0.35).normalize();
               p = p.add(heading.scale(0.35));
               sink.spawn(VfxEmitter.Kind.GLOW, null, p, V3.ZERO, VfxColor.hot(color, 0.3), VfxColor.shade(color, 0.7), (float)(0.24 * (1.0 - d / len) + 0.08), 22 + rnd.nextInt(10), 0.0F);
            }
         }

         sink.spawn(VfxEmitter.Kind.CORE, null, center.add(0.0, 0.4, 0.0), V3.ZERO, VfxColor.WHITE, color, (float)Math.min(4.0, 1.0 + full * 0.3), 3, 0.0F);
      }

      int pts = count(Math.max(16, (int)(radius * 7.0)), f.density());

      for (int i = 0; i < pts; i++) {
         double a = TAU * (i + rnd.nextDouble()) / pts;
         V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
         V3 p = center.add(out.scale(radius));
         // a wall of dust riding the wave front, with a thin bright line at its foot
         sink.spawn(VfxEmitter.Kind.SMOKE, null, p.add(0.0, 0.1, 0.0), out.scale(speed * 0.4).add(0.0, 0.03 + rnd.nextDouble() * 0.04, 0.0), VfxColor.dust(color, 0.75), 0xFF505050, (float)(0.9 * (1.1 - t)), 16 + rnd.nextInt(8), 0.0F);
         if (i % 2 == 0) {
            sink.spawn(VfxEmitter.Kind.GLOW, null, p, out.scale(speed * 0.3), color, VfxColor.shade(color, 0.5), (float)(0.4 * (1.15 - t)), 4, 0.0F);
         }
      }

      int chunks = count(Math.max(1, w.debris() / Math.max(1, w.durationTicks())), f.density());

      for (int i = 0; i < chunks; i++) {
         double a = rnd.nextDouble() * TAU;
         V3 out = new V3(Math.cos(a), 0.0, Math.sin(a));
         sink.spawn(VfxEmitter.Kind.DEBRIS, null, center.add(out.scale(radius)), out.scale(0.1 + rnd.nextDouble() * 0.1).add(0.0, 0.35 + rnd.nextDouble() * 0.35, 0.0), 0, 0, 1.0F, 30, 0.08F);
      }

      return age + 1 < w.durationTicks();
   }

   static boolean orbit(VfxPart.Orbit o, int age, VfxEmitter.Frame f, SplittableRandom rnd, VfxEmitter.Sink sink) {
      V3 center = f.anchor().add(V3.of(o.offset()));
      int color = o.color() != 0 ? o.color() : 0xFFFFE080;
      double radius = o.radius() * f.scale();
      double fade = 1.0;

      for (int i = 0; i < o.count(); i++) {
         double a = age * 0.16 * o.speed() + TAU * i / o.count();
         double y = o.height() + 0.35 * Math.sin(age * 0.11 + i * 1.7);
         V3 p = center.add(Math.cos(a) * radius, y, Math.sin(a) * radius);
         sink.spawn(VfxEmitter.Kind.CORE, null, p, V3.ZERO, VfxColor.hot(color, 0.7), color, (float)(0.22 * fade + 0.02), 2, 0.0F);
         sink.spawn(VfxEmitter.Kind.GLOW, null, p, V3.ZERO, color, VfxColor.shade(color, 0.6), (float)(0.38 * fade + 0.02), 8, 0.0F);
      }

      return age + 1 < o.durationTicks();
   }

   // ---------------------------------------------------------------- helpers

   static int count(int base, double density) {
      return Math.max(1, (int)Math.round(base * density));
   }

   static int whiteish(int color) {
      return VfxColor.hot(color, 0.9);
   }

   static double easeOutCubic(double t) {
      t = Math.max(0.0, Math.min(1.0, t));
      double u = 1.0 - t;
      return 1.0 - u * u * u;
   }

   static double easeOutBack(double t) {
      t = Math.max(0.0, Math.min(1.0, t));
      double c1 = 1.70158;
      double c3 = c1 + 1.0;
      return 1.0 + c3 * Math.pow(t - 1.0, 3.0) + c1 * Math.pow(t - 1.0, 2.0);
   }

   static V3 randomUnit(SplittableRandom r) {
      double z = r.nextDouble() * 2.0 - 1.0;
      double a = r.nextDouble() * TAU;
      double s = Math.sqrt(1.0 - z * z);
      return new V3(s * Math.cos(a), z, s * Math.sin(a));
   }
}
