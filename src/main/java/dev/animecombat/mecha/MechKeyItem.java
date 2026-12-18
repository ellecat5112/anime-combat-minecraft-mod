package dev.animecombat.mecha;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.server.CombatServer;
import java.util.List;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * A Knightmare activation key. Use it to deploy your frame in front of you, use it again to recall it.
 *
 * One key covers a whole line of frames (Lancelot, Lancelot Air Cavalry, Lancelot Conquista,
 * Lancelot Albion). Which one deploys follows the pilot's progress: a stage is reached once its
 * ability is unlocked on the active character slot, so a line upgrades through the same quests as
 * every other power. A destroyed frame goes in for repairs for a minute.
 */
public class MechKeyItem extends Item {
   private static final int REPAIR_TICKS = 1200;
   private final MechDef.Line line;

   public MechKeyItem(Properties props, MechDef.Line line) {
      super(props);
      this.line = line;
   }

   public MechDef.Line line() {
      return this.line;
   }

   private static CompoundTag tag(ItemStack stack) {
      CustomData d = stack.get(DataComponents.CUSTOM_DATA);
      return d == null ? new CompoundTag() : d.copyTag();
   }

   private static void save(ItemStack stack, CompoundTag t) {
      stack.set(DataComponents.CUSTOM_DATA, CustomData.of(t));
   }

   /** Highest stage of the line this player has unlocked (0 when not on a server with the combat engine). */
   public int stageFor(Player player) {
      if (!(player instanceof ServerPlayer sp) || !CombatServer.running()) {
         return 0;
      }
      CharacterSlot slot = CombatServer.get().actions().activeSlot(sp);
      int best = 0;
      for (int i = 1; i < this.line.stages().size(); i++) {
         MechDef.Stage s = this.line.stages().get(i);
         if (s.ability() == null || slot.isUnlocked(ContentType.ABILITY, ContentId.parse(s.ability().toString())) || sp.isCreative() && sp.isShiftKeyDown()) {
            best = i;
         }
      }
      return best;
   }

