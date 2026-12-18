package dev.animecombat.item;

import dev.animecombat.bridge.ContentAccess;
import dev.animecombat.bridge.Ids;
import dev.animecombat.bridge.Texts;
import dev.animecombat.core.content.CatalystDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.server.CombatServer;
import java.util.Optional;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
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

public final class UnlockCatalystItem extends Item {
   public UnlockCatalystItem(Properties properties) {
      super(properties);
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      Identifier id = (Identifier)stack.get(ModItems.CATALYST);
      if (id == null) {
         return InteractionResult.FAIL;
      } else if (level.isClientSide()) {
         return InteractionResult.SUCCESS;
      } else if (player instanceof ServerPlayer sp) {
         boolean consumed = CombatServer.get().actions().useCatalystItem(sp, Ids.toCore(id));
         if (consumed && !player.getAbilities().instabuild) {
            stack.shrink(1);
         }

         return (InteractionResult)(consumed ? InteractionResult.SUCCESS_SERVER : InteractionResult.FAIL);
      } else {
         return InteractionResult.PASS;
      }
   }

   public Component getName(ItemStack stack) {
      return catalyst(stack).map(c -> (Component)Texts.text(c.display().name()).withStyle(ChatFormatting.LIGHT_PURPLE)).orElseGet(() -> super.getName(stack));
   }

   public boolean isFoil(ItemStack stack) {
      return true;
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      ContentRegistry reg = ContentAccess.get();
      Optional<CatalystDef> c = catalyst(stack);
      if (c.isEmpty()) {
         Identifier id = (Identifier)stack.get(ModItems.CATALYST);
         out.accept(
            Component.translatable("animecombat.tooltip.catalyst.unknown", new Object[]{id == null ? "?" : id.toString()}).withStyle(ChatFormatting.RED)
         );
      } else {
         out.accept(Component.translatable("animecombat.tooltip.catalyst.unlocks").withStyle(ChatFormatting.GRAY));

         for (UnlockTarget t : c.get().unlocks()) {
            out.accept(
               Component.literal(" • ")
                  .append(Component.translatable(t.type().typeKey()))
                  .append(": ")
                  .append(Texts.name(reg, t.type(), t.id()))
                  .withStyle(ChatFormatting.AQUA)
            );
         }

         c.get()
            .requirements()
            .minimums()
            .forEach(
               (stat, min) -> out.accept(
                  Component.translatable("animecombat.tooltip.requires", new Object[]{Texts.name(reg, null, stat), min}).withStyle(ChatFormatting.DARK_AQUA)
               )
            );
         if (c.get().hint() != null) {
            out.accept(Texts.text(c.get().hint()).withStyle(new ChatFormatting[]{ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC}));
         }
      }
   }

   private static Optional<CatalystDef> catalyst(ItemStack stack) {
      Identifier id = (Identifier)stack.get(ModItems.CATALYST);
      return id == null ? Optional.empty() : ContentAccess.get().catalyst(Ids.toCore(id));
   }
}
