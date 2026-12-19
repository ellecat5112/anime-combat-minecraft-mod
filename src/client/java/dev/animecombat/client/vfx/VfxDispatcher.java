package dev.animecombat.client.vfx;

import dev.animecombat.AnimeCombat;
import dev.animecombat.client.anim.ActionPoses;
import dev.animecombat.fx.FxParticles;
import dev.animecombat.vfx.V3;
import dev.animecombat.vfx.VfxCue;
import dev.animecombat.vfx.VfxDef;
import dev.animecombat.vfx.VfxEmitter;
import dev.animecombat.vfx.VfxPart;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SplittableRandom;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.BlockPos.MutableBlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ParticleStatus;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Plays VFX cues. Geometry comes from the shared {@link VfxEmitter}; this class resolves anchors against live
 * entities, turns the emitter's particles into Minecraft particles, and routes sound, camera and screen parts.
 */
public final class VfxDispatcher {
   private static final int BASE_BUDGET = 900;
   private static final int MAX_INSTANCES = 384;
   private static final double CULL_DISTANCE = 128.0;
   private static final List<VfxDispatcher.Instance> ACTIVE = new ArrayList<>();
   private static final Map<String, Optional<ParticleOptions>> PARTICLES = new HashMap<>();
   private static int budget;
   private static double density = 1.0;

   private VfxDispatcher() {
   }

   public static void play(VfxCue cue) {
      Optional<VfxDef> def = VfxRegistry.get(cue.vfx());
      if (def.isEmpty()) {
         AnimeCombat.LOGGER.debug("No VFX definition for {}", cue.vfx());
      } else {
         LocalPlayer player = Minecraft.getInstance().player;
         if (player == null || !(player.position().distanceToSqr(cue.x(), cue.y(), cue.z()) > CULL_DISTANCE * CULL_DISTANCE)) {
            long seed = cue.seed();

            for (VfxPart part : def.get().parts()) {
               if (ACTIVE.size() >= MAX_INSTANCES) {
                  ACTIVE.removeFirst();
               }

               ACTIVE.add(new VfxDispatcher.Instance(part, cue, seed++));
            }

            if (cue.sourceEntity() >= 0 && !def.get().loop()) {
               String pose = def.get().resolvedPose();
               if (!pose.isEmpty()) {
                  ActionPoses.play(cue.sourceEntity(), pose, def.get().totalTicks());
               }
            }
         }
      }
   }

   public static void tick(Minecraft mc) {
      CameraFeedback.tick();
      ScreenFx.tick();
      ActionPoses.tick(mc);
      ModeAuras.tick(mc);
      ClientLevel level = mc.level;
      if (level != null && !mc.isPaused()) {
         ParticleStatus status = (ParticleStatus)mc.options.particles().get();

         density = switch (status) {
            case ALL -> 1.0;
            case DECREASED -> 0.45;
            case MINIMAL -> 0.15;
         };
         budget = (int)(BASE_BUDGET * density);
         VfxDispatcher.Sink sink = new VfxDispatcher.Sink(level);
         Iterator<VfxDispatcher.Instance> it = ACTIVE.iterator();

         while (it.hasNext()) {
            VfxDispatcher.Instance in = it.next();
            if (in.age >= 0 && !run(mc, level, in, sink)) {
               it.remove();
            }

            in.age++;
         }
      }
   }

   public static void clear() {
      ACTIVE.clear();
      CameraFeedback.clear();
      ScreenFx.clear();
      ActionPoses.clear();
   }

   private static boolean run(Minecraft mc, ClientLevel level, VfxDispatcher.Instance in, VfxDispatcher.Sink sink) {
      VfxCue cue = in.cue;
      Vec3 anchor = anchor(level, in.part.anchor(), cue);
      if (in.part instanceof VfxPart.Aura a && !a.follow()) {
         // a non-following aura stays where it started
         if (in.fixed == null) {
            in.fixed = anchor;
         }

         anchor = in.fixed;
      }

      return switch (in.part) {
         case VfxPart.Sound sx -> {
            Identifier sid = Identifier.tryParse(sx.sound());
            SoundEvent ev = sid == null ? null : (SoundEvent)BuiltInRegistries.SOUND_EVENT.getOptional(sid).orElse(null);
            if (ev != null) {
               float pitch = sx.pitch() + ((float)in.random.nextDouble() * 2.0F - 1.0F) * sx.pitchVariance();
               level.playLocalSound(anchor.x, anchor.y, anchor.z, ev, SoundSource.PLAYERS, sx.volume(), pitch, false);
            }

            yield false;
         }
         case VfxPart.Camera c -> {
            camera(mc, c, cue, anchor);
            yield false;
         }
         case VfxPart.Screen s -> {
            screen(mc, s, cue, anchor);
            yield false;
         }
         default -> {
            Vec3 d = new Vec3(cue.dirX(), cue.dirY(), cue.dirZ());
            V3 dir = d.lengthSqr() < 1.0E-6 ? new V3(0.0, 0.0, 1.0) : new V3(d.x, d.y, d.z).normalize();
            Entity target = cue.targetEntity() >= 0 ? level.getEntity(cue.targetEntity()) : null;
            V3 targetPos = target == null ? null : new V3(target.getX(), target.getY() + target.getBbHeight() * 0.5, target.getZ());
            VfxEmitter.Frame frame = new VfxEmitter.Frame(new V3(anchor.x, anchor.y, anchor.z), dir, targetPos, Math.max(0.1, cue.scale()), density);
            yield VfxEmitter.emit(in.part, in.age, frame, in.random, sink);
         }
      };
   }

