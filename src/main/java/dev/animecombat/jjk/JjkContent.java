package dev.animecombat.jjk;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.ContentAccess;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.unlock.UnlockResult;
import dev.animecombat.item.ModItems;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.CombatServer;
import dev.animecombat.server.Domains;
import dev.animecombat.server.PlayerDataManager;
import dev.animecombat.server.ServerRewardSink;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;
import java.util.function.Supplier;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectionContext;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityType.Builder;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.CreativeModeTab.DisplayItemsGenerator;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.component.Weapon;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.levelgen.Heightmap.Types;

public final class JjkContent {
   public static final String NS = "jjk";
   public static final List<String> PACKS = List.of("jjk", "fma", "bleach", "sds", "codegeass", "onepiece", "marvel", "dragonball", "dc");
   public static final ContentId CONTRACTS = ContentId.of("jjk", "shikigami_contracts");
   private static final Map<String, CharacterDef> DEFS = new LinkedHashMap<>();
   private static final Map<EntityType<?>, CharacterDef> BY_TYPE = new LinkedHashMap<>();
   private static final Map<String, EntityType<? extends Mob>> TYPES = new LinkedHashMap<>();
   private static final Map<String, String> CONTRACT_POWERS = new LinkedHashMap<>();
   private static final Map<String, List<Item>> EGGS = new LinkedHashMap<>();
   private static final Map<String, List<Item>> GEAR = new LinkedHashMap<>();
   private static final List<Item> FINGERS = new ArrayList<>();

   private JjkContent() {
   }

   public static void init() {
      for (String ns : PACKS) {
         JsonObject spec = load(ns);
         if (spec != null) {
            CONTRACT_POWERS.put(ns, spec.has("contracts") ? spec.get("contracts").getAsString() : "shikigami_contracts");
            int before = DEFS.size();

            for (JsonElement e : spec.getAsJsonArray("characters")) {
               registerCharacter(CharacterDef.parse(ns, e.getAsJsonObject()));
            }

            for (JsonElement e : spec.getAsJsonArray("items")) {
               registerItem(ns, e.getAsJsonObject());
            }

            registerTabs(ns, spec.has("gear_tab") ? spec.get("gear_tab").getAsString() : "cursed_items");
            AnimeCombat.LOGGER
               .info(
                  "Character pack {}: {} characters, {} items",
                  new Object[]{ns, DEFS.size() - before, GEAR.getOrDefault(ns, List.of()).size() + (ns.equals("jjk") ? FINGERS.size() : 0)}
               );
         }
      }

      hooks();
      SukunaFingers.init();
      StructureGuardians.init();
   }

   public static CharacterDef def(EntityType<?> type) {
      CharacterDef d = BY_TYPE.get(type);
      if (d == null) {
         d = DEFS.get(BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath());
      }

      if (d == null) {
         throw new IllegalStateException("no pack character for " + type);
      } else {
         return d;
      }
   }

   public static EntityType<? extends Mob> type(String id) {
      return TYPES.get(id.indexOf(58) >= 0 ? id.substring(id.indexOf(58) + 1) : id);
   }

   public static Map<String, CharacterDef> characters() {
      return DEFS;
   }

   public static Map<String, EntityType<? extends Mob>> types() {
      return TYPES;
   }

   private static JsonObject load(String ns) {
      String file = "/animecombat/" + ns + ".json";

      try {
         JsonObject var3;
         try (InputStream in = JjkContent.class.getResourceAsStream(file)) {
            if (in == null) {
               AnimeCombat.LOGGER.warn("Character pack {} is missing ({})", ns, file);
               return null;
            }

            var3 = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
         }

         return var3;
      } catch (IOException var7) {
         throw new IllegalStateException("cannot read " + file, var7);
      }
   }

