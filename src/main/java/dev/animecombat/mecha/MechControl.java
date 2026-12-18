package dev.animecombat.mecha;

import dev.animecombat.network.Payloads;
import dev.animecombat.server.HitEffects;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/** Routes the pilot's controls to their frame, and keeps the pilot safe inside it. */
public final class MechControl {
   private static final Identifier EARLY = Identifier.fromNamespaceAndPath("animecombat", "mech_controls");

   private MechControl() {
   }

   /** The frame this player is piloting (first seat), or null. */
   public static MechEntity piloting(Player p) {
      return p != null && p.getVehicle() instanceof MechEntity m && m.getFirstPassenger() == p ? m : null;
   }

   public static boolean useAbility(ServerPlayer p, int index) {
      MechEntity m = piloting(p);
      return m != null && m.fire(p, index);
   }

   public static boolean comboKey(ServerPlayer p, Payloads.ComboKey key) {
      MechEntity m = piloting(p);
      if (m == null) {
         return false;
      }
      switch (key) {
         case HEAVY -> {
            LivingEntity best = null;
            double bestD = Double.MAX_VALUE;
            Vec3 eye = p.getEyePosition();
            Vec3 look = p.getLookAngle();
            double reach = m.def().meleeReach() + m.def().width();
            for (Entity e : m.level().getEntities(m, m.getBoundingBox().inflate(reach), x -> x instanceof LivingEntity && x != p && x.isAlive())) {
               Vec3 to = e.getBoundingBox().getCenter().subtract(eye);
               double d = to.length();
               if (d < bestD && to.normalize().dot(look) > 0.5 && !m.isAlliedTo(e)) {
                  bestD = d;
                  best = (LivingEntity)e;
               }
            }
            if (best != null) {
               m.melee(p, best);
            }
         }
         case GUARD, GUARD_HOLD -> {
            if (m.energy() > 2.0F) {
               m.setEnergy(m.energy() - 2.0F);
               m.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 12, 2, false, false));
            }
         }
      }
      return true;
   }

   public static boolean movement(ServerPlayer p, Payloads.Movement mv) {
      MechEntity m = piloting(p);
      if (m == null) {
         return false;
      }
      if (mv.kind() == Payloads.MoveKind.DASH) {
         m.boost();
      }
      return true;
   }

   /** Damage a frame deals: the frame strikes, its pilot gets the credit. */
   public static DamageSource source(MechEntity m) {
      Player pilot = m.pilot();
      return pilot != null ? m.damageSources().mobProjectile(m, pilot) : m.damageSources().mobAttack(m);
   }

   static void register() {
      java.util.function.Function<LivingEntity, DamageSource> before = HitEffects.SOURCE_OVERRIDE;
      HitEffects.SOURCE_OVERRIDE = c -> c instanceof MechEntity m ? source(m) : before.apply(c);

      AttackEntityCallback.EVENT.addPhaseOrdering(EARLY, Event.DEFAULT_PHASE);
      AttackEntityCallback.EVENT.register(EARLY, (player, level, hand, target, hit) -> {
         MechEntity m = piloting(player);
         if (m == null) {
            return player.getVehicle() instanceof MechEntity v && v == target ? InteractionResult.FAIL : InteractionResult.PASS;
         }
         if (target == m || m.hasPassenger(target)) {
            return InteractionResult.FAIL;
         }
         if (level.isClientSide()) {
            return InteractionResult.PASS;
         }
         m.melee((ServerPlayer)player, target);
         return InteractionResult.SUCCESS;
      });

      ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> {
         if (entity instanceof Player p && p.getVehicle() instanceof MechEntity m && m.def().hidePilot()) {
            if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
               return true;
            }
            if (source.is(DamageTypes.IN_WALL) || source.is(DamageTypes.DROWN) || source.is(DamageTypes.FALL) || source.is(DamageTypes.CRAMMING)) {
               return false;
            }
            if (source.getEntity() != m && entity.level() instanceof ServerLevel sl) {
               m.hurtServer(sl, source, amount);
            }
            return false;
         }
         return true;
      });
   }
}
