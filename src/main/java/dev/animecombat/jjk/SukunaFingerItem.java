package dev.animecombat.jjk;

import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

public class SukunaFingerItem extends Item {
   private final int index;

   public SukunaFingerItem(Properties properties, int index) {
      super(properties);
      this.index = index;
   }

   public int index() {
      return this.index;
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      if (level.isClientSide()) {
         return InteractionResult.SUCCESS;
      } else if (player instanceof ServerPlayer sp) {
         boolean eaten = SukunaFingers.consume(sp, this.index);
         if (eaten && !player.getAbilities().instabuild) {
            player.getItemInHand(hand).shrink(1);
         }

         return (InteractionResult)(eaten ? InteractionResult.SUCCESS_SERVER : InteractionResult.FAIL);
      } else {
         return InteractionResult.PASS;
      }
   }

   public boolean isFoil(ItemStack stack) {
      return true;
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      int arm = (this.index - 1) / 5 + 1;
      int finger = (this.index - 1) % 5 + 1;
      out.accept(
         Component.translatable(
               "jjk.finger.position", new Object[]{Component.translatable("jjk.finger.arm." + arm), Component.translatable("jjk.finger.digit." + finger)}
            )
            .withStyle(ChatFormatting.DARK_RED)
      );
      out.accept(Component.translatable("jjk.finger.use").withStyle(ChatFormatting.GRAY));
   }
}
