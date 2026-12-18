package dev.animecombat.server;

import dev.animecombat.AnimeCombat;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Map.Entry;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.Holder;
import net.minecraft.core.Holder.Reference;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.Level.ExplosionInteraction;
import net.minecraft.world.phys.Vec3;

public final class HitEffects {
   private static final Map<String, List<HitEffects.EffectSpec>> PARSED = new ConcurrentHashMap<>();
   /** Lets a caster credit its hits to someone else (a mech credits its pilot). Returns null for the default source. */
   public static java.util.function.Function<LivingEntity, DamageSource> SOURCE_OVERRIDE = c -> null;

   private HitEffects() {
   }

   public static boolean canHit(LivingEntity caster, Entity e) {
      if (!(e instanceof LivingEntity le && e != caster && le.isAlive() && !e.isSpectator())) {
         return false;
      } else if (e instanceof ArmorStand) {
         return false;
      } else if (caster.isAlliedTo(e)) {
         return false;
      } else {
         return e instanceof OwnableEntity own && own.getOwner() == caster ? false : !WorldEffects.isSummonOf(e, caster);
      }
   }

   public static void hit(LivingEntity caster, LivingEntity target, AbilityDef ability, float damage, Vec3 from) {
      ServerLevel level = (ServerLevel)caster.level();
      DamageSource source = SOURCE_OVERRIDE.apply(caster);
      if (source == null) {
         source = caster instanceof ServerPlayer sp ? caster.damageSources().playerAttack(sp) : caster.damageSources().mobAttack(caster);
      }

      boolean hurt = damage <= 0.0F || target.hurtServer(level, source, damage);
      if (hurt || !(damage > 0.0F)) {
         double fire = ability.param("fire_seconds", 0.0);
         if (fire > 0.0) {
            target.igniteForSeconds((float)fire);
         }

         double freeze = ability.param("freeze_seconds", 0.0);
         if (freeze > 0.0) {
            target.setTicksFrozen(Math.max(target.getTicksFrozen(), target.getTicksRequiredToFreeze() + (int)(freeze * 40.0)));
         }

         for (HitEffects.EffectSpec spec : effects(ability.option("effects", ""))) {
            target.addEffect(new MobEffectInstance(spec.effect(), spec.ticks(), spec.amplifier()), caster);
         }

         double knockback = ability.param("knockback", 0.0);
         double launch = ability.param("launch", 0.0);
         double pull = ability.param("pull", 0.0);
         if (knockback != 0.0 || launch != 0.0 || pull != 0.0) {
            Vec3 motion = Vec3.ZERO;
            Vec3 away = target.position().subtract(from);
            away = new Vec3(away.x, 0.0, away.z);
            if (knockback != 0.0 && away.lengthSqr() > 1.0E-4) {
               motion = motion.add(away.normalize().scale(knockback));
            }

            if (pull != 0.0) {
               Vec3 to = caster.position().subtract(target.position());
               if (to.lengthSqr() > 1.0E-4) {
                  motion = motion.add(to.normalize().scale(pull)).add(0.0, 0.15 * pull, 0.0);
               }
            }

            if (launch != 0.0) {
               motion = motion.add(0.0, launch, 0.0);
            } else if (knockback > 0.0) {
               motion = motion.add(0.0, 0.25 * knockback, 0.0);
            }

            target.push(motion.x, motion.y, motion.z);
            target.needsSync = true;
            if (target instanceof ServerPlayer spx) {
               spx.connection.send(new ClientboundSetEntityMotionPacket(spx));
            }
         }

         double lifesteal = ability.param("lifesteal", 0.0);
         if (lifesteal > 0.0 && damage > 0.0F) {
            caster.heal((float)(damage * lifesteal));
         }
      }
   }

   public static void onSelf(LivingEntity caster, AbilityDef ability) {
      double heal = ability.param("heal", 0.0);
      if (heal > 0.0) {
         caster.heal((float)heal);
      }

      double absorption = ability.param("absorption", 0.0);
      if (absorption > 0.0) {
         caster.setAbsorptionAmount(Math.max(caster.getAbsorptionAmount(), (float)absorption));
      }

      double simple = ability.param("simple_domain", 0.0);
      if (simple > 0.0) {
         Domains.simpleDomain(caster, (int)(simple * 20.0));
      }

      for (HitEffects.EffectSpec spec : effects(ability.option("self_effects", ""))) {
         caster.addEffect(new MobEffectInstance(spec.effect(), spec.ticks(), spec.amplifier()), caster);
      }

      if (CombatServer.running() && caster instanceof ServerPlayer player) {
         for (Entry<String, Double> en : ability.params().entrySet()) {
            if (en.getKey().startsWith("restore_") && !(en.getValue() <= 0.0)) {
               String res = en.getKey().substring("restore_".length());
               ContentId id = res.contains(":") ? ContentId.parse(res) : ContentId.of("animecombat", res);
               CombatServer.get().players().restoreResource(player, id, en.getValue());
            }
         }
      }
   }

   public static void explodeAt(LivingEntity caster, AbilityDef ability, Vec3 at) {
      double power = ability.param("explode", 0.0);
      if (power > 0.0) {
         caster.level().explode(caster, at.x, at.y, at.z, (float)Math.min(power, 6.0), ExplosionInteraction.NONE);
      }
   }

   private static List<HitEffects.EffectSpec> effects(String list) {
      return list != null && !list.isBlank() ? PARSED.computeIfAbsent(list, HitEffects::parse) : List.of();
   }

   private static List<HitEffects.EffectSpec> parse(String list) {
      List<HitEffects.EffectSpec> out = new ArrayList<>();

      for (String raw : list.split(",")) {
         String[] parts = raw.trim().split(":");
         if (parts.length != 0 && !parts[0].isBlank()) {
            int i = 0;
            String ns = "minecraft";
            if (parts.length > 1 && !isNumber(parts[1])) {
               ns = parts[0];
               i = 1;
            }

            Identifier id = Identifier.tryBuild(ns, parts[i]);
            if (id != null) {
               Optional<Reference<MobEffect>> effect = BuiltInRegistries.MOB_EFFECT.get(id);
               if (effect.isEmpty()) {
                  AnimeCombat.LOGGER.warn("Unknown mob effect '{}' in ability params", id);
               } else {
                  double seconds = parts.length > i + 1 ? Double.parseDouble(parts[i + 1]) : 3.0;
                  int amp = parts.length > i + 2 ? Integer.parseInt(parts[i + 2]) : 0;
                  out.add(new HitEffects.EffectSpec((Holder<MobEffect>)effect.get(), (int)Math.round(seconds * 20.0), Math.max(0, amp)));
               }
            }
         }
      }

      return List.copyOf(out);
   }

   private static boolean isNumber(String s) {
      try {
         Double.parseDouble(s);
         return true;
      } catch (NumberFormatException var2) {
         return false;
      }
   }

   private record EffectSpec(Holder<MobEffect> effect, int ticks, int amplifier) {
   }
}
