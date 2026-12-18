package dev.animecombat.naruto;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.server.CombatServer;
import java.util.Map;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

public class NinjaPillItem extends NinjaToolItem {
   private final Map<String, Double> restores;
   private final float heal;

   public NinjaPillItem(Properties properties, ToolSpec spec, Map<String, Double> restores, float heal) {
      super(properties, spec);
      this.restores = restores;
      this.heal = heal;
   }

   public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
      if (entity instanceof ServerPlayer sp) {
         if (CombatServer.running()) {
            this.restores.forEach((res, amount) -> CombatServer.get().players().restoreResource(sp, ContentId.of("animecombat", res), amount));
         }

         if (this.heal > 0.0F) {
            sp.heal(this.heal);
            sp.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 0));
         }
      }

      return super.finishUsingItem(stack, level, entity);
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      this.restores
         .forEach(
            (res, amount) -> out.accept(
               Component.translatable(
                     "naruto.tool.restores", new Object[]{Math.round(amount), Component.translatable("animecombat.resource.animecombat." + res)}
                  )
                  .withStyle(ChatFormatting.AQUA)
            )
         );
      if (this.heal > 0.0F) {
         out.accept(Component.translatable("naruto.tool.heals", new Object[]{Math.round(this.heal)}).withStyle(ChatFormatting.RED));
      }
   }
}
