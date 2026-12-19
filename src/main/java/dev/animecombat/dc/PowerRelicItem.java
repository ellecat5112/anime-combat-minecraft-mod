package dev.animecombat.dc;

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
 * A relic that chooses its bearer: a Lantern power ring, a Mother Box. Right-click grants its power with every
 * ability. The relic is not used up, so it can be handed on.
 */
public class PowerRelicItem extends Item {
   private final String power;

   public PowerRelicItem(Properties props, String power) {
      super(props);
      this.power = power;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      if (!(level instanceof ServerLevel sl) || !(player instanceof ServerPlayer sp)) {
         return InteractionResult.SUCCESS;
      }
      if (!JjkContent.grantPower(sp, this.power)) {
         sp.sendOverlayMessage(Component.translatable("dc.relic.already", stack.getHoverName()).withStyle(ChatFormatting.YELLOW));
         return InteractionResult.FAIL;
      }
      sl.sendParticles(ParticleTypes.END_ROD, sp.getX(), sp.getY() + 1.0, sp.getZ(), 40, 0.5, 0.8, 0.5, 0.08);
      sl.playSound(null, sp.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 1.0F, 1.3F);
      sp.sendSystemMessage(Component.translatable(this.getDescriptionId() + ".chosen").withStyle(ChatFormatting.GOLD));
      return InteractionResult.CONSUME;
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
      out.accept(Component.translatable("dc.relic.hint").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
   }
}
