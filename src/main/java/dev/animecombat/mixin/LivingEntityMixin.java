package dev.animecombat.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import dev.animecombat.server.MeleeHooks;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

@Mixin({LivingEntity.class})
abstract class LivingEntityMixin {
   @ModifyVariable(
      method = {"hurtServer"},
      at = {@At("HEAD")},
      argsOnly = true
   )
   private float animecombat$modifyDamage(float amount, @Local(argsOnly = true) DamageSource source) {
      return MeleeHooks.modifyDamage((LivingEntity)(Object)this, source, amount);
   }
}
