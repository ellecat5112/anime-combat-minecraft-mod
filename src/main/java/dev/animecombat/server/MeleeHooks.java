package dev.animecombat.server;

import dev.animecombat.combat.CombatEngine;
import dev.animecombat.combat.ComboTracker.Step;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.content.FightingStyleDef.Input;
import dev.animecombat.core.content.FightingStyleDef.Mobility;
import dev.animecombat.core.content.WeaponDef.Synergy;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.id.ContentId;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;

public final class MeleeHooks {
   private static final Map<UUID, MeleeHooks.Pending> PENDING = new HashMap<>();
   private static final double HEAVY_REACH = 3.5;

   private MeleeHooks() {
   }

   public static InteractionResult onAttack(Player player, Level level, InteractionHand hand, Entity target, EntityHitResult hit) {
      if (!level.isClientSide() && player instanceof ServerPlayer sp && CombatServer.running()) {
         CombatEngine engine = CombatServer.engine();
         PlayerDataManager.PlayerData data = CombatServer.get().players().get(sp);
         long now = CombatServer.get().server().getTickCount();
         float flat = 0.0F;
         float mult = 1.0F;
         Optional<WeaponDef> weapon = WeaponMatcher.match(engine.registry(), sp.getMainHandItem());
         if (weapon.isPresent()) {
            GateResult g = engine.gate().checkWeapon(data.slot(), data.session(), weapon.get().id());
            if (!g.allowed()) {
               PlayerDataManager.hint(sp, g.feedback());
               return InteractionResult.FAIL;
            }

            flat += (float)weapon.get().damageBonus();

            for (Synergy s : engine.gate().activeSynergies(data.slot(), weapon.get().id())) {
               mult *= (float)s.damageMultiplier();
               VfxSender.send(sp, s.vfx(), target.position(), sp.getLookAngle(), target);
            }
         }

         if (data.session().combatMode()) {
            Step step = engine.comboInput(data.slot(), data.session(), Input.LIGHT, now, new ServerRewardSink(sp));
            mult *= stepVisuals(sp, step, target);
         }

         if (flat != 0.0F || mult != 1.0F) {
            PENDING.put(sp.getUUID(), new MeleeHooks.Pending(now, flat, mult));
         }

         return InteractionResult.PASS;
      } else {
         return InteractionResult.PASS;
      }
   }

   static void heavyStrike(ServerPlayer sp, Step step) {
      ServerLevel level = sp.level();
      Vec3 eye = sp.getEyePosition();
      Vec3 end = eye.add(sp.getLookAngle().scale(3.5));
      EntityHitResult hit = ProjectileUtil.getEntityHitResult(
         level, sp, eye, end, new AABB(eye, end).inflate(1.0), e -> e instanceof LivingEntity && e != sp && e.isAlive(), 0.3F
      );
      Entity target = hit == null ? null : hit.getEntity();
      float mult = stepVisuals(sp, step, target);
      if (target != null) {
         float base = (float)sp.getAttributeValue(Attributes.ATTACK_DAMAGE);
         target.hurtServer(level, sp.damageSources().playerAttack(sp), base * mult);
      }
   }

   private static float stepVisuals(ServerPlayer sp, Step step, Entity target) {
      if (step.combo().isEmpty()) {
         return 1.0F;
      } else {
         ContentId vfx = step.step().vfx();
         if (step.finished() && step.combo().get().finisherVfx() != null) {
            vfx = step.combo().get().finisherVfx();
         }

         VfxSender.send(sp, vfx, sp.position(), sp.getLookAngle(), target);
         return (float)step.step().damageMultiplier();
      }
   }

   public static float modifyDamage(LivingEntity victim, DamageSource source, float amount) {
      if (CombatServer.running() && !victim.level().isClientSide()) {
         CombatServer cs = CombatServer.get();
         CombatEngine engine = CombatServer.engine();
         long now = cs.server().getTickCount();
         boolean landsFully = victim.getInvulnerableTime() <= 10;
         ServerPlayer attacker = source.getEntity() instanceof ServerPlayer p && p != victim ? p : null;
         if (attacker != null && source.getDirectEntity() == attacker) {
            MeleeHooks.Pending px = PENDING.remove(attacker.getUUID());
            if (px != null && px.tick == now) {
               amount = (amount + px.flat) * px.multiplier;
            }
         }

         if (victim instanceof ServerPlayer defender) {
            PlayerDataManager.PlayerData data = cs.players().get(defender);
            if (data.guarding(now)) {
               double reduction = data.slot()
                  .loadout()
                  .style()
                  .flatMap(engine.registry()::style)
                  .map(s -> s.mobility().guardDamageReduction())
                  .orElse(Mobility.DEFAULT.guardDamageReduction());
               amount *= (float)(1.0 - reduction);
            }

            boolean isHit = source.getEntity() != null || source.getDirectEntity() != null;
            if (isHit && landsFully) {
               amount = (float)engine.onHurt(data.slot(), data.session(), amount, true).result();
               data.stateChanged();
            } else if (isHit) {
               amount = (float)engine.progression().derived().mitigate(amount, engine.effective(data.slot(), data.session())).result();
            }
         }

         if (attacker != null && landsFully && amount > 0.0F) {
            PlayerDataManager.PlayerData datax = cs.players().get(attacker);
            engine.onHitDealt(datax.slot(), datax.session());
            datax.stateChanged();
            ProgressionHooks.recordDamage(victim, attacker, amount);
         }

         return amount;
      } else {
         return amount;
      }
   }

   static void clear() {
      PENDING.clear();
   }

   private record Pending(long tick, float flat, float multiplier) {
   }
}
