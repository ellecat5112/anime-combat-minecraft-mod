package dev.animecombat.client.vfx;

import dev.animecombat.AnimeCombat;
import dev.animecombat.vfx.VfxCue;
import dev.animecombat.vfx.VfxDef;
import dev.animecombat.vfx.VfxPart;
import dev.animecombat.vfx.VfxPart.Anchor;
import dev.animecombat.vfx.VfxPart.Aura;
import dev.animecombat.vfx.VfxPart.Burst;
import dev.animecombat.vfx.VfxPart.Camera;
import dev.animecombat.vfx.VfxPart.Projectile;
import dev.animecombat.vfx.VfxPart.Ring;
import dev.animecombat.vfx.VfxPart.Slash;
import dev.animecombat.vfx.VfxPart.Sound;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ParticleStatus;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

public final class VfxDispatcher {
   private static final int BASE_BUDGET = 400;
   private static final int MAX_INSTANCES = 256;
   private static final double CULL_DISTANCE = 96.0;
   private static final List<VfxDispatcher.Instance> ACTIVE = new ArrayList<>();
   private static final Map<String, Optional<ParticleOptions>> PARTICLES = new HashMap<>();
   private static int budget;

   private VfxDispatcher() {
   }

   public static void play(VfxCue cue) {
      Optional<VfxDef> def = VfxRegistry.get(cue.vfx());
      if (def.isEmpty()) {
         AnimeCombat.LOGGER.debug("No VFX definition for {}", cue.vfx());
      } else {
         LocalPlayer player = Minecraft.getInstance().player;
         if (player == null || !(player.position().distanceToSqr(cue.x(), cue.y(), cue.z()) > 9216.0)) {
            long seed = cue.seed();

            for (VfxPart part : def.get().parts()) {
               if (ACTIVE.size() >= 256) {
                  ACTIVE.removeFirst();
               }

               ACTIVE.add(new VfxDispatcher.Instance(part, cue, seed++));
            }
         }
      }
   }

   public static void tick(Minecraft mc) {
      CameraFeedback.tick();
      ModeAuras.tick(mc);
      ClientLevel level = mc.level;
      if (level != null && !mc.isPaused()) {
         ParticleStatus status = (ParticleStatus)mc.options.particles().get();

         budget = switch (status) {
            case ALL -> 400;
            case DECREASED -> 133;
            case MINIMAL -> 40;
            default -> throw new MatchException(null, null);
         };
         Iterator<VfxDispatcher.Instance> it = ACTIVE.iterator();

         while (it.hasNext()) {
            VfxDispatcher.Instance in = it.next();
            if (in.age >= 0 && !run(mc, level, in)) {
               it.remove();
            }

            in.age++;
         }
      }
   }

   public static void clear() {
      ACTIVE.clear();
      CameraFeedback.clear();
   }

   private static boolean run(Minecraft mc, ClientLevel level, VfxDispatcher.Instance in) {
      VfxCue cue = in.cue;
      Vec3 anchor = anchor(level, in.part.anchor(), cue);
      Vec3 dir = new Vec3(cue.dirX(), cue.dirY(), cue.dirZ());
      if (dir.lengthSqr() < 1.0E-6) {
         dir = new Vec3(0.0, 0.0, 1.0);
      }

      dir = dir.normalize();

      return switch (in.part) {
         case Slash s -> slash(level, in, s, anchor, dir);
         case Ring r -> ring(level, in, r, anchor, dir);
         case Projectile p -> projectile(level, in, p, anchor, dir);
         case Aura a -> aura(level, in, a, anchor);
         case Burst b -> {
            Vec3 at = anchor.add(b.offset().x(), b.offset().y(), b.offset().z());

            for (int i = 0; i < b.count(); i++) {
               Vec3 v = randomUnit(in.random).scale(b.speed() * cue.scale());
               Vec3 o = randomUnit(in.random).scale(b.spread() * in.random.nextDouble());
               emit(level, b.particle(), b.color(), at.add(o), v);
            }

            yield false;
         }
         case Sound sx -> {
            Identifier sid = Identifier.tryParse(sx.sound());
            SoundEvent ev = sid == null ? null : (SoundEvent)BuiltInRegistries.SOUND_EVENT.getOptional(sid).orElse(null);
            if (ev != null) {
               float pitch = sx.pitch() + (in.random.nextFloat() * 2.0F - 1.0F) * sx.pitchVariance();
               level.playLocalSound(anchor.x, anchor.y, anchor.z, ev, SoundSource.PLAYERS, sx.volume(), pitch, false);
            }

            yield false;
         }
         case Camera c -> {
            camera(mc, c, cue, anchor);
            yield false;
         }
         default -> throw new MatchException(null, null);
      };
   }

