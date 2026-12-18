package dev.animecombat.naruto;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.ContentAccess;
import dev.animecombat.item.ModItems;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.CreativeModeTab.DisplayItemsGenerator;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.component.Weapon;
import net.minecraft.world.item.component.ItemAttributeModifiers.Builder;
import net.minecraft.world.level.ItemLike;

public final class NinjaTools {
   public static final String NAMESPACE = "naruto";
   private static final String SPEC_FILE = "/animecombat/naruto_tools.json";
   public static final EntityType<ThrownTool> THROWN_TOOL = registerEntity();
   private static final Map<String, Item> ITEMS = new LinkedHashMap<>();
   private static final List<Item> CANON = new ArrayList<>();
   private static final List<Item> FANON = new ArrayList<>();
   private static Item fallback = Items.STICK;

   private NinjaTools() {
   }

   public static void init() {
      for (JsonElement e : load().getAsJsonArray("tools")) {
         register(e.getAsJsonObject());
      }

      if (ITEMS.containsKey("kunai")) {
         fallback = ITEMS.get("kunai");
      }

      registerTabs();
      AnimeCombat.LOGGER.info("Naruto pack: {} ninja tools ({} basic, {} from the Naruto Fanon Wiki)", new Object[]{ITEMS.size(), CANON.size(), FANON.size()});
   }

   public static Item fallbackItem() {
      return fallback;
   }

   public static Map<String, Item> items() {
      return ITEMS;
   }

   private static JsonObject load() {
      try {
         JsonObject var1;
         try (InputStream in = NinjaTools.class.getResourceAsStream("/animecombat/naruto_tools.json")) {
            if (in == null) {
               throw new IllegalStateException("missing /animecombat/naruto_tools.json");
            }

            var1 = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
         }

         return var1;
      } catch (IOException var5) {
         throw new IllegalStateException("cannot read /animecombat/naruto_tools.json", var5);
      }
   }

   private static void register(JsonObject o) {
      ToolSpec spec = new ToolSpec(
         o.get("id").getAsString(),
         ToolSpec.Archetype.parse(o.get("archetype").getAsString()),
         o.has("tier") ? o.get("tier").getAsInt() : 1,
         o.has("element") && !o.get("element").isJsonNull() ? o.get("element").getAsString() : null,
         o.has("canon") && o.get("canon").getAsBoolean()
      );
      ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath("naruto", spec.id()));

      Properties props = new Properties().setId(key).rarity(switch (spec.tier()) {
         case 2 -> Rarity.RARE;
         case 3 -> Rarity.EPIC;
         default -> Rarity.COMMON;
      });
      if (spec.tier() >= 3) {
         props.fireResistant();
      }

      Item item;
      if (spec.archetype() == ToolSpec.Archetype.PILL) {
         Map<String, Double> restores = new LinkedHashMap<>();
         JsonObject r = o.has("restores") ? o.getAsJsonObject("restores") : new JsonObject();
         r.entrySet().forEach(en -> restores.put((String)en.getKey(), ((JsonElement)en.getValue()).getAsDouble()));
         float heal = o.has("heal") ? o.get("heal").getAsFloat() : 0.0F;
         props.stacksTo(16).food(new FoodProperties(1, 0.5F, true));
         item = new NinjaPillItem(props, spec, restores, heal);
      } else {
         if (spec.stackable()) {
            props.stacksTo(spec.archetype() == ToolSpec.Archetype.EXPLOSIVE ? 16 : 32);
         } else {
            props.durability(spec.durability());
         }

         double dmg = spec.archetype().damage * spec.tierMultiplier();
         if (dmg > 0.0) {
            Builder attrs = ItemAttributeModifiers.builder()
               .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(Item.BASE_ATTACK_DAMAGE_ID, dmg, Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
               .add(
                  Attributes.ATTACK_SPEED,
                  new AttributeModifier(Item.BASE_ATTACK_SPEED_ID, spec.archetype().speed, Operation.ADD_VALUE),
                  EquipmentSlotGroup.MAINHAND
               );
            if (spec.archetype().reach > 0.0) {
               attrs.add(
                  Attributes.ENTITY_INTERACTION_RANGE,
                  new AttributeModifier(Identifier.fromNamespaceAndPath("naruto", "tool_reach"), spec.archetype().reach, Operation.ADD_VALUE),
                  EquipmentSlotGroup.MAINHAND
               );
            }

            props.attributes(attrs.build());
            if (!spec.stackable()) {
               props.component(DataComponents.WEAPON, new Weapon(1));
            }
         }

         props.enchantable(spec.tier() >= 3 ? 22 : 14);
         item = new NinjaToolItem(props, spec);
      }

      Registry.register(BuiltInRegistries.ITEM, key, item);
      ITEMS.put(spec.id(), item);
      (spec.canon() ? CANON : FANON).add(item);
   }

   private static EntityType<ThrownTool> registerEntity() {
      ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, Identifier.fromNamespaceAndPath("naruto", "thrown_tool"));
      return (EntityType<ThrownTool>)Registry.register(
         BuiltInRegistries.ENTITY_TYPE,
         key,
         net.minecraft.world.entity.EntityType.Builder.<ThrownTool>of(ThrownTool::new, MobCategory.MISC)
            .sized(0.3F, 0.3F)
            .clientTrackingRange(6)
            .updateInterval(10)
            .build(key)
      );
   }

   private static void registerTabs() {
      tab(
         "ninja_tools",
         () -> CANON.isEmpty() ? new ItemStack(Items.IRON_SWORD) : new ItemStack((ItemLike)CANON.get(0)),
         (params, out) -> CANON.forEach(out::accept)
      );
      tab(
         "fanon_tools",
         () -> FANON.isEmpty() ? new ItemStack(Items.IRON_SWORD) : new ItemStack((ItemLike)FANON.get(0)),
         (params, out) -> FANON.forEach(out::accept)
      );
      tab(
         "jutsu_scrolls",
         () -> new ItemStack(ModItems.UNLOCK_CATALYST),
         (params, out) -> ContentAccess.get()
            .catalysts()
            .stream()
            .filter(c -> c.id().namespace().equals("naruto"))
            .forEach(c -> out.accept(ModItems.catalystStack(c.id(), 1)))
      );
   }

   private static void tab(String path, Supplier<ItemStack> icon, DisplayItemsGenerator items) {
      Identifier id = Identifier.fromNamespaceAndPath("naruto", path);
      Registry.register(
         BuiltInRegistries.CREATIVE_MODE_TAB,
         id,
         FabricCreativeModeTab.builder().title(Component.translatable("itemGroup.naruto." + path)).icon(icon).displayItems(items).build()
      );
   }
}
