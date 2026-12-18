package dev.animecombat.server;

import dev.animecombat.bridge.Ids;
import dev.animecombat.core.content.BossDef;
import dev.animecombat.core.content.CraftDef;
import dev.animecombat.core.content.StructureDef;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.item.ModItems;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;

public final class ProgressionHooks {
   private static final Map<UUID, Map<UUID, Float>> BOSS_DAMAGE = new HashMap<>();
   public static final String INVENTORY_STATION = "minecraft:inventory";

   private ProgressionHooks() {
   }

   static List<BossDef> bossesMatching(ContentRegistry reg, Entity entity) {
      List<BossDef> out = new ArrayList<>();

      for (BossDef b : reg.bosses()) {
         if (matchesEntity(entity, b.entity()) && (b.tag() == null || b.tag().isBlank() || entity.entityTags().contains(b.tag()))) {
            out.add(b);
         }
      }

      return out;
   }

   private static boolean matchesEntity(Entity entity, String matcher) {
      if (matcher.startsWith("#")) {
         Identifier tag = Identifier.tryParse(matcher.substring(1));
         return tag != null && entity.typeHolder().is(TagKey.create(Registries.ENTITY_TYPE, tag));
      } else {
         Identifier id = Identifier.tryParse(matcher);
         return id != null && entity.typeHolder().is(id);
      }
   }

   static void recordDamage(LivingEntity victim, ServerPlayer attacker, float amount) {
      if (!(amount <= 0.0F) && !(victim instanceof ServerPlayer)) {
         if (BOSS_DAMAGE.containsKey(victim.getUUID()) || !bossesMatching(CombatServer.engine().registry(), victim).isEmpty()) {
            float counted = Math.min(amount, Math.max(0.0F, victim.getHealth()));
            BOSS_DAMAGE.computeIfAbsent(victim.getUUID(), k -> new LinkedHashMap<>()).merge(attacker.getUUID(), counted, Float::sum);
         }
      }
   }

   static void onEntityDeath(LivingEntity entity) {
      Map<UUID, Float> damage = BOSS_DAMAGE.remove(entity.getUUID());
      if (damage != null && CombatServer.running()) {
         double total = damage.values().stream().mapToDouble(Float::doubleValue).sum();
         if (!(total <= 0.0)) {
            MinecraftServer server = CombatServer.get().server();

            for (BossDef boss : bossesMatching(CombatServer.engine().registry(), entity)) {
               damage.forEach((playerId, dealt) -> {
                  ServerPlayer p = server.getPlayerList().getPlayer(playerId);
                  if (p != null && dealt.floatValue() / total >= boss.minDamageShare()) {
                     CombatServer.get().actions().milestone(p, boss.milestone());
                  }
               });
            }
         }
      }
   }

   static void forget(Entity entity) {
      BOSS_DAMAGE.remove(entity.getUUID());
   }

   static void clear() {
      BOSS_DAMAGE.clear();
   }

   static void checkStructures(ServerPlayer player) {
      ContentRegistry reg = CombatServer.engine().registry();
      if (!reg.structures().isEmpty() && !player.isSpectator()) {
         CharacterSlot slot = CombatServer.get().players().get(player).slot();
         ServerLevel level = player.level();

         for (StructureDef def : reg.structures()) {
            Milestone m = def.milestone();
            if (!slot.milestones().has(m)) {
               StructureStart start = level.structureManager()
                  .getStructureWithPieceAt(player.blockPosition(), holder -> matchesStructure(holder, def.structure()));
               if (start != null && !start.getPieces().isEmpty()) {
                  CombatServer.get().actions().milestone(player, m);
               }
            }
         }
      }
   }

   private static boolean matchesStructure(Holder<Structure> holder, String matcher) {
      if (matcher.startsWith("#")) {
         Identifier tag = Identifier.tryParse(matcher.substring(1));
         return tag != null && holder.is(TagKey.create(Registries.STRUCTURE, tag));
      } else {
         Identifier id = Identifier.tryParse(matcher);
         return id != null && holder.is(id);
      }
   }

   public static void onCrafted(ServerPlayer player, ItemStack stack) {
      if (CombatServer.running() && !stack.isEmpty()) {
         ContentRegistry reg = CombatServer.engine().registry();
         if (!reg.crafts().isEmpty()) {
            String station = station(player.containerMenu);
            Identifier catalyst = (Identifier)stack.get(ModItems.CATALYST);

            for (CraftDef def : reg.crafts()) {
               if (WeaponMatcher.matches(stack.typeHolder(), def.item())
                  && (def.catalyst() == null || catalyst != null && Ids.toCore(catalyst).equals(def.catalyst()))
                  && (def.station() == null || def.station().equals(station))) {
                  CombatServer.get().actions().milestone(player, def.milestone());
               }
            }
         }
      }
   }

   static String station(AbstractContainerMenu menu) {
      if (menu != null && !(menu instanceof InventoryMenu)) {
         try {
            Identifier id = BuiltInRegistries.MENU.getKey(menu.getType());
            return id == null ? "minecraft:inventory" : id.toString();
         } catch (UnsupportedOperationException var2) {
            return "minecraft:inventory";
         }
      } else {
         return "minecraft:inventory";
      }
   }
}
