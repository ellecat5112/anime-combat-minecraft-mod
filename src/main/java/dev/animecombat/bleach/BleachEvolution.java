package dev.animecombat.bleach;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.server.CombatServer;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Evolving Zanpakutō (and Resurrección / Quincy weapons).
 *
 * A Bleach weapon is a single item whose stage lives on the stack: Sealed, then Shikai, then Bankai
 * (or Sealed then Resurrección, and so on). Each stage has its own 3D model (picked through the
 * custom_model_data string), its own name and its own damage, speed and reach. There is no Mode
 * toggle: a weapon only ever grows.
 *
 * Players: the stage follows the wielder's progress. A stage is reached once its "ability"
 * (the stage's signature technique, unlocked by that stage's quest) is unlocked on the player's
 * active character slot.
 * Character mobs: the blade is released as the fight turns, at the health fractions given in
 * "mob_health", with the wielder calling out the release.
 *
 * The table lives in /animecombat/bleach_evolution.json so new weapons need no code.
 */
public final class BleachEvolution implements ModInitializer {
    public static final Logger LOG = LoggerFactory.getLogger("animecombat/bleach");
    private static final Identifier REACH_ID = Identifier.fromNamespaceAndPath("bleach", "zanpakuto_reach");
    private static final int PERIOD = 10;

    record Stage(String id, String ability, String name, double damage, double speed, double reach,
                 double mobHealth, String shout, Rarity rarity) {}

    private static final Map<Identifier, List<Stage>> WEAPONS = new HashMap<>();

    @Override
    public void onInitialize() {
        load();
        ServerTickEvents.END_SERVER_TICK.register(BleachEvolution::tick);
        LOG.info("Bleach: {} evolving weapons", WEAPONS.size());
    }

