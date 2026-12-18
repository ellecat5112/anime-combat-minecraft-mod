package dev.animecombat.server;

import dev.animecombat.AnimeCombat;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

public final class SignatureExecutors {
   public static final ContentId STRIKE = id("strike");
   public static final ContentId SWAP = id("swap");
   public static final ContentId VORTEX = id("vortex");
   public static final ContentId REPULSE = id("repulse");
   public static final ContentId SLASH = id("slash");
   public static final ContentId MARK = id("mark");
   public static final ContentId RESONANCE = id("resonance");
   public static final ContentId COMMAND = id("command");
   public static final ContentId SLAM = id("slam");
   public static final ContentId GAMBLE = id("gamble");
   public static final ContentId FREEZE_FRAME = id("freeze_frame");
   public static final ContentId INFINITY = id("infinity");
   private static final Map<UUID, Map<UUID, Long>> MARKS = new HashMap<>();

   private SignatureExecutors() {
   }

   static void registerAll() {
      AbilityExecutors.register(STRIKE, SignatureExecutors::strike);
      AbilityExecutors.register(SWAP, SignatureExecutors::swap);
      AbilityExecutors.register(VORTEX, SignatureExecutors::vortex);
      AbilityExecutors.register(REPULSE, SignatureExecutors::repulse);
      AbilityExecutors.register(SLASH, SignatureExecutors::slash);
      AbilityExecutors.register(MARK, SignatureExecutors::mark);
      AbilityExecutors.register(RESONANCE, SignatureExecutors::resonance);
      AbilityExecutors.register(COMMAND, SignatureExecutors::command);
      AbilityExecutors.register(SLAM, SignatureExecutors::slam);
      AbilityExecutors.register(GAMBLE, SignatureExecutors::gamble);
      AbilityExecutors.register(FREEZE_FRAME, SignatureExecutors::freezeFrame);
      AbilityExecutors.register(INFINITY, SignatureExecutors::infinity);
   }

   private static void strike(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double reach = a.param("range", 4.0);
      LivingEntity t = lookTarget(caster, reach + 0.5, 0.7);
      Vec3 look = caster.getLookAngle();
      if (t == null) {
         VfxSender.send(caster, a.vfx(), caster.position(), look, null);
      } else {
         float dmg = AbilityExecutors.damage(caster, a, stats);
         double mult = 1.0;
         boolean crit = false;
         double chance = a.param("chance", 0.0);
         if (chance > 0.0 && caster.getRandom().nextDouble() < chance) {
            mult = a.param("crit", 2.5);
            crit = true;
         }

         if (a.param("weakpoint", 0.0) > 0.0) {
            mult = a.param("crit", 1.6) + (t.getHealth() > t.getMaxHealth() * 0.5F ? 0.2 : 0.0);
            crit = true;
         }

         float total = (float)(dmg * mult);
         boolean magic = a.param("magic", 0.0) > 0.0;
         ServerLevel level = (ServerLevel)caster.level();
         if (magic) {
            t.hurtServer(level, caster.damageSources().indirectMagic(caster, caster), total);
            HitEffects.hit(caster, t, a, 0.0F, caster.position());
            String raise = a.option("entity", "");
            if (!raise.isEmpty() && !t.isAlive() && !(t instanceof Player)) {
               spawnFor(caster, raise, t.position(), 600);
            }
         } else {
            HitEffects.hit(caster, t, crit ? AbilityExecutors.withDefault(a, "knockback", 1.2) : a, total, caster.position());
         }

         VfxSender.send(caster, a.vfx(), caster.position(), look, t);
         if (crit) {
            VfxSender.send(caster, variant(a, "crit"), t.position(), look, t);
            if (chance > 0.0) {
               caster.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 200, 0), caster);
               caster.addEffect(new MobEffectInstance(MobEffects.SPEED, 200, 0), caster);
               overlay(caster, Component.literal("BLACK FLASH").withStyle(new ChatFormatting[]{ChatFormatting.DARK_RED, ChatFormatting.BOLD}));
            }
         }

