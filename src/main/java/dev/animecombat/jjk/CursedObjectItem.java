package dev.animecombat.jjk;

import java.util.List;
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

public class CursedObjectItem extends Item {
   private final List<String> release;
   private final String grantPower;
   private final double releaseChance;

   public CursedObjectItem(Properties properties, List<String> release, String grantPower, double releaseChance) {
      super(properties);
      this.release = List.copyOf(release);
      this.grantPower = grantPower;
      this.releaseChance = releaseChance;
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      if (level instanceof ServerLevel sl && player instanceof ServerPlayer sp) {
         boolean used = false;
         if (this.grantPower != null) {
            used = JjkContent.grantPower(sp, this.grantPower);
         }

         if (!this.release.isEmpty() && (!used || sl.getRandom().nextDouble() < this.releaseChance)) {
            EntityType<? extends Mob> type = JjkContent.type(this.release.get(sl.getRandom().nextInt(this.release.size())));
            if (type != null && type.create(sl, EntitySpawnReason.TRIGGERED) instanceof Mob m) {
               Vec3 look = player.getLookAngle();
               m.snapTo(player.getX() + look.x * 4.0, player.getY() + 0.2, player.getZ() + look.z * 4.0, player.getYRot() + 180.0F, 0.0F);
               m.finalizeSpawn(sl, sl.getCurrentDifficultyAt(m.blockPosition()), EntitySpawnReason.TRIGGERED, null);
               m.setTarget(player);
               sl.addFreshEntity(m);
               sp.sendSystemMessage(Component.translatable("jjk.object.released", new Object[]{m.getDisplayName()}).withStyle(ChatFormatting.DARK_RED));
               used = true;
            }
         }

         if (!used) {
            return InteractionResult.FAIL;
         } else {
            sl.playSound(null, player.blockPosition(), SoundEvents.SCULK_SHRIEKER_SHRIEK, SoundSource.PLAYERS, 1.0F, 0.6F);
            if (!player.getAbilities().instabuild) {
               player.getItemInHand(hand).shrink(1);
            }

            return InteractionResult.SUCCESS_SERVER;
         }
      } else {
         return InteractionResult.SUCCESS;
      }
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(stack.getItem().getDescriptionId() + ".desc").withStyle(ChatFormatting.DARK_PURPLE));
   }
}
