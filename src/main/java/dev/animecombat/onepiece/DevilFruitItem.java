package dev.animecombat.onepiece;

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
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * A Devil Fruit. Eating it grants the fruit's power (every ability at once) and marks the eater as a
 * fruit user: the sea rejects them (see OnePiece#tick). One fruit per body: a second fruit tears the
 * eater apart.
 */
public class DevilFruitItem extends Item {
   private final String power;

   public DevilFruitItem(Properties props, String power) {
      super(props);
      this.power = power;
   }

   public String power() {
      return this.power;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      if (!(level instanceof ServerLevel sl) || !(player instanceof ServerPlayer sp)) {
         return InteractionResult.SUCCESS;
      }
      String eaten = OnePiece.fruitOf(sp);
      if (eaten != null && eaten.equals(this.power)) {
         sp.sendOverlayMessage(Component.translatable("onepiece.fruit.already", stack.getHoverName()).withStyle(ChatFormatting.YELLOW));
         return InteractionResult.FAIL;
      }
      sl.playSound(null, sp.blockPosition(), SoundEvents.PLAYER_BURP, SoundSource.PLAYERS, 1.0F, 0.8F);
      if (eaten != null) {
         // no body can hold two Devil Fruits
         stack.consume(1, sp);
         sp.sendSystemMessage(Component.translatable("onepiece.fruit.second").withStyle(ChatFormatting.DARK_RED, ChatFormatting.BOLD));
         sl.sendParticles(ParticleTypes.SQUID_INK, sp.getX(), sp.getY() + 1.0, sp.getZ(), 40, 0.4, 0.6, 0.4, 0.05);
         sp.addEffect(new MobEffectInstance(MobEffects.WITHER, 200, 2));
         sp.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 200, 0));
         sp.hurtServer(sl, sp.damageSources().magic(), sp.getMaxHealth() * 0.9F);
         return InteractionResult.CONSUME;
      }
      if (!JjkContent.grantPower(sp, this.power)) {
         return InteractionResult.FAIL;
      }
      OnePiece.setFruit(sp, this.power);
      stack.consume(1, sp);
      sl.sendParticles(ParticleTypes.WITCH, sp.getX(), sp.getY() + 1.0, sp.getZ(), 30, 0.4, 0.6, 0.4, 0.05);
      sl.playSound(null, sp.blockPosition(), SoundEvents.ELDER_GUARDIAN_CURSE, SoundSource.PLAYERS, 0.6F, 1.2F);
      sp.sendSystemMessage(Component.translatable("onepiece.fruit.eaten", stack.getHoverName()).withStyle(ChatFormatting.LIGHT_PURPLE));
      return InteractionResult.CONSUME;
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(this.getDescriptionId() + ".kind").withStyle(ChatFormatting.LIGHT_PURPLE));
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
      out.accept(Component.translatable("onepiece.fruit.hint").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
   }
}
