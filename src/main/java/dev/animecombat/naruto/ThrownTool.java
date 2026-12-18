package dev.animecombat.naruto;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.Level.ExplosionInteraction;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

public class ThrownTool extends ThrowableItemProjectile {
   public ThrownTool(EntityType<? extends ThrownTool> type, Level level) {
      super(type, level);
   }

   public ThrownTool(Level level, LivingEntity owner, ItemStack stack) {
      super(NinjaTools.THROWN_TOOL, owner, level, stack);
   }

   protected Item getDefaultItem() {
      return NinjaTools.fallbackItem();
   }

   private ToolSpec spec() {
      return this.getItem().getItem() instanceof NinjaToolItem t ? t.spec() : null;
   }

   protected double getDefaultGravity() {
      ToolSpec s = this.spec();
      if (s == null) {
         return 0.03;
      } else {
         return switch (s.archetype()) {
            case SENBON -> 0.008;
            case SHURIKEN -> 0.015;
            case FUMA -> 0.02;
            default -> 0.03;
         };
      }
   }

   protected void onHitEntity(EntityHitResult hit) {
      super.onHitEntity(hit);
      ToolSpec s = this.spec();
      if (s != null && this.level() instanceof ServerLevel level) {
         Entity var9 = hit.getEntity();
         float damage = (float)(s.archetype().thrown * s.tierMultiplier());
         if (s.archetype() != ToolSpec.Archetype.EXPLOSIVE) {
            var9.hurtServer(level, this.damageSources().thrown(this, this.getOwner()), damage);
            if (var9 instanceof LivingEntity le && this.getOwner() instanceof LivingEntity owner) {
               ElementEffects.onHit(owner, le, s.element(), s.tier());
               if (s.archetype() == ToolSpec.Archetype.SENBON) {
                  le.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1), owner);
               }
            }
         }
      }
   }

   protected void onHit(HitResult result) {
      super.onHit(result);
      if (this.level() instanceof ServerLevel level) {
         ToolSpec s = this.spec();
         if (s != null && s.archetype() == ToolSpec.Archetype.EXPLOSIVE) {
            if (s.id().contains("smoke")) {
               level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, this.getX(), this.getY() + 0.5, this.getZ(), 60, 1.6, 0.8, 1.6, 0.01);

               for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, this.getBoundingBox().inflate(4.0))) {
                  if (e != this.getOwner()) {
                     e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 80, 0));
                  }
               }
            } else {
               level.explode(
                  this,
                  this.getX(),
                  this.getY(),
                  this.getZ(),
                  (float)(s.archetype().thrown * s.tierMultiplier()),
                  "fire".equals(s.element()),
                  ExplosionInteraction.NONE
               );
            }
         } else if (s != null && !(this.getOwner() instanceof Player p && p.hasInfiniteMaterials())) {
            ItemEntity drop = new ItemEntity(level, this.getX(), this.getY(), this.getZ(), this.getItem().copy());
            drop.setDefaultPickUpDelay();
            level.addFreshEntity(drop);
         }

         this.discard();
      }
   }
}