   private static boolean slash(ClientLevel level, VfxDispatcher.Instance in, Slash s, Vec3 anchor, Vec3 dir) {
      Vec3 center = anchor.add(s.offset().x(), s.offset().y(), s.offset().z());
      Vec3 up = new Vec3(0.0, 1.0, 0.0);
      Vec3 right = dir.cross(up);
      if (right.lengthSqr() < 1.0E-6) {
         right = new Vec3(1.0, 0.0, 0.0);
      }

      right = right.normalize();
      Vec3 localUp = right.cross(dir).normalize();
      double roll = Math.toRadians(s.rollDegrees());
      Vec3 r = right.scale(Math.cos(roll)).add(localUp.scale(Math.sin(roll)));
      int perTick = Math.max(1, (int)Math.ceil((double)s.segments() / s.durationTicks()));
      double arc = Math.toRadians(s.arcDegrees());

      for (int i = 0; i < perTick; i++) {
         double t = (double)(in.age * perTick + i) / Math.max(1, s.segments() - 1);
         if (t > 1.0) {
            break;
         }

         double a = -arc / 2.0 + arc * t;
         double taper = Math.sin(Math.PI * t);
         Vec3 radial = dir.scale(Math.cos(a)).add(r.scale(Math.sin(a)));
         Vec3 p = center.add(radial.scale(s.radius()));
         Vec3 jitter = randomUnit(in.random).scale(s.thickness() * taper);
         if (s.glowColor() != 0) {
            emit(level, s.particle(), s.glowColor(), p.add(radial.scale(s.thickness() * 1.5 * taper)).add(jitter), Vec3.ZERO, 1.6F + (float)taper);
         }

         emit(level, s.particle(), s.color(), p.add(jitter), Vec3.ZERO, 0.8F + (float)taper);
         if (s.edgeColor() != 0) {
            emit(level, s.particle(), s.edgeColor(), p.subtract(radial.scale(s.thickness() * 1.2 * taper)), Vec3.ZERO, 0.5F);
         }
      }

      return in.age + 1 < s.durationTicks();
   }

   private static boolean ring(ClientLevel level, VfxDispatcher.Instance in, Ring rg, Vec3 anchor, Vec3 dir) {
      Vec3 center = anchor.add(rg.offset().x(), rg.offset().y(), rg.offset().z());
      double t = rg.durationTicks() <= 1 ? 1.0 : (double)in.age / (rg.durationTicks() - 1);
      double radius = rg.startRadius() + (rg.endRadius() - rg.startRadius()) * t;
      Vec3 flat = new Vec3(dir.x, 0.0, dir.z);
      Vec3 fwd = flat.lengthSqr() < 1.0E-6 ? new Vec3(0.0, 0.0, 1.0) : flat.normalize();
      Vec3 side = new Vec3(-fwd.z, 0.0, fwd.x);
      double tilt = Math.toRadians(rg.tiltDegrees());
      Vec3 axisA = side;
      Vec3 axisB = fwd.scale(Math.cos(tilt)).add(0.0, Math.sin(tilt), 0.0);
      int segments = Math.max(4, rg.segments());
      double phase = in.random.nextDouble() * Math.PI * 2.0 / segments;

      for (int i = 0; i < segments; i++) {
         double a = phase + (Math.PI * 2) * i / segments;
         Vec3 p = center.add(axisA.scale(Math.cos(a) * radius)).add(axisB.scale(Math.sin(a) * radius));
         emit(level, rg.particle(), rg.color(), p, Vec3.ZERO, (float)(1.4 - 0.8 * t));
      }

      return in.age + 1 < rg.durationTicks();
   }

