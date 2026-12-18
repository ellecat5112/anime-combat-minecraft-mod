package dev.animecombat.jjk;

import dev.animecombat.server.Domains;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ClipContext.Block;
import net.minecraft.world.level.ClipContext.Fluid;
import net.minecraft.world.level.Level.ExplosionInteraction;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

public class CursedToolItem extends Item {
   private final String effect;
   private final String ns;
   private final String label;

   public CursedToolItem(Properties properties, String effect, String ns, String label) {
      super(properties);
      this.effect = effect;
      this.ns = ns;
      this.label = label;
   }

   public String effect() {
      return this.effect;
   }

   public void hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
      super.hurtEnemy(stack, target, attacker);
      if (attacker.level() instanceof ServerLevel level) {
         String var9 = this.effect;
         switch (var9) {
            case "nullify":
            case "inverted":
               for (MobEffectInstance fx : List.copyOf(target.getActiveEffects())) {
                  if (((MobEffect)fx.getEffect().value()).isBeneficial()) {
                     target.removeEffect(fx.getEffect());
                  }
               }

               target.setAbsorptionAmount(0.0F);
               if (target instanceof JjkMob m) {
                  m.brain().burnout(this.effect.equals("inverted") ? 160 : 100);
               }

               level.playSound(null, target.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 1.0F, 0.6F);
               if (this.effect.equals("inverted")) {
                  bonus(level, target, attacker, 4.0F, true);
               }
               break;
            case "store":
               float stored = (attacker.getMaxHealth() - attacker.getHealth()) * 0.5F;
               if (stored > 1.0F) {
                  bonus(level, target, attacker, Math.min(stored, 20.0F), false);
                  level.playSound(null, target.blockPosition(), (SoundEvent)SoundEvents.GENERIC_EXPLODE.value(), SoundSource.PLAYERS, 0.6F, 1.6F);
               }
               break;
            case "festering":
               target.addEffect(new MobEffectInstance(MobEffects.WITHER, 100, 1), attacker);
               target.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0), attacker);
               break;
            case "flame":
               target.igniteForSeconds(5.0F);
               level.sendParticles(ParticleTypes.FLAME, target.getX(), target.getY(1.0), target.getZ(), 20, 0.4, 0.6, 0.4, 0.02);
               break;
            case "lightning":
               target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 3), attacker);
               break;
            case "exorcist":
               if (target instanceof Enemy) {
                  bonus(level, target, attacker, 6.0F, false);
               }
               break;
            case "soul":
               bonus(level, target, attacker, 5.0F, true);
               break;
            case "execute":
               if (target.getHealth() < target.getMaxHealth() * 0.3F && !(target instanceof Player)) {
                  bonus(level, target, attacker, 1000.0F, true);
                  level.playSound(null, target.blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.PLAYERS, 1.0F, 0.5F);
               }
               break;
            case "chain":
               Vec3 to = attacker.position().subtract(target.position());
               if (to.lengthSqr() > 0.001) {
                  target.push(to.normalize().scale(0.6));
               }
               break;
            case "cloud":
               Vec3 away = target.position().subtract(attacker.position());
               if (away.lengthSqr() > 0.001) {
                  target.push(away.normalize().scale(1.6).add(0.0, 0.35, 0.0));
               }

               target.needsSync = true;
               break;
            case "simple":
               Domains.simpleDomain(attacker, 60);
               break;
            case "explode":
               level.explode(attacker, target.getX(), target.getY(0.5), target.getZ(), 1.2F, ExplosionInteraction.NONE);
               bonus(level, target, attacker, 3.0F, true);
               break;
            case "freeze":
               target.setTicksFrozen(Math.max(target.getTicksFrozen(), 200));
               target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 2), attacker);
               level.sendParticles(ParticleTypes.SNOWFLAKE, target.getX(), target.getY(1.0), target.getZ(), 24, 0.4, 0.6, 0.4, 0.02);
               break;
            case "transmute":
               bonus(level, target, attacker, 2.0F, true);
               if (attacker.getRandom().nextFloat() < 0.25F) {
                  target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 4), attacker);
               }
               break;
            case "spark":
               target.igniteForSeconds(4.0F);
         }
      }
   }

   private static void bonus(ServerLevel level, LivingEntity target, LivingEntity attacker, float amount, boolean magic) {
      target.setInvulnerableTime(0);
      DamageSource src = magic
         ? level.damageSources().indirectMagic(attacker, attacker)
         : (attacker instanceof Player p ? level.damageSources().playerAttack(p) : level.damageSources().mobAttack(attacker));
      target.hurtServer(level, src, amount);
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      if (!this.effect.equals("slash") && !this.effect.equals("lightning") && !this.effect.equals("chain") && !this.effect.equals("spark") && !this.effect.equals("gun")) {
         return InteractionResult.PASS;
      } else {
         ItemStack stack = player.getItemInHand(hand);
         if (player.getCooldowns().isOnCooldown(stack)) {
            return InteractionResult.FAIL;
         } else if (!(level instanceof ServerLevel sl)) {
            return InteractionResult.SUCCESS;
         } else {
            Vec3 eye = player.getEyePosition();
            Vec3 look = player.getLookAngle();
            double range = this.effect.equals("chain") ? 18.0 : (this.effect.equals("slash") ? 14.0 : (this.effect.equals("spark") ? 20.0 : (this.effect.equals("gun") ? 48.0 : 32.0)));
            HitResult block = level.clip(new ClipContext(eye, eye.add(look.scale(range)), Block.COLLIDER, Fluid.NONE, player));
            Vec3 end = block.getLocation();
            LivingEntity hit = null;
            double best = Double.MAX_VALUE;

            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(eye, end).inflate(1.2), ex -> ex != player && ex.isAlive())) {
               Vec3 c = e.getBoundingBox().getCenter();
               Vec3 seg = end.subtract(eye);
               double t = Math.clamp(c.subtract(eye).dot(seg) / Math.max(seg.lengthSqr(), 1.0E-6), 0.0, 1.0);
               double d = c.distanceToSqr(eye.add(seg.scale(t)));
               if (d < 2.0 && t < best) {
                  best = t;
                  hit = e;
               }
            }

            String var23 = this.effect;
            switch (var23) {
               case "gun": {
                  Vec3 at = hit != null ? hit.position().add(0.0, hit.getBbHeight() * 0.6, 0.0) : end;
                  Vec3 muzzle = eye.add(look.scale(0.8)).add(0.0, -0.15, 0.0);

                  for (int i = 1; i < 24; i++) {
                     Vec3 p = muzzle.add(at.subtract(muzzle).scale(i / 24.0));
                     sl.sendParticles(ParticleTypes.CRIT, p.x, p.y, p.z, 1, 0.0, 0.0, 0.0, 0.0);
                  }

                  sl.sendParticles(ParticleTypes.SMOKE, muzzle.x, muzzle.y, muzzle.z, 4, 0.05, 0.05, 0.05, 0.01);
                  if (hit != null) {
                     hit.setInvulnerableTime(0);
                     hit.hurtServer(sl, sl.damageSources().playerAttack(player), 6.0F);
                  }

                  sl.playSound(null, player.blockPosition(), SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.PLAYERS, 0.9F, 1.6F);
                  player.getCooldowns().addCooldown(stack, 12);
                  break;
               }
               case "slash":
                  for (int i = 1; i <= 14; i++) {
                     Vec3 p = eye.add(look.scale(i));
                     sl.sendParticles(ParticleTypes.SWEEP_ATTACK, p.x, p.y, p.z, 1, 0.0, 0.0, 0.0, 0.0);
                  }

                  if (hit != null) {
                     hit.hurtServer(sl, sl.damageSources().playerAttack(player), 9.0F);
                  }

                  sl.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1.0F, 0.8F);
                  player.getCooldowns().addCooldown(stack, 30);
                  break;
               case "lightning": {
                  Vec3 at = hit != null ? hit.position() : end;
                  LightningBolt bolt = (LightningBolt)EntityTypes.LIGHTNING_BOLT.create(sl, EntitySpawnReason.TRIGGERED);
                  if (bolt != null) {
                     bolt.snapTo(at.x, at.y, at.z);
                     bolt.setCause(player instanceof ServerPlayer sp ? sp : null);
                     sl.addFreshEntity(bolt);
                  }

                  player.getCooldowns().addCooldown(stack, 80);
                  break;
               }
               case "chain":
                  if (hit != null) {
                     Vec3 to = player.position().subtract(hit.position());
                     hit.push(to.normalize().scale(Math.min(2.2, to.length() * 0.25)).add(0.0, 0.3, 0.0));
                     hit.needsSync = true;
                     hit.hurtServer(sl, sl.damageSources().playerAttack(player), 4.0F);
                  }

                  sl.playSound(null, player.blockPosition(), SoundEvents.FISHING_BOBBER_THROW, SoundSource.PLAYERS, 1.0F, 0.7F);
                  player.getCooldowns().addCooldown(stack, 40);
                  break;
               case "spark": {
                  Vec3 at = hit != null ? hit.position().add(0.0, hit.getBbHeight() * 0.5, 0.0) : end;

                  for (int i = 1; i < 12; i++) {
                     Vec3 p = eye.add(at.subtract(eye).scale(i / 12.0));
                     sl.sendParticles(ParticleTypes.SMALL_FLAME, p.x, p.y, p.z, 1, 0.0, 0.0, 0.0, 0.0);
                  }

                  sl.sendParticles(ParticleTypes.FLAME, at.x, at.y, at.z, 60, 0.8, 0.8, 0.8, 0.08);
                  sl.playSound(null, player.blockPosition(), SoundEvents.FIRECHARGE_USE, SoundSource.PLAYERS, 1.0F, 1.2F);

                  for (LivingEntity ex : level.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(2.2), exx -> exx != player && exx.isAlive())) {
                     ex.hurtServer(sl, sl.damageSources().indirectMagic(player, player), 7.0F);
                     ex.igniteForSeconds(5.0F);
                  }

                  player.getCooldowns().addCooldown(stack, 40);
               }
            }

            return InteractionResult.SUCCESS_SERVER;
         }
      }
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
      out.accept(Component.translatable(this.ns + ".tool.effect." + this.effect).withStyle(ChatFormatting.DARK_PURPLE));
      out.accept(Component.translatable(this.label).withStyle(new ChatFormatting[]{ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC}));
   }
}
