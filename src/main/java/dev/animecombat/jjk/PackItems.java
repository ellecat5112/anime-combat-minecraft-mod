package dev.animecombat.jjk;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.EnumMap;
import java.util.Locale;
import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.item.equipment.Equippable;
import net.minecraft.world.level.block.Block;

final class PackItems {
   private PackItems() {
   }

   static Item create(String ns, String kind, JsonObject o, Properties props) {
      Rarity rarity = o.has("rarity") ? Rarity.valueOf(o.get("rarity").getAsString().toUpperCase(Locale.ROOT)) : Rarity.RARE;

      return (Item)(switch (kind) {
         case "stone" -> {
            PhilosopherStoneItem.install();
            yield new PhilosopherStoneItem(props.stacksTo(1).durability(o.get("charges").getAsInt()).rarity(rarity).fireResistant());
         }
         case "armor" -> armor(ns, o, props.rarity(rarity));
         case "automail_tool" -> tool(ns, o, props.rarity(rarity));
         case "relic" -> {
            props.stacksTo(o.has("stack") ? o.get("stack").getAsInt() : 16).rarity(rarity).fireResistant();
            if (o.has("glint") && o.get("glint").getAsBoolean()) {
               props.component(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
            }

            yield new LoreItem(props, o.has("label") ? o.get("label").getAsString() : null);
         }
         case "devil_fruit" -> new dev.animecombat.onepiece.DevilFruitItem(
            props.stacksTo(1).rarity(rarity).fireResistant(), o.get("power").getAsString()
         );
         case "origin" -> new dev.animecombat.marvel.OriginItem(
            props.stacksTo(16).rarity(rarity).fireResistant(), o.get("power").getAsString(), o.has("group") ? o.get("group").getAsString() : "origin"
         );
         case "cola" -> new dev.animecombat.mecha.EnergyFillerItem(props.stacksTo(16).rarity(rarity));
         case "power_relic" -> new dev.animecombat.dc.PowerRelicItem(
            props.stacksTo(1).rarity(rarity).fireResistant().component(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true), o.get("power").getAsString()
         );
         case "senzu", "dragon_ball" -> dev.animecombat.dragonball.DragonBall.create(kind, o, props);
         default -> throw new IllegalStateException("unknown item kind " + kind + " for " + ns + ":" + o.get("id").getAsString());
      });
   }

   private static TagKey<Item> repairs(String what) {
      return switch (what) {
         case "diamond" -> ItemTags.REPAIRS_DIAMOND_ARMOR;
         case "netherite" -> ItemTags.REPAIRS_NETHERITE_ARMOR;
         case "gold" -> ItemTags.REPAIRS_GOLD_ARMOR;
         default -> ItemTags.REPAIRS_IRON_ARMOR;
      };
   }

   private static Item armor(String ns, JsonObject o, Properties props) {
      JsonObject t = o.getAsJsonObject("tier");
      JsonArray def = t.getAsJsonArray("defense");
      Map<ArmorType, Integer> defense = new EnumMap<>(ArmorType.class);
      defense.put(ArmorType.BOOTS, def.get(0).getAsInt());
      defense.put(ArmorType.LEGGINGS, def.get(1).getAsInt());
      defense.put(ArmorType.CHESTPLATE, def.get(2).getAsInt());
      defense.put(ArmorType.HELMET, def.get(3).getAsInt());
      defense.put(ArmorType.BODY, def.get(2).getAsInt());
      ResourceKey<EquipmentAsset> asset = ResourceKey.create(EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(ns, o.get("asset").getAsString()));
      ArmorMaterial mat = new ArmorMaterial(
         t.get("durability").getAsInt(),
         defense,
         t.get("enchant").getAsInt(),
         SoundEvents.ARMOR_EQUIP_IRON,
         t.get("toughness").getAsFloat(),
         t.get("knockback").getAsFloat(),
         repairs(t.get("repair").getAsString()),
         asset
      );
      ArmorType type = ArmorType.valueOf(o.get("slot").getAsString().toUpperCase(Locale.ROOT));
      props.humanoidArmor(mat, type);
      if (o.has("model_only") && o.get("model_only").getAsBoolean()) {
         props.component(DataComponents.EQUIPPABLE, Equippable.builder(type.getSlot()).setEquipSound(mat.equipSound()).build());
      }

      ItemAttributeModifiers attrs = mat.createAttributes(type);
      EquipmentSlotGroup group = EquipmentSlotGroup.bySlot(type.getSlot());
      attrs = extra(ns, o, attrs, group, o.get("id").getAsString());
      props.attributes(attrs);
      if (o.has("fire_resistant") && o.get("fire_resistant").getAsBoolean()) {
         props.fireResistant();
      }

      return new LoreItem(props, o.has("label") ? o.get("label").getAsString() : null);
   }

   private static Item tool(String ns, JsonObject o, Properties props) {
      String base = o.get("material").getAsString();

      ToolMaterial m = switch (base) {
         case "diamond" -> ToolMaterial.DIAMOND;
         case "netherite" -> ToolMaterial.NETHERITE;
         default -> ToolMaterial.IRON;
      };
      ToolMaterial mat = new ToolMaterial(
         m.incorrectBlocksForDrops(),
         o.get("durability").getAsInt(),
         o.get("mining_speed").getAsFloat(),
         m.attackDamageBonus(),
         m.enchantmentValue(),
         m.repairItems()
      );
      float dmg = o.get("damage").getAsFloat();
      float speed = o.get("speed").getAsFloat();
      String type = o.get("tool").getAsString();

      TagKey<Block> mines = switch (type) {
         case "axe" -> BlockTags.MINEABLE_WITH_AXE;
         case "shovel" -> BlockTags.MINEABLE_WITH_SHOVEL;
         case "hoe" -> BlockTags.MINEABLE_WITH_HOE;
         default -> BlockTags.MINEABLE_WITH_PICKAXE;
      };
      switch (type) {
         case "axe":
            props.axe(mat, dmg, speed);
            break;
         case "shovel":
            props.shovel(mat, dmg, speed);
            break;
         case "hoe":
            props.hoe(mat, dmg, speed);
            break;
         default:
            props.tool(mat, mines, dmg, speed, 0.0F);
      }

      if (o.has("fire_resistant") && o.get("fire_resistant").getAsBoolean()) {
         props.fireResistant();
      }

      return new LoreItem(props, o.has("label") ? o.get("label").getAsString() : null);
   }

   private static ItemAttributeModifiers extra(String ns, JsonObject o, ItemAttributeModifiers attrs, EquipmentSlotGroup group, String id) {
      if (!o.has("attrs")) {
         return attrs;
      } else {
         int i = 0;

         for (JsonElement e : o.getAsJsonArray("attrs")) {
            JsonObject a = e.getAsJsonObject();
            Identifier aid = Identifier.withDefaultNamespace(a.get("attr").getAsString());
            Holder<Attribute> attr = (Holder<Attribute>)BuiltInRegistries.ATTRIBUTE
               .get(aid)
               .orElseThrow(() -> new IllegalStateException("unknown attribute " + aid + " on " + ns + ":" + id));
            String var12 = a.has("op") ? a.get("op").getAsString() : "add";

            Operation op = switch (var12) {
               case "multiply_base" -> Operation.ADD_MULTIPLIED_BASE;
               case "multiply_total" -> Operation.ADD_MULTIPLIED_TOTAL;
               default -> Operation.ADD_VALUE;
            };
            attrs = attrs.withModifierAdded(
               attr, new AttributeModifier(Identifier.fromNamespaceAndPath(ns, id + "_" + i++), a.get("amount").getAsDouble(), op), group
            );
         }

         return attrs;
      }
   }
}