    private static void load() {
        try (InputStream in = BleachEvolution.class.getResourceAsStream("/animecombat/bleach_evolution.json")) {
            if (in == null) {
                LOG.warn("bleach_evolution.json is missing");
                return;
            }
            JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("weapons").entrySet()) {
                List<Stage> stages = new ArrayList<>();
                JsonArray arr = e.getValue().getAsJsonObject().getAsJsonArray("stages");
                for (JsonElement el : arr) {
                    JsonObject s = el.getAsJsonObject();
                    stages.add(new Stage(
                        s.get("id").getAsString(),
                        s.has("ability") ? s.get("ability").getAsString() : null,
                        s.get("name").getAsString(),
                        s.get("damage").getAsDouble(),
                        s.get("speed").getAsDouble(),
                        s.has("reach") ? s.get("reach").getAsDouble() : 0.0,
                        s.has("mob_health") ? s.get("mob_health").getAsDouble() : 1.0,
                        s.has("shout") ? s.get("shout").getAsString() : null,
                        rarity(s.has("rarity") ? s.get("rarity").getAsString() : "common")));
                }
                WEAPONS.put(Identifier.parse(e.getKey()), stages);
            }
        } catch (Exception ex) {
            LOG.error("Cannot read bleach_evolution.json", ex);
        }
    }

    private static Rarity rarity(String s) {
        return switch (s) {
            case "uncommon" -> Rarity.UNCOMMON;
            case "rare" -> Rarity.RARE;
            case "epic" -> Rarity.EPIC;
            default -> Rarity.COMMON;
        };
    }

    private static void tick(MinecraftServer server) {
        if (WEAPONS.isEmpty() || server.getTickCount() % PERIOD != 0) return;
        if (CombatServer.running()) {
            for (ServerPlayer player : server.getPlayerList().getPlayers()) {
                try {
                    tickPlayer(player);
                } catch (RuntimeException ex) {
                    LOG.debug("Bleach evolution failed for {}", player.getName().getString(), ex);
                }
            }
        }
        if (server.getTickCount() % (PERIOD * 2) != 0) return;
        for (ServerLevel level : server.getAllLevels()) {
            for (Entity entity : level.getAllEntities()) {
                if (entity instanceof Mob mob && "bleach".equals(EntityType.getKey(mob.getType()).getNamespace())) {
                    tickMob(level, mob);
                }
            }
        }
    }

    private static void tickPlayer(ServerPlayer player) {
        CharacterSlot slot = CombatServer.get().players().get(player).slot();
        Inventory inv = player.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack stack = inv.getItem(i);
            if (stack.isEmpty()) continue;
            List<Stage> stages = WEAPONS.get(BuiltInRegistries.ITEM.getKey(stack.getItem()));
            if (stages == null) continue;
            int target = 0;
            for (int s = 1; s < stages.size(); s++) {
                String ability = stages.get(s).ability();
                if (ability != null && slot.isUnlocked(ContentType.ABILITY, ContentId.parse(ability))) target = s;
            }
            int current = stageOf(stack, stages);
            if (current != target || !stack.has(DataComponents.CUSTOM_MODEL_DATA)) {
                apply(stack, stages.get(target));
                if (target > current && current >= 0) {
                    Stage st = stages.get(target);
                    player.sendSystemMessage(Component.translatable("bleach.evolve.player",
                        stages.get(0).name(), st.name()));
                    player.playSound(target == stages.size() - 1 ? SoundEvents.WITHER_SPAWN : SoundEvents.TOTEM_USE, 0.6f, 1.0f);
                }
            }
        }
    }

    private static void tickMob(ServerLevel level, Mob mob) {
        ItemStack stack = mob.getMainHandItem();
        if (stack.isEmpty()) return;
        List<Stage> stages = WEAPONS.get(BuiltInRegistries.ITEM.getKey(stack.getItem()));
        if (stages == null) return;
        float frac = mob.getHealth() / Math.max(1f, mob.getMaxHealth());
        int target = 0;
        for (int s = 1; s < stages.size(); s++) {
            if (frac <= stages.get(s).mobHealth()) target = s;
        }
        int current = stageOf(stack, stages);
        if (current < 0) {
            apply(stack, stages.get(target));
            return;
        }
        if (target <= current) return; // a released blade is never sealed again mid-fight
        Stage st = stages.get(target);
        apply(stack, st);
        if (st.shout() != null) {
            Component line = Component.translatable("bleach.evolve.mob", mob.getDisplayName(), Component.literal(st.shout()));
            for (ServerPlayer p : level.players()) {
                if (p.distanceToSqr(mob) < 48 * 48) p.sendSystemMessage(line);
            }
        }
        mob.playSound(target == stages.size() - 1 ? SoundEvents.WITHER_SPAWN : SoundEvents.TOTEM_USE, 0.8f, 1.0f);
    }

    private static int stageOf(ItemStack stack, List<Stage> stages) {
        CustomModelData cmd = stack.get(DataComponents.CUSTOM_MODEL_DATA);
        if (cmd == null || cmd.strings().isEmpty()) return -1;
        String id = cmd.strings().get(0);
        for (int i = 0; i < stages.size(); i++) if (stages.get(i).id().equals(id)) return i;
        return -1;
    }

    static void apply(ItemStack stack, Stage st) {
        stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(st.id()), List.of()));
        stack.set(DataComponents.ITEM_NAME, Component.literal(st.name()));
        stack.set(DataComponents.RARITY, st.rarity());
        ItemAttributeModifiers.Builder b = ItemAttributeModifiers.builder()
            .add(Attributes.ATTACK_DAMAGE, new AttributeModifier(Item.BASE_ATTACK_DAMAGE_ID, st.damage(),
                AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND)
            .add(Attributes.ATTACK_SPEED, new AttributeModifier(Item.BASE_ATTACK_SPEED_ID, st.speed(),
                AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND);
        if (st.reach() != 0) {
            b.add(Attributes.ENTITY_INTERACTION_RANGE, new AttributeModifier(REACH_ID, st.reach(),
                AttributeModifier.Operation.ADD_VALUE), EquipmentSlotGroup.MAINHAND);
        }
        stack.set(DataComponents.ATTRIBUTE_MODIFIERS, b.build());
    }
}