   /** How strongly the local player feels a camera or screen part: 1 if involved, falling off with distance, 0 outside. */
   private static double feel(Minecraft mc, VfxCue cue, Vec3 at, double radius) {
      Entity self = mc.player;
      if (self == null) {
         return 0.0;
      } else if (self.getId() == cue.sourceEntity() || self.getId() == cue.targetEntity()) {
         return 1.0;
      } else if (!(radius > 0.0)) {
         return 0.0;
      } else {
         double d = self.position().distanceTo(at);
         return d > radius ? 0.0 : 1.0 - d / radius;
      }
   }

   private static void camera(Minecraft mc, VfxPart.Camera c, VfxCue cue, Vec3 at) {
      double falloff = feel(mc, cue, at, c.radius());
      if (falloff > 0.0) {
         boolean involved = falloff >= 1.0;
         CameraFeedback.add(c.shakeIntensity() * falloff, c.shakeTicks(), c.fovPunch() * falloff, involved ? c.hitstopTicks() : 0);
      }
   }

   private static void screen(Minecraft mc, VfxPart.Screen s, VfxCue cue, Vec3 at) {
      double falloff = feel(mc, cue, at, s.radius());
      // impact frames only for the people in the exchange or right next to it
      if (s.effect() == VfxPart.Screen.Effect.IMPACT && falloff < 0.6) {
         return;
      }

      if (falloff > 0.0) {
         ScreenFx.add(s.effect(), s.durationTicks(), s.color(), s.intensity() * falloff);
      }
   }

   private static Vec3 anchor(ClientLevel level, VfxPart.Anchor anchor, VfxCue cue) {
      int id = switch (anchor) {
         case SOURCE -> cue.sourceEntity();
         case TARGET -> cue.targetEntity();
         case ORIGIN -> -1;
      };
      Entity e = id >= 0 ? level.getEntity(id) : null;
      return e != null ? e.position() : new Vec3(cue.x(), cue.y(), cue.z());
   }

   private static Optional<ParticleOptions> resolve(String id) {
      Identifier rid = Identifier.tryParse(id);
      return rid == null
         ? Optional.empty()
         : BuiltInRegistries.PARTICLE_TYPE.getOptional(rid).filter(t -> t instanceof SimpleParticleType).map(t -> (ParticleOptions)t);
   }

   /** Turns emitter output into Minecraft particles, within this tick's budget. */
   private static final class Sink implements VfxEmitter.Sink {
      private final ClientLevel level;
      private final MutableBlockPos cursor = new MutableBlockPos();

      Sink(ClientLevel level) {
         this.level = level;
      }

      @Override
      public void spawn(VfxEmitter.Kind kind, String vanilla, V3 pos, V3 vel, int color, int fade, float size, int life, float gravity) {
         if (VfxDispatcher.budget > 0) {
            VfxDispatcher.budget--;

            ParticleOptions opts = switch (kind) {
               case GLOW -> new FxParticles.FxOptions(FxParticles.GLOW, color, fade, size, life, gravity);
               case CORE -> new FxParticles.FxOptions(FxParticles.CORE, color, fade, size, life, gravity);
               case SPARK -> new FxParticles.FxOptions(FxParticles.SPARK, color, fade, size, life, gravity);
               case SMOKE -> new FxParticles.FxOptions(FxParticles.SMOKE, color, fade, size, life, gravity);
               case DEBRIS -> this.debris(pos);
               case VANILLA -> VfxDispatcher.PARTICLES.computeIfAbsent(vanilla, VfxDispatcher::resolve).orElse(ParticleTypes.CRIT);
            };
            if (opts != null) {
               this.level.addParticle(opts, true, true, pos.x(), pos.y(), pos.z(), vel.x(), vel.y(), vel.z());
            }
         }
      }

      private ParticleOptions debris(V3 pos) {
         BlockState state = this.solidBelow(pos);
         return state == null ? null : new BlockParticleOption(ParticleTypes.BLOCK, state);
      }

      private BlockState solidBelow(V3 pos) {
         this.cursor.set(pos.x(), pos.y(), pos.z());

         for (int i = 0; i < 6; i++) {
            BlockState s = this.level.getBlockState(this.cursor);
            if (!s.isAir() && s.getRenderShape() != RenderShape.INVISIBLE && s.getFluidState().isEmpty()) {
               return s;
            }

            this.cursor.move(0, -1, 0);
         }

         return null;
      }

      @Override
      public double groundY(V3 at) {
         BlockPos.MutableBlockPos c = new BlockPos.MutableBlockPos();
         c.set(at.x(), at.y() + 0.5, at.z());

         for (int i = 0; i < 8; i++) {
            BlockState s = this.level.getBlockState(c);
            if (!s.getCollisionShape(this.level, c).isEmpty()) {
               return c.getY() + s.getCollisionShape(this.level, c).max(net.minecraft.core.Direction.Axis.Y);
            }

            c.move(0, -1, 0);
         }

         return at.y();
      }
   }

   private static final class Instance {
      final VfxPart part;
      final VfxCue cue;
      final SplittableRandom random;
      int age;
      Vec3 fixed;

      Instance(VfxPart part, VfxCue cue, long seed) {
         this.part = part;
         this.cue = cue;
         this.random = new SplittableRandom(seed);
         this.age = -part.delayTicks();
      }
   }
}
