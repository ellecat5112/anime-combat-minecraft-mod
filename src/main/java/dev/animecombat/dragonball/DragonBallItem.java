package dev.animecombat.dragonball;

import dev.animecombat.server.CombatServer;
import dev.animecombat.server.PlayerDataManager;
import java.util.ArrayList;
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
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;

/**
 * One Dragon Ball of a set (Earth, Namekian, Black Star, Super, Demon Realm...). Use any ball of a set while carrying all
 * of it: the sky darkens, the set's dragon rises and grants a wish (stat points, full recovery and a blessing); the balls
 * are spent and scatter.
 */
public class DragonBallItem extends Item {
   private final String set;
   private final int star;
   private final int count;
   private final String dragon;
   private final int points;

   public DragonBallItem(Properties props, String set, int star, int count, String dragon, int points) {
      super(props);
      this.set = set;
      this.star = star;
      this.count = count;
      this.dragon = dragon;
      this.points = points;
   }

   private List<ItemStack> gather(Player player) {
      List<ItemStack> found = new ArrayList<>();
      boolean[] have = new boolean[this.count + 1];
      for (ItemStack s : player.getInventory().getNonEquipmentItems()) {
         if (s.getItem() instanceof DragonBallItem b && b.set.equals(this.set) && b.star <= this.count && !have[b.star]) {
            have[b.star] = true;
            found.add(s);
         }
      }
      return found;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      if (!(level instanceof ServerLevel sl) || !(player instanceof ServerPlayer sp)) {
         return InteractionResult.SUCCESS;
      }
      List<ItemStack> balls = this.gather(sp);
      if (balls.size() < this.count) {
         sp.sendOverlayMessage(Component.translatable("dragonball.wish.missing", balls.size(), this.count).withStyle(ChatFormatting.YELLOW));
         return InteractionResult.FAIL;
      }
      for (ItemStack s : balls) {
         s.shrink(1);
      }
      for (int i = 0; i < 3; i++) {
         LightningBolt bolt = (LightningBolt)EntityTypes.LIGHTNING_BOLT.create(sl, EntitySpawnReason.TRIGGERED);
         if (bolt != null) {
            bolt.setVisualOnly(true);
            bolt.setPos(sp.getX() + (i - 1) * 3, sp.getY(), sp.getZ() + 2);
            sl.addFreshEntity(bolt);
         }
      }
      sl.sendParticles(ParticleTypes.END_ROD, sp.getX(), sp.getY() + 3.0, sp.getZ(), 200, 1.5, 4.0, 1.5, 0.05);
      sl.playSound(null, sp.blockPosition(), SoundEvents.ENDER_DRAGON_GROWL, SoundSource.PLAYERS, 1.2F, 0.7F);
      PlayerDataManager.PlayerData d = CombatServer.get().players().get(sp);
      d.slot().setUnspentStatPoints(d.slot().unspentStatPoints() + this.points);
      CombatServer.get().players().markDirty(sp);
      CombatServer.get().players().sync(sp);
      sp.setHealth(sp.getMaxHealth());
      sp.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 1200, 1));
      sp.addEffect(new MobEffectInstance(MobEffects.LUCK, 24000, 0));
      sl.getServer().getPlayerList().broadcastSystemMessage(
         Component.translatable("dragonball.wish.granted", Component.translatable(this.dragon), sp.getDisplayName(), this.points)
            .withStyle(ChatFormatting.GOLD), false);
      return InteractionResult.CONSUME;
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(Component.translatable(this.getDescriptionId() + ".desc").withStyle(ChatFormatting.GRAY));
      out.accept(Component.translatable("dragonball.wish.hint", this.count, Component.translatable(this.dragon)).withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
   }
}