   private static void registerCharacter(CharacterDef def) {
      if (DEFS.containsKey(def.id())) {
         throw new IllegalStateException("character id " + def.id() + " is used by two packs");
      } else {
         DEFS.put(def.id(), def);
         Identifier id = def.key();
         ResourceKey<EntityType<?>> key = ResourceKey.create(Registries.ENTITY_TYPE, id);
         EntityType<? extends Mob> type;
         if (def.hostile()) {
            type = Builder.createMob(
                  HostileCharacter::new,
                  MobCategory.MONSTER,
                  b -> b
                     .spawnPlacement(
                        SpawnPlacementTypes.ON_GROUND,
                        Types.MOTION_BLOCKING_NO_LEAVES,
                        (t, level, reason, pos, random) -> Monster.checkMonsterSpawnRules(t, level, reason, pos, random)
                     )
               )
               .sized(def.width(), def.height())
               .eyeHeight(def.height() * 0.88F)
               .clientTrackingRange(10)
               .build(key);
         } else if (def.ally()) {
            type = Builder.createMob(
                  AllyCharacter::new,
                  MobCategory.CREATURE,
                  b -> b
                     .spawnPlacement(
                        SpawnPlacementTypes.ON_GROUND,
                        Types.MOTION_BLOCKING_NO_LEAVES,
                        (t, level, reason, pos, random) -> level.getRawBrightness(pos, 0) > 8 && Mob.checkMobSpawnRules(t, level, reason, pos, random)
                     )
               )
               .sized(def.width(), def.height())
               .eyeHeight(def.height() * 0.88F)
               .clientTrackingRange(10)
               .build(key);
         } else {
            type = Builder.createMob(ShikigamiEntity::new, MobCategory.MISC, b -> b)
               .sized(def.width(), def.height())
               .eyeHeight(def.height() * 0.85F)
               .clientTrackingRange(10)
               .build(key);
         }

         Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
         FabricDefaultAttributeRegistry.register(type, sharedAttributes(def, def.hostile()));
         BY_TYPE.put(type, def);
         TYPES.put(def.id(), type);
         ResourceKey<Item> egg = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(def.ns(), def.id() + "_spawn_egg"));
         EGGS.computeIfAbsent(def.ns(), k -> new ArrayList<>())
            .add((Item)Registry.register(BuiltInRegistries.ITEM, egg, new SpawnEggItem(new Properties().setId(egg).spawns(type))));
         if (def.spawn() != null && def.spawn().weight() > 0 && !def.summon() && def.structure() == null) {
            BiomeModifications.addSpawn(
               biomes(def.spawn().where()),
               def.hostile() ? MobCategory.MONSTER : MobCategory.CREATURE,
               type,
               def.spawn().weight(),
               def.spawn().min(),
               def.spawn().max()
            );
         }
      }
   }

   // Over 50,000 character types are registered once every pack is in. A separate AttributeSupplier for
   // each one cost several hundred MB of heap, but most characters share the same stats, and a supplier
   // is an immutable template (each mob copies it into its own AttributeMap), so identical ones are shared.
   private static final Map<List<Object>, net.minecraft.world.entity.ai.attributes.AttributeSupplier> SHARED_ATTRIBUTES = new HashMap<>();

   private static net.minecraft.world.entity.ai.attributes.AttributeSupplier sharedAttributes(CharacterDef def, boolean monster) {
      List<Object> key = List.of(
         monster, def.health(), def.attack(), def.armor(), def.speed(), def.follow(), def.grade(), def.boss(), Math.max(0.6, (double)(def.height() / 3.0F))
      );
      return SHARED_ATTRIBUTES.computeIfAbsent(key, k -> attributes(def, monster).build());
   }

   private static net.minecraft.world.entity.ai.attributes.AttributeSupplier.Builder attributes(CharacterDef def, boolean monster) {
      net.minecraft.world.entity.ai.attributes.AttributeSupplier.Builder b = monster ? Monster.createMonsterAttributes() : Mob.createMobAttributes();
      return b.add(Attributes.MAX_HEALTH, def.health())
         .add(Attributes.ATTACK_DAMAGE, def.attack())
         .add(Attributes.ARMOR, def.armor())
         .add(Attributes.ARMOR_TOUGHNESS, Math.min(12.0, def.armor() / 2.0))
         .add(Attributes.MOVEMENT_SPEED, def.speed())
         .add(Attributes.FOLLOW_RANGE, def.follow())
         .add(Attributes.FLYING_SPEED, def.speed() * 1.6)
         .add(Attributes.KNOCKBACK_RESISTANCE, Math.min(1.0, def.grade() * 0.12 + (def.boss() ? 0.3 : 0.0)))
         .add(Attributes.STEP_HEIGHT, Math.max(0.6, (double)(def.height() / 3.0F)));
   }

   private static Predicate<BiomeSelectionContext> biomes(String where) {
      return switch (where) {
         case "ocean" -> BiomeSelectors.tag(BiomeTags.IS_OCEAN);
         case "river" -> BiomeSelectors.tag(BiomeTags.IS_RIVER).or(BiomeSelectors.tag(BiomeTags.IS_BEACH));
         case "forest" -> BiomeSelectors.tag(BiomeTags.IS_FOREST).or(BiomeSelectors.tag(BiomeTags.IS_TAIGA));
         case "jungle" -> BiomeSelectors.tag(BiomeTags.IS_JUNGLE);
         case "mountain" -> BiomeSelectors.tag(BiomeTags.IS_MOUNTAIN);
         case "badlands" -> BiomeSelectors.tag(BiomeTags.IS_BADLANDS).or(BiomeSelectors.includeByKey(new ResourceKey[]{Biomes.DESERT}));
         case "swamp" -> BiomeSelectors.includeByKey(new ResourceKey[]{Biomes.SWAMP, Biomes.MANGROVE_SWAMP});
         case "dark" -> BiomeSelectors.includeByKey(new ResourceKey[]{Biomes.DARK_FOREST, Biomes.PALE_GARDEN, Biomes.DEEP_DARK});
         case "plains" -> BiomeSelectors.includeByKey(
            new ResourceKey[]{Biomes.PLAINS, Biomes.SUNFLOWER_PLAINS, Biomes.MEADOW, Biomes.CHERRY_GROVE, Biomes.SAVANNA, Biomes.FLOWER_FOREST}
         );
         case "nether" -> BiomeSelectors.foundInTheNether();
         case "end" -> BiomeSelectors.foundInTheEnd();
         case "frozen" -> BiomeSelectors.includeByKey(
            new ResourceKey[]{Biomes.SNOWY_PLAINS, Biomes.ICE_SPIKES, Biomes.FROZEN_PEAKS, Biomes.SNOWY_TAIGA, Biomes.SNOWY_SLOPES, Biomes.GROVE}
         );
         default -> BiomeSelectors.foundInOverworld();
      };
   }

   private static void registerItem(String ns, JsonObject o) {
      String id = o.get("id").getAsString();
      String kind = o.get("kind").getAsString();
      ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(ns, id));
      Properties props = new Properties().setId(key);

      Item item = (Item)(switch (kind) {
         case "tool" -> {
            double dmg = o.get("damage").getAsDouble();
            double speed = o.get("speed").getAsDouble();
            net.minecraft.world.item.component.ItemAttributeModifiers.Builder attrs = ItemAttributeModifiers.builder()
               .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(Item.BASE_ATTACK_DAMAGE_ID, dmg, Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
               .add(Attributes.ATTACK_SPEED, new AttributeModifier(Item.BASE_ATTACK_SPEED_ID, speed, Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND);
            double reach = o.has("reach") ? o.get("reach").getAsDouble() : 0.0;
            if (reach > 0.0) {
               attrs.add(
                  Attributes.ENTITY_INTERACTION_RANGE,
                  new AttributeModifier(Identifier.fromNamespaceAndPath(ns, "tool_reach"), reach, Operation.ADD_VALUE),
                  EquipmentSlotGroup.MAINHAND
               );
            }

            props.attributes(attrs.build())
               .durability(o.get("durability").getAsInt())
               .rarity(Rarity.EPIC)
               .component(DataComponents.WEAPON, new Weapon(1))
               .enchantable(18)
               .fireResistant();
            yield new CursedToolItem(props, o.get("effect").getAsString(), ns, o.has("label") ? o.get("label").getAsString() : ns + ".tool.cursed");
         }
         case "finger" -> new SukunaFingerItem(props.stacksTo(1).rarity(Rarity.EPIC).fireResistant(), o.get("index").getAsInt());
         case "contract" -> new ShikigamiContractItem(props.stacksTo(1).rarity(Rarity.RARE), ns, o.get("entity").getAsString());
         case "prison" -> new PrisonRealmItem(props.stacksTo(1).rarity(Rarity.EPIC).fireResistant());
         case "object" -> {
            List<String> release = new ArrayList<>();
            if (o.has("release")) {
               o.getAsJsonArray("release").forEach(x -> release.add(x.getAsString()));
            }

            yield new CursedObjectItem(
               props.stacksTo(16).rarity(Rarity.RARE),
               release,
               o.has("power") ? o.get("power").getAsString() : null,
               o.has("release_chance") ? o.get("release_chance").getAsDouble() : 1.0
            );
         }
         default -> PackItems.create(ns, kind, o, props);
      });
      Registry.register(BuiltInRegistries.ITEM, key, item);
      if (kind.equals("finger")) {
         FINGERS.add(item);
      } else {
         GEAR.computeIfAbsent(ns, k -> new ArrayList<>()).add(item);
      }
   }

   private static void registerTabs(String ns, String gearTab) {
      List<Item> eggs = EGGS.getOrDefault(ns, List.of());
      List<Item> gear = GEAR.getOrDefault(ns, List.of());
      tab(
         ns,
         "characters",
         () -> eggs.isEmpty() ? new ItemStack(Items.ZOMBIE_SPAWN_EGG) : new ItemStack((ItemLike)eggs.get(0)),
         (params, out) -> eggs.forEach(out::accept)
      );
      tab(ns, gearTab, () -> gear.isEmpty() ? new ItemStack(Items.NETHERITE_SWORD) : new ItemStack((ItemLike)gear.get(0)), (params, out) -> {
         gear.forEach(out::accept);
         if (ns.equals("jjk")) {
            FINGERS.forEach(out::accept);
         }
      });
      tab(
         ns,
         "technique_scrolls",
         () -> new ItemStack(ModItems.UNLOCK_CATALYST),
         (params, out) -> ContentAccess.get()
            .catalysts()
            .stream()
            .filter(c -> c.id().namespace().equals(ns))
            .forEach(c -> out.accept(ModItems.catalystStack(c.id(), 1)))
      );
   }

   private static void tab(String ns, String path, Supplier<ItemStack> icon, DisplayItemsGenerator items) {
      Identifier id = Identifier.fromNamespaceAndPath(ns, path);
      Registry.register(
         BuiltInRegistries.CREATIVE_MODE_TAB,
         id,
         FabricCreativeModeTab.builder().title(Component.translatable("itemGroup." + ns + "." + path)).icon(icon).displayItems(items).build()
      );
   }

   private static void hooks() {
      AbilityExecutors.SUMMON_HOOK = AbilityExecutors.SUMMON_HOOK
         .andThen(
            (entity, owner) -> {
               if (entity instanceof ShikigamiEntity s) {
                  s.setOwner(owner);
                  if (s.def().adapts() && owner instanceof ServerPlayer p && !contractBound(p, s.def().id())) {
                     s.setBerserk(true);
                     p.sendSystemMessage(
                        Component.translatable(s.def().ns() + ".contract.berserk", new Object[]{s.getDisplayName()})
                           .withStyle(new ChatFormatting[]{ChatFormatting.DARK_RED, ChatFormatting.BOLD})
                     );
                  }
               }
            }
         );
      Domains.BURNOUT = Domains.BURNOUT.andThen((caster, ticks) -> {
         if (caster instanceof JjkMob m) {
            m.brain().burnout(ticks);
         } else if (caster instanceof ServerPlayer p && CombatServer.running()) {
            CombatServer.get().actions().burnout(p, ticks);
         }
      });
      AbilityExecutors.addDamageModifier((caster, ability) -> caster instanceof JjkMob m ? m.def().abilityScale() : 1.0);
   }

   public static void questTrigger(ServerPlayer player, String trigger) {
      if (CombatServer.running()) {
         CombatServer.get().actions().questEvent(player, new QuestEvent(ObjectiveTypes.TRIGGER, trigger, Set.of(), 1));
      }
   }

   public static ContentId contractsPower(String ns) {
      return ContentId.of(ns, CONTRACT_POWERS.getOrDefault(ns, CONTRACTS.path()));
   }

   public static ContentId contractAbility(String shikigami) {
      CharacterDef d = DEFS.get(shikigami);
      String ns = d == null ? "jjk" : d.ns();
      return ContentId.of(ns, contractsPower(ns).path() + "/" + shikigami);
   }

   public static boolean contractBound(ServerPlayer player, String shikigami) {
      return CombatServer.running() && CombatServer.get().actions().activeSlot(player).isUnlocked(ContentType.ABILITY, contractAbility(shikigami));
   }

   static void completeContract(ServerPlayer player, CharacterDef def) {
      if (CombatServer.running()) {
         ContentRegistry reg = CombatServer.engine().registry();
         if (!reg.ability(contractAbility(def.id())).isEmpty()) {
            CharacterSlot slot = CombatServer.get().actions().activeSlot(player);
            List<UnlockTarget> grant = new ArrayList<>();
            ContentId contracts = contractsPower(def.ns());
            if (!slot.isUnlocked(ContentType.POWER, contracts)) {
               grant.add(UnlockTarget.power(contracts));
            }

            boolean alreadyBound = slot.isUnlocked(ContentType.ABILITY, contractAbility(def.id()));
            grant.add(UnlockTarget.ability(contractAbility(def.id())));
            if (CombatServer.get().actions().grant(player, grant)) {
               player.sendSystemMessage(
                  Component.translatable(def.ns() + ".contract.bound", new Object[]{Component.translatable(def.langKey())})
                     .withStyle(new ChatFormatting[]{ChatFormatting.AQUA, ChatFormatting.BOLD})
               );
               questTrigger(player, def.ns() + ":contract/" + def.id());
            } else if (alreadyBound) {
               questTrigger(player, def.ns() + ":contract/" + def.id());
            }
         }
      }
   }

   public static boolean grantPower(ServerPlayer player, String power) {
      if (!CombatServer.running()) {
         return false;
      } else {
         ContentId id = ContentId.parse(power);
         CharacterSlot slot = CombatServer.get().actions().activeSlot(player);
         if (slot.isUnlocked(ContentType.POWER, id)) {
            return false;
         } else {
            UnlockResult r = CombatServer.progression().grantPowerWithEverything(slot, id, new ServerRewardSink(player));
            PlayerDataManager.tell(player, r.feedback());
            if (r.success()) {
               CombatServer.get().actions().refresh(player);
            }

            return r.success();
         }
      }
   }
}
