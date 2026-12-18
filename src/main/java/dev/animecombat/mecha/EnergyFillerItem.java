package dev.animecombat.mecha;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** A Sakuradite Energy Filler: refills a frame. Use it on the frame, or while piloting it. */
public class EnergyFillerItem extends Item {
   public EnergyFillerItem(Properties props) {
      super(props);
   }

   private static InteractionResult refill(Player player, MechEntity mech, ItemStack stack) {
      if (mech.energyFraction() >= 0.999F) {
         return InteractionResult.PASS;
      }
      if (!player.level().isClientSide()) {
         mech.setEnergy((float)mech.def().energy());
         mech.heal(mech.getMaxHealth() * 0.1F);
         stack.consume(1, player);
         mech.playSound(SoundEvents.BEACON_POWER_SELECT, 1.0F, 1.5F);
         player.sendOverlayMessage(Component.translatable("animecombat.mech.refilled", mech.getDisplayName()).withStyle(ChatFormatting.GREEN));
      }
      return InteractionResult.SUCCESS;
   }

   @Override
   public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
      return target instanceof MechEntity m ? refill(player, m, stack) : InteractionResult.PASS;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      return player.getVehicle() instanceof MechEntity m ? refill(player, m, player.getItemInHand(hand)) : InteractionResult.PASS;
   }
}
