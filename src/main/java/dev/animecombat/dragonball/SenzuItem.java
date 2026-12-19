package dev.animecombat.dragonball;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.server.CombatServer;
import java.util.List;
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
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * Healing food of the Dragon Ball world (Senzu Bean, Sacred Water, Ultra Divine Water...). Eating one heals a share
 * of health, refills hunger, restores the combat resources and may grant potion effects.
 */
public class SenzuItem extends Item {
   private final float heal;
   private final double restore;
   private final List<String> effects;

   public SenzuItem(Properties props, float heal, double restore, List<String> effects) {
      super(props);
      this.heal = heal;
      this.restore = restore;
      this.effects = effects;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      if (!(level instanceof ServerLevel sl) || !(player instanceof ServerPlayer sp)) {
         return InteractionResult.SUCCESS;
      }
      sp.heal(sp.getMaxHealth() * this.heal);
      sp.getFoodData().eat(20, 1.0F);
      if (this.restore > 0.0) {
         for (String r : List.of("stamina", "spirit", "hp")) {
            CombatServer.get().players().restoreResource(sp, ContentId.of("animecombat", r), this.restore);
         }
      }
      for (MobEffectInstance e : DragonBall.effects(this.effects, 600)) {
         sp.addEffect(e);
      }
      stack.consume(1, sp);
      sl.playSound(null, sp.blockPosition(), SoundEvents.GENERIC_EAT.value(), SoundSource.PLAYERS, 1.0F, 1.1F);
      sl.sendParticles(ParticleTypes.HAPPY_VILLAGER, sp.getX(), sp.getY() + 1.0, sp.getZ(), 20, 0.4, 0.6, 0.4, 0.05);
      sp.sendOverlayMessage(Component.translatable("dragonball.senzu.eaten", stack.getHoverName()).withStyle(ChatFormatting.GREEN));
      return InteractionResult.CONSUME;
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
   }
}
