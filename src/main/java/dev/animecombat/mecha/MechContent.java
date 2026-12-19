package dev.animecombat.mecha;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityType.Builder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.Item.Properties;

/**
 * Loads every pack's mechs (/animecombat/<pack>_mechs.json), registers one entity type per mech,
 * one activation key per line, the Energy Filler and Sakuradite, and a creative tab per pack.
 */
public final class MechContent {
   /** Packs that ship mechs. A pack only needs its <ns>_mechs.json to join. */
   public static final List<String> PACKS = List.of("codegeass", "onepiece", "marvel", "dragonball");
   private static final Map<String, MechDef> DEFS = new LinkedHashMap<>();
   private static final Map<EntityType<?>, MechDef> BY_TYPE = new LinkedHashMap<>();
   private static final Map<String, EntityType<MechEntity>> TYPES = new LinkedHashMap<>();
   private static final Map<String, MechDef.Line> LINES = new LinkedHashMap<>();
   private static final Map<String, MechKeyItem> KEYS = new LinkedHashMap<>();
   private static final Map<String, List<Item>> TAB = new LinkedHashMap<>();
   public static Item ENERGY_FILLER;
   public static Item SAKURADITE;

   private MechContent() {
   }

   public static void init() {
      for (String ns : PACKS) {
         JsonObject spec = load(ns);
         if (spec == null) {
            continue;
         }
         for (JsonElement e : spec.getAsJsonArray("mechs")) {
            register(MechDef.parse(ns, e.getAsJsonObject()));
         }
         for (JsonElement e : spec.getAsJsonArray("lines")) {
            MechDef.Line line = MechDef.Line.parse(ns, e.getAsJsonObject());
            LINES.put(ns + ":" + line.id(), line);
            Identifier id = Identifier.fromNamespaceAndPath(ns, line.id() + "_key");
            ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id);
            MechKeyItem item = new MechKeyItem(new Properties().setId(key).stacksTo(1).fireResistant().rarity(rarity(line.rarity())), line);
            Registry.register(BuiltInRegistries.ITEM, key, item);
            KEYS.put(ns + ":" + line.id(), item);
            TAB.computeIfAbsent(ns, k -> new ArrayList<>()).add(item);
         }
         if (ENERGY_FILLER == null) {
            ENERGY_FILLER = item(ns, "energy_filler", p -> new EnergyFillerItem(p.stacksTo(16).rarity(Rarity.UNCOMMON)));
            SAKURADITE = item(ns, "sakuradite", p -> new Item(p.stacksTo(64).rarity(Rarity.UNCOMMON)));
         }
         tab(ns);
         AnimeCombat.LOGGER.info("Mecha pack {}: {} machines in {} lines", ns, DEFS.values().stream().filter(d -> d.ns().equals(ns)).count(),
            LINES.values().stream().filter(l -> l.ns().equals(ns)).count());
      }
   }

   private static Item item(String ns, String path, java.util.function.Function<Properties, Item> make) {
      ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(ns, path));
      Item item = make.apply(new Properties().setId(key));
      Registry.register(BuiltInRegistries.ITEM, key, item);
      TAB.computeIfAbsent(ns, k -> new ArrayList<>()).add(item);
      return item;
   }

   private static void tab(String ns) {
      List<Item> items = TAB.getOrDefault(ns, List.of());
      Identifier id = Identifier.fromNamespaceAndPath(ns, "knightmares");
      Registry.register(
         BuiltInRegistries.CREATIVE_MODE_TAB,
         id,
         FabricCreativeModeTab.builder()
            .title(Component.translatable("itemGroup." + ns + ".knightmares"))
            .icon(() -> items.isEmpty() ? new ItemStack(Items.MINECART) : new ItemStack(items.get(0)))
            .displayItems((params, out) -> items.forEach(out::accept))
            .build()
      );
   }

   private static Rarity rarity(String s) {
      return switch (s) {
         case "common" -> Rarity.COMMON;
         case "uncommon" -> Rarity.UNCOMMON;
         case "epic" -> Rarity.EPIC;
         default -> Rarity.RARE;
      };
   }

   private static JsonObject load(String ns) {
      String file = "/animecombat/" + ns + "_mechs.json";
      try (InputStream in = MechContent.class.getResourceAsStream(file)) {
         if (in == null) {
            AnimeCombat.LOGGER.warn("Mecha pack {} is missing ({})", ns, file);
            return null;
         }
         return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
      } catch (Exception ex) {
         throw new IllegalStateException("cannot read " + file, ex);
      }
   }

   private static void register(MechDef def) {
      if (DEFS.containsKey(def.id())) {
         throw new IllegalStateException("mech id " + def.id() + " is used twice");
      }
      DEFS.put(def.id(), def);
      ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, def.key());
      EntityType<MechEntity> type = Builder.createMob(MechEntity::new, MobCategory.MISC, b -> b.defaultAttributes(() -> attributes(def)))
         .sized(def.width(), def.height())
         .eyeHeight(def.height() * 0.85F)
         .clientTrackingRange(12)
         .build(key);
      Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
      BY_TYPE.put(type, def);
      TYPES.put(def.id(), type);
   }

   private static AttributeSupplier.Builder attributes(MechDef def) {
      return Mob.createMobAttributes()
         .add(Attributes.MAX_HEALTH, def.health())
         .add(Attributes.ARMOR, Math.min(30.0, def.armor()))
         .add(Attributes.ARMOR_TOUGHNESS, Math.min(20.0, def.toughness()))
         .add(Attributes.MOVEMENT_SPEED, def.speed())
         .add(Attributes.FLYING_SPEED, def.flySpeed())
         .add(Attributes.ATTACK_DAMAGE, def.melee())
         .add(Attributes.KNOCKBACK_RESISTANCE, 0.9)
         .add(Attributes.STEP_HEIGHT, def.step())
         .add(Attributes.SAFE_FALL_DISTANCE, 64.0)
         .add(Attributes.CAMERA_DISTANCE, def.camera())
         .add(Attributes.FOLLOW_RANGE, 16.0)
         .add(Attributes.WATER_MOVEMENT_EFFICIENCY, def.naval() ? 1.0 : 0.0);
   }

   public static MechDef def(EntityType<?> type) {
      MechDef d = BY_TYPE.get(type);
      if (d == null) {
         d = DEFS.get(BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath());
      }
      if (d == null) {
         throw new IllegalStateException("no mech for " + type);
      }
      return d;
   }

   public static MechDef def(String id) {
      return DEFS.get(id.indexOf(':') >= 0 ? id.substring(id.indexOf(':') + 1) : id);
   }

   public static EntityType<MechEntity> type(String id) {
      return TYPES.get(id.indexOf(':') >= 0 ? id.substring(id.indexOf(':') + 1) : id);
   }

   public static Map<String, EntityType<MechEntity>> types() {
      return TYPES;
   }

   public static Map<String, MechDef> mechs() {
      return DEFS;
   }

   public static MechDef.Line line(String nsId) {
      return LINES.get(nsId);
   }

   public static MechKeyItem key(String nsLine) {
      return KEYS.get(nsLine);
   }
}
