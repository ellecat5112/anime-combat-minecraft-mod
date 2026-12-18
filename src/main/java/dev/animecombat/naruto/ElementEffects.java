package dev.animecombat.naruto;

import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

public final class ElementEffects {
   private ElementEffects() {
   }

   public static void onHit(LivingEntity attacker, LivingEntity target, String element, int tier) {
      if (element != null && target.level() instanceof ServerLevel level) {
         int var9 = 2 + tier;
         switch (element) {
            case "fire":
               target.igniteForSeconds(var9);
               break;
            case "ice":
               target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, var9 * 20, 1), attacker);
               target.setTicksFrozen(Math.max(target.getTicksFrozen(), target.getTicksRequiredToFreeze() + var9 * 20));
               break;
            case "lightning":
               target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 20, 3), attacker);
               target.addEffect(new MobEffectInstance(MobEffects.GLOWING, var9 * 20, 0), attacker);
               break;
            case "wind":
               Vec3 away = target.position().subtract(attacker.position());
               away = new Vec3(away.x, 0.0, away.z);
               if (away.lengthSqr() > 1.0E-4) {
                  away = away.normalize().scale(0.4 + 0.2 * tier);
               }

               target.push(away.x, 0.2, away.z);
               break;
            case "poison":
               target.addEffect(new MobEffectInstance(MobEffects.POISON, var9 * 20, tier >= 3 ? 1 : 0), attacker);
               break;
            case "drain":
               attacker.heal(0.5F * tier + 0.5F);
               break;
            case "dark":
               target.addEffect(new MobEffectInstance(MobEffects.WITHER, var9 * 20, 0), attacker);
               break;
            case "holy":
               target.addEffect(new MobEffectInstance(MobEffects.GLOWING, var9 * 20, 0), attacker);
               attacker.heal(0.5F * tier);
               break;
            case "chakra":
               target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, var9 * 20, 0), attacker);
               break;
            case "water":
               target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, var9 * 20, 0), attacker);
               break;
            case "earth":
               target.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, var9 * 20, 1), attacker);
               break;
            default:
               return;
         }

         ParticleOptions p = particle(element);
         level.sendParticles(p, target.getX(), target.getY() + target.getBbHeight() * 0.6, target.getZ(), 6, 0.25, 0.3, 0.25, 0.02);
      }
   }

   public static ParticleOptions particle(String element) {
      if (element == null) {
         return ParticleTypes.CRIT;
      } else {
         return switch (element) {
            case "fire" -> ParticleTypes.FLAME;
            case "ice" -> ParticleTypes.SNOWFLAKE;
            case "lightning" -> ParticleTypes.ELECTRIC_SPARK;
            case "wind" -> ParticleTypes.CLOUD;
            case "poison" -> ParticleTypes.ITEM_SLIME;
            case "drain" -> ParticleTypes.DAMAGE_INDICATOR;
            case "dark" -> ParticleTypes.SQUID_INK;
            case "holy" -> ParticleTypes.END_ROD;
            case "chakra" -> ParticleTypes.GLOW;
            case "water" -> ParticleTypes.SPLASH;
            case "earth" -> ParticleTypes.DUST_PLUME;
            default -> ParticleTypes.CRIT;
         };
      }
   }
}
