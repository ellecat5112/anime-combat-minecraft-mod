package dev.animecombat.jjk;

import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public class ShikigamiContractItem extends Item {
   private final String ns;
   private final String shikigami;

   public ShikigamiContractItem(Properties properties, String ns, String shikigami) {
      super(properties);
      this.ns = ns;
      this.shikigami = shikigami;
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      if (!(level instanceof ServerLevel sl && player instanceof ServerPlayer sp)) {
         return InteractionResult.SUCCESS;
      } else if (JjkContent.contractBound(sp, this.shikigami)) {
         sp.sendSystemMessage(
            Component.translatable(this.ns + ".contract.bound_already", new Object[]{Component.translatable("entity." + this.ns + "." + this.shikigami)})
               .withStyle(ChatFormatting.GRAY)
         );
         return InteractionResult.FAIL;
      } else {
         EntityType<? extends Mob> type = JjkContent.type(this.shikigami);
         if (type != null && type.create(sl, EntitySpawnReason.MOB_SUMMONED) instanceof ShikigamiEntity s) {
            Vec3 var10 = player.getLookAngle();
            Vec3 at = player.position().add(var10.x * 4.0, 0.0, var10.z * 4.0);
            s.snapTo(at.x, at.y + 0.2, at.z, player.getYRot() + 180.0F, 0.0F);
            s.setTrialFor(player);
            s.setTarget(player);
            sl.addFreshEntity(s);
            sl.playSound(null, player.blockPosition(), SoundEvents.EVOKER_PREPARE_SUMMON, SoundSource.PLAYERS, 1.0F, 0.7F);
            sp.sendSystemMessage(
               Component.translatable(this.ns + ".contract.ritual", new Object[]{Component.translatable("entity." + this.ns + "." + this.shikigami)})
                  .withStyle(ChatFormatting.DARK_AQUA)
            );
            if (!player.getAbilities().instabuild) {
               player.getItemInHand(hand).shrink(1);
            }

            return InteractionResult.SUCCESS_SERVER;
         } else {
            return InteractionResult.FAIL;
         }
      }
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(
         Component.translatable(this.ns + ".contract.tooltip", new Object[]{Component.translatable("entity." + this.ns + "." + this.shikigami)})
            .withStyle(ChatFormatting.DARK_AQUA)
      );
   }
}