         double echo = a.param("echo", 0.0);
         if (echo > 0.0) {
            float second = (float)(total * echo);
            WorldEffects.later(8, () -> {
               if (t.isAlive() && caster.isAlive()) {
                  t.setInvulnerableTime(0);
                  HitEffects.hit(caster, t, a, second, caster.position());
                  VfxSender.send(caster, variant(a, "crit"), t.position(), look, t);
               }
            });
         }
      }
   }

   private static void swap(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double range = a.param("range", 24.0);
      LivingEntity t = lookTarget(caster, range, 0.6);
      if (t == null) {
         t = nearestInCone(caster, range, 0.92);
      }

      Vec3 from = caster.position();
      Vec3 look = caster.getLookAngle();
      if (t == null) {
         VfxSender.send(caster, a.vfx(), from, look, null);
      } else {
         float dmg = AbilityExecutors.damage(caster, a, stats);
         boolean swapped = !(a.param("feint", 0.0) > 0.0) || !caster.getRandom().nextBoolean();
         if (a.param("others", 0.0) > 0.0) {
            LivingEntity first = t;
            LivingEntity second = AbilityExecutors.around(caster, first.position(), 12.0)
               .stream()
               .filter(e -> e != first)
               .min(Comparator.comparingDouble(e -> e.distanceToSqr(first)))
               .orElse(null);
            if (second != null && swapped) {
               Vec3 p1 = first.position();
               Vec3 p2 = second.position();
               place(first, p2, null);
               place(second, p1, null);
               HitEffects.hit(caster, second, a, dmg, p1);
            }

            HitEffects.hit(caster, first, a, dmg, first.position());
         } else if (swapped) {
            Vec3 there = t.position();
            place(caster, there, from);
            place(t, from, there);
            if (dmg > 0.0F || !a.option("effects", "").isEmpty()) {
               HitEffects.hit(caster, t, a, dmg, there);
            }
         } else {
            HitEffects.hit(caster, t, a, 0.0F, from);
            caster.addEffect(new MobEffectInstance(MobEffects.SPEED, 40, 1), caster);
         }

         VfxSender.send(caster, a.vfx(), from, look, t);
      }
   }

   private static void place(LivingEntity e, Vec3 to, Vec3 faceTo) {
      float yaw = e.getYRot();
      float pitch = e.getXRot();
      if (faceTo != null) {
         double dx = faceTo.x - to.x;
         double dz = faceTo.z - to.z;
         if (dx * dx + dz * dz > 1.0E-4) {
            yaw = (float)(Mth.atan2(dz, dx) * 180.0F / (float)Math.PI) - 90.0F;
         }

         pitch = 0.0F;
      }

      e.setDeltaMovement(Vec3.ZERO);
      e.teleportTo((ServerLevel)e.level(), to.x, to.y, to.z, Set.of(), yaw, pitch, true);
      e.setYHeadRot(yaw);
      e.resetFallDistance();
   }

   private static void vortex(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      Vec3 at = AbilityExecutors.targetPoint(caster, a.param("range", 20.0)).add(0.0, 1.0, 0.0);
      double radius = a.param("radius", 5.0);
      double pull = a.param("pull", 0.4);
      int duration = (int)Math.max(10.0, a.param("duration", 40.0));
      float dmg = AbilityExecutors.damage(caster, a, stats);
      int pulses = Math.max(1, duration / 10);
      AbilityDef noPush = AbilityExecutors.withDefault(a, "knockback", 0.0);
      int[] tick = new int[]{0};
      WorldEffects.repeat(duration, 2, () -> {
         if (caster.isAlive()) {
            for (LivingEntity e : AbilityExecutors.around(caster, at, radius)) {
               Vec3 to = at.subtract(e.getBoundingBox().getCenter());
               double len = to.length();
               if (len > 0.3) {
                  Vec3 v = to.normalize().scale(pull * Math.min(1.0, len / 2.0) + 0.05);
                  e.setDeltaMovement(v);
                  e.resetFallDistance();
                  sync(e);
               }

               if (tick[0] % 10 == 0) {
                  e.setInvulnerableTime(0);
                  HitEffects.hit(caster, e, noPush, dmg / pulses * 1.6F, at);
               }
            }

            if (tick[0] % 10 == 0) {
               VfxSender.send(caster, a.vfx(), at, new Vec3(0.0, 1.0, 0.0), null);
            }

            tick[0] += 2;
         }
      });
   }

   private static void repulse(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      AbilityExecutors.Shot shot = AbilityExecutors.shoot(caster, eye, look, a.param("range", 26.0), false, 0.5);
      Vec3 at = shot.end();
      float dmg = AbilityExecutors.damage(caster, a, stats);
      AbilityDef blast = AbilityExecutors.withDefault(AbilityExecutors.withDefault(a, "knockback", 2.6), "launch", 0.6);

      for (LivingEntity e : AbilityExecutors.around(caster, at, a.param("radius", 3.5))) {
         HitEffects.hit(caster, e, blast, shot.hits().contains(e) ? dmg : dmg * 0.75F, at.subtract(look.scale(0.5)));
      }

      HitEffects.explodeAt(caster, a, at);
      VfxSender.send(caster, a.vfx(), eye, look, shot.hits().isEmpty() ? null : (Entity)shot.hits().get(0));
      VfxSender.send(caster, variant(a, "impact"), at, look, null);
   }

   private static void slash(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      double radius = a.param("radius", 0.0);
      List<LivingEntity> targets;
      Vec3 at;
      if (radius > 0.0) {
         at = AbilityExecutors.targetPoint(caster, a.param("range", 18.0));
         targets = AbilityExecutors.around(caster, at, radius);
      } else {
         AbilityExecutors.Shot shot = AbilityExecutors.shoot(caster, eye, look, a.param("range", 22.0), true, a.param("width", 0.6));
         at = shot.end();
         targets = shot.hits();
      }

      int count = Math.clamp((long)a.param("count", 1.0), 1, 12);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      double percent = a.param("percent", 0.0);
      AbilityDef cut = AbilityExecutors.withDefault(a, "knockback", 0.0);

      for (int i = 0; i < count; i++) {
         int n = i;
         WorldEffects.later(i * 2, () -> {
            if (caster.isAlive()) {
               for (LivingEntity t : targets) {
                  if (t.isAlive()) {
                     float each = (float)(dmg / count + percent * t.getMaxHealth() / count);
                     t.setInvulnerableTime(0);
                     HitEffects.hit(caster, t, n == count - 1 ? a : cut, each, eye);
                  }
               }

               if (n > 0) {
                  VfxSender.send(caster, variant(a, "cut"), radius > 0.0 ? at : eye, look, targets.isEmpty() ? null : (Entity)targets.get(0));
               }
            }
         });
      }

      VfxSender.send(caster, a.vfx(), radius > 0.0 ? at : eye, look, targets.isEmpty() ? null : (Entity)targets.get(0));
   }

   private static void mark(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      int count = Math.clamp((long)a.param("count", 1.0), 1, 8);
      double spread = a.param("spread", 14.0);
      int duration = (int)a.param("duration", 400.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      LivingEntity first = null;

      for (int i = 0; i < count; i++) {
         double t = count == 1 ? 0.0 : (double)i / (count - 1) - 0.5;
         Vec3 dir = look.yRot((float)Math.toRadians(-t * spread));
         AbilityExecutors.Shot shot = AbilityExecutors.shoot(caster, eye, dir, a.param("range", 28.0), false, 0.4);

         for (LivingEntity h : shot.hits()) {
            HitEffects.hit(caster, h, a, dmg, eye);
            h.setInvulnerableTime(0);
            addMark(caster, h, duration);
            if (first == null) {
               first = h;
            }
         }
      }

      VfxSender.send(caster, a.vfx(), eye, look, first);
   }

   private static void addMark(LivingEntity caster, LivingEntity target, int ticks) {
      MARKS.computeIfAbsent(caster.getUUID(), k -> new HashMap<>()).put(target.getUUID(), WorldEffects.now() + ticks);
      target.addEffect(new MobEffectInstance(MobEffects.GLOWING, ticks, 0, false, false), caster);
   }

   public static List<LivingEntity> marked(LivingEntity caster, double range) {
      Map<UUID, Long> m = MARKS.get(caster.getUUID());
      List<LivingEntity> out = new ArrayList<>();
      if (m == null) {
         return out;
      } else {
         long now = WorldEffects.now();
         m.values().removeIf(until -> until < now);
         if (m.isEmpty()) {
            MARKS.remove(caster.getUUID());
            return out;
         } else {
            ServerLevel level = (ServerLevel)caster.level();

            for (UUID id : m.keySet()) {
               if (level.getEntity(id) instanceof LivingEntity le && le.isAlive() && le.distanceTo(caster) <= range) {
                  out.add(le);
               }
            }

            return out;
         }
      }
   }

   public static boolean hasMarks(LivingEntity caster) {
      return !marked(caster, 64.0).isEmpty();
   }

   private static void resonance(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      List<LivingEntity> targets = marked(caster, a.param("range", 64.0));
      float dmg = AbilityExecutors.damage(caster, a, stats);
      double splash = a.param("radius", 0.0);

      for (LivingEntity t : targets) {
         t.setInvulnerableTime(0);
         HitEffects.hit(caster, t, a, dmg, t.position().add(0.0, 2.0, 0.0));
         if (splash > 0.0) {
            for (LivingEntity e : AbilityExecutors.around(caster, t.position(), splash)) {
               if (e != t) {
                  HitEffects.hit(caster, e, a, dmg * 0.5F, t.position());
               }
            }
         }

         VfxSender.send(caster, variant(a, "impact"), t.position(), new Vec3(0.0, 1.0, 0.0), t);
      }

      if (a.param("consume", 0.0) > 0.0) {
         MARKS.remove(caster.getUUID());
      }

      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), targets.isEmpty() ? null : (Entity)targets.get(0));
   }

   private static void command(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      String word = a.option("word", "stop");
      double range = a.param("range", 10.0);
      double cos = Math.cos(Math.toRadians(a.param("angle", 80.0) / 2.0));
      int duration = (int)a.param("duration", 50.0);
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      float dmg = AbilityExecutors.damage(caster, a, stats);
      float strain = 0.0F;

      for (LivingEntity e : AbilityExecutors.around(caster, eye, range)) {
         Vec3 to = e.getBoundingBox().getCenter().subtract(eye);
         if (!(to.lengthSqr() > 1.0E-4) || !(to.normalize().dot(look) < cos)) {
            double resist = Math.clamp(e.getMaxHealth() / Math.max(20.0, caster.getMaxHealth() * 1.5), 0.0, 3.0);
            int ticks = (int)(duration / Math.max(1.0, resist));
            strain += (float)(0.5 + 0.5 * resist);
            switch (word) {
               case "blast":
                  HitEffects.hit(caster, e, AbilityExecutors.withDefault(AbilityExecutors.withDefault(a, "knockback", 2.8), "launch", 0.7), dmg, eye);
                  break;
               case "crush":
                  HitEffects.hit(caster, e, a, dmg * 1.3F, eye);
                  e.setDeltaMovement(e.getDeltaMovement().x * 0.2, -1.6, e.getDeltaMovement().z * 0.2);
                  sync(e);
                  effect(caster, e, MobEffects.SLOWNESS, ticks, 3);
                  break;
               case "twist":
                  HitEffects.hit(caster, e, a, dmg * 1.1F, eye);
                  effect(caster, e, MobEffects.NAUSEA, ticks * 2, 0);
                  effect(caster, e, MobEffects.WEAKNESS, ticks * 2, 1);
                  effect(caster, e, MobEffects.MINING_FATIGUE, ticks * 2, 1);
                  break;
               case "sleep":
                  HitEffects.hit(caster, e, a, dmg * 0.3F, eye);
                  effect(caster, e, MobEffects.BLINDNESS, ticks * 2, 0);
                  effect(caster, e, MobEffects.SLOWNESS, ticks * 2, 5);
                  if (e instanceof Mob m) {
                     m.setTarget(null);
                  }
                  break;
               case "die":
                  HitEffects.hit(caster, e, a, dmg * 2.0F, eye);
                  effect(caster, e, MobEffects.WITHER, ticks * 2, 1);
                  strain += 2.0F;
                  break;
               default:
                  HitEffects.hit(caster, e, a, dmg * 0.5F, eye);
                  root(caster, e, ticks);
            }
         }
      }

      float recoil = (float)a.param("recoil", 1.0) * strain;
      if (recoil > 0.0F && caster.getHealth() > 2.0F) {
         caster.hurtServer((ServerLevel)caster.level(), caster.damageSources().magic(), Math.min(recoil, caster.getHealth() - 1.0F));
      }

      VfxSender.send(caster, a.vfx(), caster.position(), look, null);
   }

   private static void root(LivingEntity caster, LivingEntity e, int ticks) {
      effect(caster, e, MobEffects.SLOWNESS, ticks, 9);
      effect(caster, e, MobEffects.JUMP_BOOST, ticks, 200);
      effect(caster, e, MobEffects.MINING_FATIGUE, ticks, 2);
      e.setDeltaMovement(0.0, Math.min(0.0, e.getDeltaMovement().y), 0.0);
      sync(e);
      if (e instanceof Mob m) {
         m.getNavigation().stop();
      }
   }

   private static void slam(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      Vec3 look = caster.getLookAngle();
      Vec3 flat = new Vec3(look.x, 0.0, look.z);
      flat = flat.lengthSqr() < 1.0E-4 ? Vec3.ZERO : flat.normalize();
      double distance = a.param("distance", 10.0);
      caster.setDeltaMovement(flat.scale(distance * 0.11).add(0.0, 0.95, 0.0));
      sync(caster);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      double radius = a.param("radius", 4.0);
      AbilityDef hit = AbilityExecutors.withDefault(a, "launch", 0.7);
      VfxSender.send(caster, variant(a, "leap"), caster.position(), look, null);
      boolean[] done = new boolean[]{false};
      int[] tick = new int[]{0};
      WorldEffects.repeat(40, 1, () -> {
         if (!done[0] && caster.isAlive()) {
            caster.resetFallDistance();
            tick[0]++;
            if (tick[0] > 4 && caster.onGround() || tick[0] >= 39) {
               done[0] = true;
               Vec3 at = caster.position();

               for (LivingEntity e : AbilityExecutors.around(caster, at, radius)) {
                  HitEffects.hit(caster, e, hit, dmg, at);
               }

               HitEffects.explodeAt(caster, a, at);
               VfxSender.send(caster, a.vfx(), at, look, null);
            }
         }
      });
   }

   private static void gamble(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double roll = caster.getRandom().nextDouble();
      int duration = (int)a.param("duration", 300.0);
      Vec3 look = caster.getLookAngle();
      if (roll < a.param("chance", 0.15)) {
         caster.heal(caster.getMaxHealth());
         effect(caster, caster, MobEffects.REGENERATION, duration, 3);
         effect(caster, caster, MobEffects.RESISTANCE, duration, 2);
         effect(caster, caster, MobEffects.STRENGTH, duration, 1);
         effect(caster, caster, MobEffects.SPEED, duration, 1);
         if (caster instanceof ServerPlayer p && CombatServer.running()) {
            for (String r : new String[]{"spirit", "stamina", "mode"}) {
               CombatServer.get().players().restoreResource(p, ContentId.of("animecombat", r), 1000.0);
            }
         }

         overlay(caster, Component.literal("JACKPOT!").withStyle(new ChatFormatting[]{ChatFormatting.GOLD, ChatFormatting.BOLD}));
         VfxSender.send(caster, variant(a, "crit"), caster.position(), look, null);
      } else if (roll < 0.6) {
         effect(caster, caster, MobEffects.SPEED, duration / 3, 0);
         effect(caster, caster, MobEffects.HASTE, duration / 3, 1);
         caster.heal(4.0F);
         overlay(caster, Component.literal("Reach... no jackpot this time.").withStyle(ChatFormatting.YELLOW));
      } else {
         overlay(caster, Component.literal("Miss.").withStyle(ChatFormatting.GRAY));
      }

      VfxSender.send(caster, a.vfx(), caster.position(), look, null);
   }

   private static void freezeFrame(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double range = a.param("range", 16.0);
      LivingEntity t = lookTarget(caster, range, 0.8);
      Vec3 from = caster.position();
      Vec3 look = caster.getLookAngle();
      VfxSender.send(caster, variant(a, "leap"), from, look, null);
      if (t == null) {
         AbilityExecutors.execute(caster, AbilityExecutors.withDefault(retarget(a, AbilityExecutors.BLINK), "distance", range * 0.6), stats);
      } else {
         Vec3 to = t.position().subtract(from);
         Vec3 dir = new Vec3(to.x, 0.0, to.z);
         dir = dir.lengthSqr() < 1.0E-4 ? Vec3.ZERO : dir.normalize();
         Vec3 stop = t.position().subtract(dir.scale(t.getBbWidth() / 2.0F + caster.getBbWidth() / 2.0F + 0.4));
         ServerLevel level = (ServerLevel)caster.level();
         if (level.noCollision(caster, caster.getBoundingBox().move(stop.subtract(from)))) {
            place(caster, stop, t.position());
         }

         float dmg = AbilityExecutors.damage(caster, a, stats);
         HitEffects.hit(caster, t, AbilityExecutors.withDefault(a, "knockback", 0.0), dmg, caster.position());
         root(caster, t, (int)a.param("duration", 30.0));
         VfxSender.send(caster, a.vfx(), caster.position(), look, t);
      }
   }

   private static void infinity(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      int duration = (int)a.param("duration", 100.0);
      double radius = a.param("radius", 3.0);
      effect(caster, caster, MobEffects.RESISTANCE, duration, 1);
      int[] tick = new int[]{0};
      WorldEffects.repeat(duration, 1, () -> {
         if (caster.isAlive()) {
            AABB box = caster.getBoundingBox().inflate(radius);

            for (Projectile p : caster.level().getEntitiesOfClass(Projectile.class, box, px -> px.getOwner() != caster)) {
               p.setDeltaMovement(Vec3.ZERO);
               p.setNoGravity(true);
               p.needsSync = true;
            }

            for (LivingEntity e : AbilityExecutors.around(caster, caster.position(), 1.6)) {
               Vec3 away = e.position().subtract(caster.position());
               away = new Vec3(away.x, 0.0, away.z);
               if (!(away.lengthSqr() < 1.0E-4)) {
                  e.setDeltaMovement(away.normalize().scale(0.35).add(0.0, 0.05, 0.0));
                  sync(e);
               }
            }

            if (tick[0]++ % 20 == 0) {
               VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), null);
            }
         }
      });
   }

   static LivingEntity lookTarget(LivingEntity caster, double range, double width) {
      AbilityExecutors.Shot shot = AbilityExecutors.shoot(caster, caster.getEyePosition(), caster.getLookAngle(), range, false, width);
      if (!shot.hits().isEmpty()) {
         return shot.hits().get(0);
      } else {
         return caster instanceof Mob m
               && m.getTarget() != null
               && m.getTarget().isAlive()
               && m.getTarget().distanceTo(caster) <= range + 1.0
               && HitEffects.canHit(caster, m.getTarget())
            ? m.getTarget()
            : null;
      }
   }

   private static LivingEntity nearestInCone(LivingEntity caster, double range, double cos) {
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      return AbilityExecutors.around(caster, eye, range).stream().filter(e -> {
         Vec3 to = e.getBoundingBox().getCenter().subtract(eye);
         return to.lengthSqr() > 1.0E-4 && to.normalize().dot(look) >= cos && caster.hasLineOfSight(e);
      }).min(Comparator.comparingDouble(e -> e.distanceToSqr(caster))).orElse(null);
   }

   private static void effect(LivingEntity caster, LivingEntity e, Holder<MobEffect> eff, int ticks, int amp) {
      if (ticks > 0) {
         e.addEffect(new MobEffectInstance(eff, ticks, amp), caster);
      }
   }

   private static void sync(Entity e) {
      e.needsSync = true;
      if (e instanceof ServerPlayer sp) {
         sp.connection.send(new ClientboundSetEntityMotionPacket(sp));
      }
   }

   private static void overlay(LivingEntity caster, Component msg) {
      if (caster instanceof ServerPlayer p) {
         p.sendOverlayMessage(msg);
      }
   }

   private static ContentId variant(AbilityDef a, String suffix) {
      return a.vfx() == null ? null : ContentId.of(a.vfx().namespace(), a.vfx().path() + "_" + suffix);
   }

   private static AbilityDef retarget(AbilityDef a, ContentId behavior) {
      return new AbilityDef(
         a.id(),
         a.powerId(),
         a.display(),
         a.requirements(),
         a.costs(),
         a.modeStage(),
         a.cooldownTicks(),
         behavior,
         a.params(),
         a.options(),
         a.vfx(),
         a.unlockPath(),
         a.tags()
      );
   }

   private static void spawnFor(LivingEntity caster, String entity, Vec3 at, int ticks) {
      Identifier tid = Identifier.tryParse(entity);
      EntityType<?> type = tid == null ? null : (EntityType)BuiltInRegistries.ENTITY_TYPE.getOptional(tid).orElse(null);
      if (type == null) {
         AnimeCombat.LOGGER.warn("unknown entity {} to raise", entity);
      } else {
         ServerLevel level = (ServerLevel)caster.level();
         Entity e = type.create(level, EntitySpawnReason.MOB_SUMMONED);
         if (e != null) {
            e.snapTo(at.x, at.y, at.z, caster.getYRot(), 0.0F);
            WorldEffects.addSummon(e, caster, ticks);
            AbilityExecutors.SUMMON_HOOK.accept(e, caster);
            level.addFreshEntity(e);
         }
      }
   }

   private static ContentId id(String path) {
      return ContentId.of("animecombat", path);
   }
}
