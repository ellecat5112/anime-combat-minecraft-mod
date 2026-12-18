package dev.animecombat.jjk;

import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public class PrisonRealmItem extends Item {
   public PrisonRealmItem(Properties properties) {
      super(properties);
   }

   public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
      if (player.level() instanceof ServerLevel sl) {
         ItemStack held = player.getItemInHand(hand);
         if (sealed(held) != null) {
            return InteractionResult.PASS;
         } else {
            boolean boss = target instanceof JjkMob m && m.def().boss();
            if (!(target instanceof Player) && (!boss || !(target.getHealth() > target.getMaxHealth() * 0.35F))) {
               CompoundTag tag = new CompoundTag();
               tag.putString("type", BuiltInRegistries.ENTITY_TYPE.getKey(target.getType()).toString());
               tag.putFloat("health", target.getHealth());
               if (target.hasCustomName()) {
                  tag.putString("name", target.getCustomName().getString());
               }

               held.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
               sl.playSound(null, target.blockPosition(), SoundEvents.END_PORTAL_FRAME_FILL, SoundSource.PLAYERS, 1.2F, 0.5F);
               player.sendSystemMessage(
                  Component.translatable("jjk.prison.sealed", new Object[]{target.getDisplayName()}).withStyle(ChatFormatting.DARK_PURPLE)
               );
               target.discard();
               return InteractionResult.SUCCESS_SERVER;
            } else {
               player.sendSystemMessage(Component.translatable("jjk.prison.resists", new Object[]{target.getDisplayName()}).withStyle(ChatFormatting.RED));
               return InteractionResult.FAIL;
            }
         }
      } else {
         return InteractionResult.SUCCESS;
      }
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack held = player.getItemInHand(hand);
      CompoundTag tag = sealed(held);
      if (tag == null) {
         return InteractionResult.PASS;
      } else if (level instanceof ServerLevel sl) {
         Identifier id = Identifier.tryParse(tag.getStringOr("type", ""));
         EntityType<?> type = id == null ? null : (EntityType)BuiltInRegistries.ENTITY_TYPE.getOptional(id).orElse(null);
         Entity e = type == null ? null : type.create(sl, EntitySpawnReason.TRIGGERED);
         held.remove(DataComponents.CUSTOM_DATA);
         if (e == null) {
            return InteractionResult.FAIL;
         } else {
            Vec3 look = player.getLookAngle();
            e.snapTo(player.getX() + look.x * 2.0, player.getY(), player.getZ() + look.z * 2.0, player.getYRot(), 0.0F);
            if (e instanceof LivingEntity le) {
               le.setHealth(Math.max(1.0F, tag.getFloatOr("health", le.getMaxHealth())));
            }

            if (tag.contains("name")) {
               e.setCustomName(Component.literal(tag.getStringOr("name", "")));
            }

            if (e instanceof Mob mob) {
               mob.setPersistenceRequired();
            }

            sl.addFreshEntity(e);
            sl.playSound(null, player.blockPosition(), SoundEvents.END_PORTAL_SPAWN, SoundSource.PLAYERS, 0.6F, 1.4F);
            return InteractionResult.SUCCESS_SERVER;
         }
      } else {
         return InteractionResult.SUCCESS;
      }
   }

   public boolean isFoil(ItemStack stack) {
      return sealed(stack) != null;
   }

   private static CompoundTag sealed(ItemStack stack) {
      CustomData data = (CustomData)stack.get(DataComponents.CUSTOM_DATA);
      if (data == null) {
         return null;
      } else {
         CompoundTag tag = data.copyTag();
         return tag.contains("type") ? tag : null;
      }
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      CompoundTag tag = sealed(stack);
      if (tag == null) {
         out.accept(Component.translatable("jjk.prison.empty").withStyle(ChatFormatting.GRAY));
      } else {
         Identifier id = Identifier.tryParse(tag.getStringOr("type", ""));
         Component who = tag.contains("name")
            ? Component.literal(tag.getStringOr("name", ""))
            : (id == null ? Component.literal("?") : Component.translatable("entity." + id.getNamespace() + "." + id.getPath()));
         out.accept(Component.translatable("jjk.prison.holds", new Object[]{who}).withStyle(ChatFormatting.DARK_PURPLE));
      }
   }
}
