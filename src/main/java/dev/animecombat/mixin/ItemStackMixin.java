package dev.animecombat.mixin;

import dev.animecombat.server.ProgressionHooks;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin({ItemStack.class})
abstract class ItemStackMixin {
   @Inject(
      method = {"onCraftedBy"},
      at = {@At("HEAD")}
   )
   private void animecombat$onCrafted(Player player, int amount, CallbackInfo ci) {
      if (player instanceof ServerPlayer sp) {
         ProgressionHooks.onCrafted(sp, (ItemStack)(Object)this);
      }
   }
}