   private static boolean projectile(ClientLevel level, VfxDispatcher.Instance in, Projectile p, Vec3 anchor, Vec3 dir) {
      Vec3 start = anchor.add(p.offset().x(), p.offset().y(), p.offset().z());
      int life = p.lifetimeTicks();
      Entity target = in.cue.targetEntity() >= 0 ? level.getEntity(in.cue.targetEntity()) : null;
      if (target != null) {
         Vec3 to = target.position().add(0.0, target.getBbHeight() * 0.5, 0.0);
         dir = to.subtract(start).normalize();
         life = Math.min(life, (int)Math.ceil(to.distanceTo(start) / Math.max(0.05, p.speed())));
      }

      double t = in.age;
      Vec3 pos = start.add(dir.scale(p.speed() * t)).add(0.0, -0.5 * p.gravity() * t * t, 0.0);
      emit(level, p.headParticle(), p.color(), pos, Vec3.ZERO);

      for (int i = 0; i < p.trailDensity(); i++) {
         Vec3 back = pos.subtract(dir.scale(p.speed() * i / Math.max(1, p.trailDensity())));
         emit(level, p.trailParticle(), 0, back.add(randomUnit(in.random).scale(p.size() * 0.3)), Vec3.ZERO);
      }

      return in.age + 1 < life;
   }

   private static boolean aura(ClientLevel level, VfxDispatcher.Instance in, Aura a, Vec3 anchor) {
      Vec3 base = a.follow() ? anchor(level, a.anchor(), in.cue) : anchor;

      for (int i = 0; i < a.density(); i++) {
         double ang = in.random.nextDouble() * Math.PI * 2.0;
         Vec3 p = base.add(Math.cos(ang) * a.radius(), in.random.nextDouble() * a.height(), Math.sin(ang) * a.radius());
         emit(level, a.particle(), a.color(), p, new Vec3(0.0, 0.02, 0.0));
      }

      return in.age + 1 < a.durationTicks();
   }

   private static void camera(Minecraft mc, Camera c, VfxCue cue, Vec3 at) {
      Entity self = mc.player;
      if (self != null) {
         boolean involved = self.getId() == cue.sourceEntity() || self.getId() == cue.targetEntity();
         double falloff;
         if (involved) {
            falloff = 1.0;
         } else {
            if (!(c.radius() > 0.0)) {
               return;
            }

            double d = self.position().distanceTo(at);
            if (d > c.radius()) {
               return;
            }

            falloff = 1.0 - d / c.radius();
         }

         CameraFeedback.add(c.shakeIntensity() * falloff, c.shakeTicks(), c.fovPunch() * falloff, involved ? c.hitstopTicks() : 0);
      }
   }

   private static Vec3 anchor(ClientLevel level, Anchor anchor, VfxCue cue) {
      int id = switch (anchor) {
         case SOURCE -> cue.sourceEntity();
         case TARGET -> cue.targetEntity();
         case ORIGIN -> -1;
      };
      Entity e = id >= 0 ? level.getEntity(id) : null;
      return e != null ? e.position() : new Vec3(cue.x(), cue.y(), cue.z());
   }

   private static void emit(ClientLevel level, String particle, int color, Vec3 pos, Vec3 vel) {
      emit(level, particle, color, pos, vel, 1.0F);
   }

   private static void emit(ClientLevel level, String particle, int color, Vec3 pos, Vec3 vel, float scale) {
      if (budget > 0) {
         budget--;
         ParticleOptions opts = (ParticleOptions)(color != 0
            ? new DustParticleOptions(color & 16777215, Math.clamp(scale, 0.01F, 4.0F))
            : PARTICLES.computeIfAbsent(particle, VfxDispatcher::resolve).orElse(ParticleTypes.CRIT));
         level.addParticle(opts, pos.x, pos.y, pos.z, vel.x, vel.y, vel.z);
      }
   }

   private static Optional<ParticleOptions> resolve(String id) {
      Identifier rid = Identifier.tryParse(id);
      return rid == null
         ? Optional.empty()
         : BuiltInRegistries.PARTICLE_TYPE.getOptional(rid).filter(t -> t instanceof SimpleParticleType).map(t -> (ParticleOptions)t);
   }

   private static Vec3 randomUnit(RandomSource r) {
      double z = r.nextDouble() * 2.0 - 1.0;
      double a = r.nextDouble() * Math.PI * 2.0;
      double s = Math.sqrt(1.0 - z * z);
      return new Vec3(s * Math.cos(a), z, s * Math.sin(a));
   }

   private static final class Instance {
      final VfxPart part;
      final VfxCue cue;
      final RandomSource random;
      int age;

      Instance(VfxPart part, VfxCue cue, long seed) {
         this.part = part;
         this.cue = cue;
         this.random = RandomSource.create(seed);
         this.age = -part.delayTicks();
      }
   }
}
