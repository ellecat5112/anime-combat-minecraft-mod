package dev.animecombat.server;

import dev.animecombat.AnimeCombat;
import dev.animecombat.core.content.Reward.Custom;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.quest.RewardSink;
import dev.animecombat.item.ModItems;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Prediction;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

public final class ServerRewardSink implements RewardSink {
   public static final ContentId GIVE_ITEM = ContentId.of("animecombat", "give_item");
   private final ServerPlayer player;

   public ServerRewardSink(ServerPlayer player) {
      this.player = player;
   }

   @Override
   public boolean giveCatalyst(ContentId catalyst, int count) {
      this.give(ModItems.catalystStack(catalyst, count));
      return true;
   }

   @Override
   public void custom(Custom reward) {
      if (reward.type().equals(GIVE_ITEM)) {
         Identifier id = Identifier.tryParse(reward.params().getOrDefault("item", ""));
         Item item = id == null ? null : (Item)BuiltInRegistries.ITEM.getOptional(id).orElse(null);
         if (item == null) {
            AnimeCombat.LOGGER.warn("give_item reward names unknown item '{}'", reward.params().get("item"));
            return;
         }

         int count = Integer.parseInt(reward.params().getOrDefault("count", "1"));
         this.give(new ItemStack(item, Math.max(1, count)));
      } else {
         AnimeCombat.LOGGER.warn("No handler for custom reward type {}", reward.type());
      }
   }

   private void give(ItemStack stack) {
      if (!this.player.getInventory().add(stack) && !stack.isEmpty()) {
         this.player.drop(stack, false, Prediction.SERVER_ONLY);
      }
   }
}
