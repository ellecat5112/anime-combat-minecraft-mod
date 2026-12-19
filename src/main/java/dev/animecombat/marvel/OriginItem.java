package dev.animecombat.marvel;

import dev.animecombat.jjk.JjkContent;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * A Marvel origin or Infinity Stone. Using it grants its power. `group`: "origin" (stack as many as you like:
 * Super-Soldier Serum, gamma, a radioactive spider, cosmic rays...) or "stone" (the six Infinity Stones; all six
 * grant the Infinity Gauntlet). Races (mutant, Inhuman, Asgardian...) use the framework's Races tab instead.
 */
public class OriginItem extends Item {
   private final String power;
   private final String group;

   public OriginItem(Properties props, String power, String group) {
      super(props);
      this.power = power;
      this.group = group;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      if (!(level instanceof ServerLevel sl) || !(player instanceof ServerPlayer sp)) {
         return InteractionResult.SUCCESS;
      }
      String key = this.power.substring(this.power.indexOf(':') + 1);
      if (!JjkContent.grantPower(sp, this.power)) {
         return InteractionResult.FAIL;
      }
      sp.addTag((this.group.equals("stone") ? Marvel.STONE : Marvel.ORIGIN) + key);
      if (!sp.isCreative()) {
         stack.consume(1, sp);
      }
      sl.sendParticles(ParticleTypes.END_ROD, sp.getX(), sp.getY() + 1.0, sp.getZ(), 40, 0.5, 0.8, 0.5, 0.06);
      sl.playSound(null, sp.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 0.8F, 1.3F);
      sp.sendSystemMessage(Component.translatable("marvel." + this.group + ".gained", stack.getHoverName()).withStyle(ChatFormatting.AQUA));
      if (this.group.equals("stone")) {
         Marvel.checkGauntlet(sp);
      }
      return InteractionResult.CONSUME;
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable("marvel." + this.group + ".label").withStyle(ChatFormatting.AQUA));
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
      out.accept(Component.translatable("marvel." + this.group + ".hint").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
   }
}
