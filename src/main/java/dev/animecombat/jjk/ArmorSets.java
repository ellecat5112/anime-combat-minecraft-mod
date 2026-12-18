package dev.animecombat.jjk;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.EndTick;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.level.ItemLike;

public final class ArmorSets {
   private static final List<ArmorSets.ArmorSet> SETS = new ArrayList<>();
   private static final List<Item> ALL = new ArrayList<>();
   private static final EquipmentSlot[] SLOTS = new EquipmentSlot[]{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

   private ArmorSets() {
   }

   public static void init() {
      JsonObject root;
      try {
         label82: {
            try (InputStream in = ArmorSets.class.getResourceAsStream("/animecombat/armor.json")) {
               if (in != null) {
                  root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                  break label82;
               }
            }

            return;
         }
      } catch (IOException var14) {
         throw new IllegalStateException("cannot read animecombat/armor.json", var14);
      }

      for (JsonElement se : root.getAsJsonArray("sets")) {
         JsonObject s = se.getAsJsonObject();
         String ns = s.get("ns").getAsString();
         List<Item> pieces = new ArrayList<>();

         for (JsonElement pe : s.getAsJsonArray("pieces")) {
            JsonObject o = pe.getAsJsonObject();
            ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(ns, o.get("id").getAsString()));
            Item item = PackItems.create(ns, "armor", o, new Properties().setId(key));
            Registry.register(BuiltInRegistries.ITEM, key, item);
            pieces.add(item);
            ALL.add(item);
         }

         List<ArmorSets.Bonus> bonus = new ArrayList<>();
         if (s.has("bonus")) {
            for (JsonElement be : s.getAsJsonArray("bonus")) {
               JsonObject b = be.getAsJsonObject();
               Identifier eid = Identifier.parse(b.get("effect").getAsString());
               Holder<MobEffect> effect = (Holder<MobEffect>)BuiltInRegistries.MOB_EFFECT
                  .get(eid)
                  .orElseThrow(() -> new IllegalStateException("armour set " + s.get("id").getAsString() + ": unknown effect " + eid));
               bonus.add(new ArmorSets.Bonus(effect, b.has("amplifier") ? b.get("amplifier").getAsInt() : 0));
            }
         }

         SETS.add(new ArmorSets.ArmorSet(s.get("id").getAsString(), pieces, bonus));
      }

      Identifier tab = AnimeCombat.id("character_armor");
      Registry.register(
         BuiltInRegistries.CREATIVE_MODE_TAB,
         tab,
         FabricCreativeModeTab.builder()
            .title(Component.translatable("itemGroup.animecombat.character_armor"))
            .icon(() -> ALL.isEmpty() ? ItemStack.EMPTY : new ItemStack((ItemLike)ALL.get(Math.min(1, ALL.size() - 1))))
            .displayItems((params, out) -> ALL.forEach(out::accept))
            .build()
      );
      ServerTickEvents.END_SERVER_TICK.register((EndTick)server -> {
         if (server.getTickCount() % 20 == 0) {
            for (ServerPlayer p : server.getPlayerList().getPlayers()) {
               bonuses(p);
            }
         }
      });
      AnimeCombat.LOGGER.info("Character armour: {} sets, {} pieces", SETS.size(), ALL.size());
   }

   private static void bonuses(ServerPlayer p) {
      for (ArmorSets.ArmorSet set : SETS) {
         if (!set.bonus().isEmpty()) {
            int worn = 0;

            for (EquipmentSlot slot : SLOTS) {
               if (set.pieces().contains(p.getItemBySlot(slot).getItem())) {
                  worn++;
               }
            }

            if (worn >= set.pieces().size()) {
               for (ArmorSets.Bonus b : set.bonus()) {
                  p.addEffect(new MobEffectInstance(b.effect(), 60, b.amplifier(), true, false, true));
               }
            }
         }
      }
   }

   private record ArmorSet(String id, List<Item> pieces, List<ArmorSets.Bonus> bonus) {
   }

   private record Bonus(Holder<MobEffect> effect, int amplifier) {
   }
}
