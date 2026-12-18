package dev.animecombat.jjk;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.server.CombatServer;
import dev.animecombat.server.ServerActions;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

public class PhilosopherStoneItem extends Item {
   public static final String ALCHEMY_TAG = "fma:alchemy";
   private static final int HEAL_COST = 20;
   private static boolean installed;

   public PhilosopherStoneItem(Properties properties) {
      super(properties);
   }

   static void install() {
      if (!installed) {
         installed = true;
         ServerActions.COST_WAIVER = ServerActions.COST_WAIVER.or((p, a) -> isAlchemy(a) && find(p) != null);
         ServerActions.COST_WAIVED = ServerActions.COST_WAIVED.andThen((p, a) -> {
            if (isAlchemy(a)) {
               ItemStack stone = find(p);
               if (stone != null) {
                  burn(p, stone, 1);
               }
            }
         });
      }
   }

   static boolean isAlchemy(AbilityDef a) {
      return !CombatServer.running() ? false : CombatServer.engine().registry().power(a.powerId()).map(pw -> pw.tags().contains("fma:alchemy")).orElse(false);
   }

   static ItemStack find(Player p) {
      ItemStack off = p.getOffhandItem();
      if (off.getItem() instanceof PhilosopherStoneItem && souls(off) > 0) {
         return off;
      } else {
         Inventory inv = p.getInventory();

         for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.getItem() instanceof PhilosopherStoneItem && souls(s) > 0) {
               return s;
            }
         }

         return null;
      }
   }

   static int souls(ItemStack s) {
      return s.getMaxDamage() - s.getDamageValue();
   }

   private static void burn(ServerPlayer p, ItemStack stone, int n) {
      int left = souls(stone) - n;
      if (left <= 0) {
         stone.shrink(1);
         p.sendSystemMessage(Component.translatable("fma.stone.spent").withStyle(ChatFormatting.DARK_RED));
         p.level().playSound(null, p.blockPosition(), (SoundEvent)SoundEvents.ITEM_BREAK.value(), SoundSource.PLAYERS, 1.0F, 0.6F);
      } else {
         stone.setDamageValue(stone.getDamageValue() + n);
      }

      ServerLevel var5 = p.level();
      if (var5 instanceof ServerLevel) {
         var5.sendParticles(new DustParticleOptions(12587034, 1.2F), p.getX(), p.getY(1.0), p.getZ(), 10, 0.3, 0.4, 0.3, 0.0);
      }
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      if (player.getCooldowns().isOnCooldown(stack)) {
         return InteractionResult.FAIL;
      } else if (souls(stack) < 20) {
         if (player instanceof ServerPlayer sp) {
            sp.sendOverlayMessage(Component.translatable("fma.stone.too_few").withStyle(ChatFormatting.GRAY));
         }

         return InteractionResult.FAIL;
      } else if (player instanceof ServerPlayer sp) {
         sp.heal(sp.getMaxHealth());

         for (MobEffectInstance fx : List.copyOf(sp.getActiveEffects())) {
            if (!((MobEffect)fx.getEffect().value()).isBeneficial()) {
               sp.removeEffect(fx.getEffect());
            }
         }

         sp.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 2));
         sp.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 600, 2));
         level.playSound(null, sp.blockPosition(), SoundEvents.BEACON_POWER_SELECT, SoundSource.PLAYERS, 1.0F, 0.6F);
         sp.sendOverlayMessage(Component.translatable("fma.stone.restore").withStyle(ChatFormatting.RED));
         player.getCooldowns().addCooldown(stack, 600);
         burn(sp, stack, 20);
         return InteractionResult.SUCCESS_SERVER;
      } else {
         return InteractionResult.SUCCESS;
      }
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
      out.accept(Component.translatable("fma.stone.souls", new Object[]{souls(stack)}).withStyle(ChatFormatting.DARK_RED));
      out.accept(Component.translatable("fma.stone.exchange").withStyle(ChatFormatting.RED));
      out.accept(Component.translatable("fma.stone.use", new Object[]{20}).withStyle(new ChatFormatting[]{ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC}));
   }

   public boolean isBarVisible(ItemStack stack) {
      return true;
   }
}