   @Override
   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      if (player.isPassenger()) {
         return InteractionResult.PASS;
      }
      if (!(level instanceof ServerLevel sl)) {
         return InteractionResult.SUCCESS;
      }
      CompoundTag t = tag(stack);
      long now = sl.getGameTime();
      long repair = t.getLongOr("repair_until", 0L);
      if (repair > now) {
         player.sendOverlayMessage(Component.translatable("animecombat.mech.repairing", String.format("%.0f", (repair - now) / 20.0))
            .withStyle(ChatFormatting.GOLD));
         return InteractionResult.FAIL;
      }
      UUID id = t.getIntArray("mech").map(UUIDUtil::uuidFromIntArray).orElse(null);
      if (id != null && sl.getEntity(id) instanceof MechEntity m && m.isAlive()) {
         // recall
         if (!m.getPassengers().isEmpty()) {
            player.sendOverlayMessage(Component.translatable("animecombat.mech.occupied").withStyle(ChatFormatting.RED));
            return InteractionResult.FAIL;
         }
         t.putFloat("health", m.getHealth() / m.getMaxHealth());
         t.putFloat("energy", m.energyFraction());
         t.remove("mech");
         save(stack, t);
         sl.sendParticles(net.minecraft.core.particles.ParticleTypes.POOF, m.getX(), m.getY() + 1, m.getZ(), 30, 1, 1.5, 1, 0.05);
         m.discard();
         player.playSound(SoundEvents.BEACON_DEACTIVATE, 1.0F, 1.2F);
         player.sendOverlayMessage(Component.translatable("animecombat.mech.recalled", m.getDisplayName()).withStyle(ChatFormatting.GRAY));
         return InteractionResult.SUCCESS;
      }
      int stage = this.stageFor(player);
      MechDef.Stage st = this.line.stages().get(stage);
      EntityType<MechEntity> type = MechContent.type(st.mech());
      if (type == null) {
         return InteractionResult.FAIL;
      }
      MechEntity mech = type.create(sl, EntitySpawnReason.MOB_SUMMONED);
      if (mech == null) {
         return InteractionResult.FAIL;
      }
      Vec3 look = Vec3.directionFromRotation(0.0F, player.getYRot());
      Vec3 at = player.position().add(look.scale(1.5 + mech.def().width()));
      mech.snapTo(at.x, player.getY(), at.z, player.getYRot() + 180.0F, 0.0F);
      if (!sl.noCollision(mech)) {
         mech.snapTo(player.getX(), player.getY(), player.getZ(), player.getYRot(), 0.0F);
      }
      mech.setOwner(player);
      mech.setHealth(mech.getMaxHealth() * Math.max(0.05F, t.getFloatOr("health", 1.0F)));
      mech.setEnergy((float)(mech.def().energy() * t.getFloatOr("energy", 1.0F)));
      mech.setCustomName(null);
      sl.addFreshEntity(mech);
      t.putIntArray("mech", UUIDUtil.uuidToIntArray(mech.getUUID()));
      save(stack, t);
      player.playSound(SoundEvents.BEACON_POWER_SELECT, 1.0F, 0.8F);
      player.sendOverlayMessage(Component.translatable("animecombat.mech.deployed", mech.getDisplayName()).withStyle(ChatFormatting.AQUA));
      return InteractionResult.SUCCESS;
   }

   @Override
   public void inventoryTick(ItemStack stack, ServerLevel level, Entity entity, EquipmentSlot slot) {
      if (entity instanceof ServerPlayer p && p.tickCount % 40 == 0) {
         int stage = this.stageFor(p);
         String mech = this.line.stages().get(stage).mech();
         CustomModelData cmd = stack.get(DataComponents.CUSTOM_MODEL_DATA);
         if (cmd == null || cmd.strings().isEmpty() || !cmd.strings().get(0).equals(mech)) {
            stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(mech), List.of()));
            CompoundTag t = tag(stack);
            int prev = t.getIntOr("stage", 0);
            if (stage > prev) {
               MechDef d = MechContent.def(mech);
               p.sendSystemMessage(Component.translatable("animecombat.mech.upgraded", Component.translatable(this.line.ns() + ".mech_line." + this.line.id()),
                  d == null ? Component.literal(mech) : Component.translatable(d.langKey())).withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD));
               p.playSound(SoundEvents.TOTEM_USE, 0.6F, 1.2F);
            }
            t.putInt("stage", stage);
            save(stack, t);
         }
      }
   }

   @Override
   public void appendHoverText(ItemStack stack, TooltipContext ctx, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      CustomModelData cmd = stack.get(DataComponents.CUSTOM_MODEL_DATA);
      String current = cmd != null && !cmd.strings().isEmpty() ? cmd.strings().get(0) : this.line.stages().get(0).mech();
      for (int i = 0; i < this.line.stages().size(); i++) {
         MechDef.Stage s = this.line.stages().get(i);
         MechDef d = MechContent.def(s.mech());
         Component name = d == null ? Component.literal(s.mech()) : Component.translatable(d.langKey());
         boolean here = s.mech().equals(current);
         out.accept(Component.literal(here ? "▶ " : "   ").append(name).withStyle(here ? ChatFormatting.AQUA : ChatFormatting.DARK_GRAY));
      }
      MechDef d = MechContent.def(current);
      if (d != null) {
         out.accept(Component.translatable("animecombat.mech.stats", (int)d.health(), (int)d.armor(), String.format("%.2f", d.speed()),
            d.flight() ? Component.translatable("animecombat.mech.float") : Component.translatable("animecombat.mech.ground")).withStyle(ChatFormatting.GRAY));
         for (int i = 0; i < d.weaponNames().size(); i++) {
            out.accept(Component.literal(" " + (i + 1) + ": " + d.weaponNames().get(i)).withStyle(ChatFormatting.DARK_AQUA));
         }
      }
      out.accept(Component.translatable("animecombat.mech.key_hint").withStyle(ChatFormatting.DARK_GRAY));
   }

   /** A frame was destroyed: its owner's key goes in for repairs. */
   static void onDestroyed(MechEntity mech) {
      if (!(mech.getOwner() instanceof ServerPlayer p)) {
         return;
      }
      Inventory inv = p.getInventory();
      for (int i = 0; i < inv.getContainerSize(); i++) {
         ItemStack s = inv.getItem(i);
         if (s.getItem() instanceof MechKeyItem) {
            CompoundTag t = tag(s);
            UUID id = t.getIntArray("mech").map(UUIDUtil::uuidFromIntArray).orElse(null);
            if (mech.getUUID().equals(id)) {
               t.remove("mech");
               t.putFloat("health", 1.0F);
               t.putFloat("energy", 1.0F);
               t.putLong("repair_until", p.level().getGameTime() + REPAIR_TICKS);
               save(s, t);
               return;
            }
         }
      }
   }
}
