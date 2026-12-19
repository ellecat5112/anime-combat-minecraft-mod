package dev.animecombat.server;

import dev.animecombat.core.id.ContentId;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.stat.StatBlock;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

public final class Domains {
   private static final Map<UUID, Domains.Active> ACTIVE = new HashMap<>();
   private static final Map<UUID, Long> SIMPLE = new HashMap<>();
   public static BiConsumer<LivingEntity, Integer> BURNOUT = (caster, ticks) -> {};

   private Domains() {
   }

   public static void simpleDomain(LivingEntity e, int ticks) {
      SIMPLE.put(e.getUUID(), WorldEffects.now() + ticks);
   }

   public static boolean inDomain(LivingEntity e) {
      Domains.Active a = ACTIVE.get(e.getUUID());
      return a != null && a.until() > WorldEffects.now();
   }

   static void expand(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      ServerLevel level = (ServerLevel)caster.level();
      boolean barrier = ability.param("barrier", 1.0) > 0.0;
      double radius = ability.param("radius", barrier ? 9.0 : 14.0);
      int duration = (int)Math.max(40.0, ability.param("duration", 200.0));
      int interval = (int)Math.max(5.0, ability.param("interval", 20.0));
      int burnout = (int)ability.param("burnout", 400.0);
      double amplify = ability.param("amplify", 1.3);
      Vec3 center = caster.position();
      ACTIVE.put(caster.getUUID(), new Domains.Active(center, radius, WorldEffects.now() + duration));
      if (barrier) {
         BlockState shell = AbilityExecutors.blockState(ability.option("block", "minecraft:black_concrete"));
         int r = (int)Math.round(radius);
         BlockPos c = BlockPos.containing(center);

         for (int x = -r; x <= r; x++) {
            for (int y = -r; y <= r; y++) {
               for (int z = -r; z <= r; z++) {
                  double d = Math.sqrt(x * x + y * y + z * z);
                  if (d <= r + 0.5 && d >= r - 0.5) {
                     WorldEffects.placeTemporary(level, c.offset(x, y, z), shell, duration);
                  }
               }
            }
         }
      }

      String scatter = ability.option("scatter", "");
      if (!scatter.isEmpty()) {
         BlockState deco = AbilityExecutors.blockState(scatter);
         RandomSource rnd = caster.getRandom();
         BlockPos c = BlockPos.containing(center);
         int r = (int)radius - 1;

         for (int i = 0; i < r * r; i++) {
            BlockPos p = c.offset(rnd.nextInt(2 * r + 1) - r, 0, rnd.nextInt(2 * r + 1) - r);

            for (int dy = 2; dy >= -3; dy--) {
               BlockPos q = p.above(dy);
               if (level.getBlockState(q).isAir() && !level.getBlockState(q.below()).isAir()) {
                  if (q.distSqr(c) < r * r) {
                     WorldEffects.placeTemporary(level, q, deco, duration);
                  }
                  break;
               }
            }
         }
      }

      String familiar = ability.option("summon", "");
      if (!familiar.isEmpty()) {
         Map<String, Double> p = new HashMap<>(ability.params());
         p.put("duration", (double)duration);
         p.put("count", ability.param("summon_count", 1.0));
         p.remove("damage");
         Map<String, String> o = new HashMap<>(ability.options());
         o.put("entity", familiar);
         AbilityExecutors.summon(
            caster,
            new AbilityDef(
               ability.id(),
               ability.powerId(),
               ability.display(),
               ability.requirements(),
               ability.costs(),
               ability.modeStage(),
               ability.cooldownTicks(),
               AbilityExecutors.SUMMON,
               p,
               o,
               null,
               ability.unlockPath(),
               ability.tags()
            ),
            stats
         );
      }

      float dmgFinal = AbilityExecutors.damage(caster, ability, stats);
      UUID id = caster.getUUID();
      int[] pulse = new int[]{0};
      WorldEffects.repeat(duration, interval, () -> {
         if (caster.isAlive() && !caster.isRemoved()) {
            for (LivingEntity e : AbilityExecutors.around(caster, center, radius)) {
               Long simple = SIMPLE.get(e.getUUID());
               if (simple == null || simple <= WorldEffects.now()) {
                  float d = inDomain(e) ? dmgFinal * 0.5F : dmgFinal;
                  HitEffects.hit(caster, e, ability, d, center);
                  e.setInvulnerableTime(0);
               }
            }

            HitEffects.onSelf(caster, selfOnly(ability));
            if (pulse[0]++ % Math.max(1, 40 / interval) == 0) {
               VfxSender.send(caster, ability.vfx(), center, new Vec3(0.0, 1.0, 0.0), null);
            }
         }
      });
      WorldEffects.later(duration, () -> {
         ACTIVE.remove(id);
         if (caster.isAlive() && !caster.isRemoved()) {
            if (burnout > 0) {
               caster.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, burnout / 2, 0), caster);
               caster.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, burnout / 4, 0), caster);
               BURNOUT.accept(caster, burnout);
            }
         }
      });
      if (amplify <= 1.0) {
         ACTIVE.remove(id);
      }

      VfxSender.send(caster, ability.vfx(), center, new Vec3(0.0, 1.0, 0.0), null);
      if (ability.vfx() != null) {
         // the one-off opening: barrier unfolding, letterbox, impact frame. Clients without it just skip it.
         VfxSender.send(caster, ContentId.of(ability.vfx().namespace(), ability.vfx().path() + "_open"), center, caster.getLookAngle(), null);
      }
   }

   private static AbilityDef selfOnly(AbilityDef a) {
      Map<String, Double> p = new HashMap<>();
      a.params().forEach((k, v) -> {
         if (k.equals("heal") || k.startsWith("restore_")) {
            p.put(k, v * 0.25);
         }
      });
      Map<String, String> o = new HashMap<>();
      if (a.options().containsKey("self_effects")) {
         o.put("self_effects", a.options().get("self_effects"));
      }

      return new AbilityDef(
         a.id(), a.powerId(), a.display(), a.requirements(), a.costs(), a.modeStage(), a.cooldownTicks(), a.behavior(), p, o, null, a.unlockPath(), a.tags()
      );
   }

   static void clear() {
      ACTIVE.clear();
      SIMPLE.clear();
   }

   static {
      AbilityExecutors.addDamageModifier((caster, ability) -> {
         if (ability.behavior().equals(AbilityExecutors.DOMAIN)) {
            return 1.0;
         } else {
            Domains.Active a = ACTIVE.get(caster.getUUID());
            return a != null && a.until() > WorldEffects.now() ? 1.3 : 1.0;
         }
      });
   }

   private record Active(Vec3 center, double radius, long until) {
   }
}
