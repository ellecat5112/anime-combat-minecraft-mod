package dev.animecombat.jjk;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.server.CombatServer;
import dev.animecombat.server.VfxSender;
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
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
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
 * Evolving weapons and transforming characters for the data-driven packs (Bleach, Seven Deadly Sins).
 *
 * Weapons: a pack weapon is a single item whose stage lives on the stack (Sealed, then Shikai, then
 * Bankai; Dragon Handle, then Lostvayne, then Assault Mode; and so on). Each stage has its own 3D
 * model (picked through the custom_model_data string), its own name and its own damage, speed and
 * reach. There is no Mode toggle: a weapon only ever grows.
 *  - Players: a stage is reached once its "ability" (unlocked by that stage's quest) is unlocked on
 *    the player's active character slot.
 *  - Character mobs: the weapon is released as the fight turns, at the health fractions given in
 *    "mob_health", with the wielder calling out the release.
 *
 * Forms: a character mob can transform into another character entity of its pack (Meliodas into his
 * Demon Mode, Escanor into The One, Diane into her giant form). The "forms" table maps an entity to
 * the entity it becomes and the health fraction at which it does. The new form keeps the old one's
 * target, tags, weapon and (a little more than) its health fraction. "min_stage" makes a form's
 * weapon start at a given stage.
 *
 * The tables live in /animecombat/&lt;pack&gt;_evolution.json so new content needs no code.
 */
public final class PackEvolution implements ModInitializer {
    public static final Logger LOG = LoggerFactory.getLogger("animecombat/evolution");
    private static final Identifier REACH_ID = Identifier.fromNamespaceAndPath("animecombat", "pack_weapon_reach");
    private static final int PERIOD = 10;

    record Stage(String id, String ability, String name, double damage, double speed, double reach,
                 double mobHealth, String shout, Rarity rarity) {}

    record Form(Identifier into, double mobHealth, String shout) {}

    /** Packs whose /animecombat/&lt;ns&gt;_evolution.json is read. */
    public static final List<String> PACKS = List.of("bleach", "sds", "onepiece", "marvel", "dragonball", "dc");
    private static final Map<Identifier, List<Stage>> WEAPONS = new HashMap<>();
    private static final Map<Identifier, Form> FORMS = new HashMap<>();
    private static final Map<Identifier, Integer> MIN_STAGE = new HashMap<>();

    @Override
    public void onInitialize() {
        for (String ns : PACKS) load(ns);
        ServerTickEvents.END_SERVER_TICK.register(PackEvolution::tick);
        LOG.info("Pack evolution: {} evolving weapons, {} transformations", WEAPONS.size(), FORMS.size());
    }

    private static void load(String ns) {
        String file = "/animecombat/" + ns + "_evolution.json";
        try (InputStream in = PackEvolution.class.getResourceAsStream(file)) {
            if (in == null) {
                LOG.warn("{} is missing", file);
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
            if (root.has("forms")) {
                for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("forms").entrySet()) {
                    JsonObject f = e.getValue().getAsJsonObject();
                    FORMS.put(Identifier.parse(e.getKey()), new Form(Identifier.parse(f.get("into").getAsString()),
                        f.get("mob_health").getAsDouble(), f.has("shout") ? f.get("shout").getAsString() : null));
                }
            }
            if (root.has("min_stage")) {
                for (Map.Entry<String, JsonElement> e : root.getAsJsonObject("min_stage").entrySet()) {
                    MIN_STAGE.put(Identifier.parse(e.getKey()), e.getValue().getAsInt());
                }
            }
        } catch (Exception ex) {
            LOG.error("Cannot read {}", file, ex);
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
        if ((WEAPONS.isEmpty() && FORMS.isEmpty()) || server.getTickCount() % PERIOD != 0) return;
        if (CombatServer.running()) {
            for (ServerPlayer player : server.getPlayerList().getPlayers()) {
                try {
                    tickPlayer(player);
                } catch (RuntimeException ex) {
                    LOG.debug("Weapon evolution failed for {}", player.getName().getString(), ex);
                }
            }
        }
        if (server.getTickCount() % (PERIOD * 2) != 0) return;
        for (ServerLevel level : server.getAllLevels()) {
            List<Mob> mobs = new ArrayList<>();
            for (Entity entity : level.getAllEntities()) {
                if (entity instanceof Mob mob && mob.isAlive() && PACKS.contains(EntityType.getKey(mob.getType()).getNamespace())) {
                    mobs.add(mob);
                }
            }
            for (Mob mob : mobs) {
                try {
                    if (!transform(level, mob)) tickMob(level, mob);
                } catch (RuntimeException ex) {
                    LOG.debug("Evolution failed for {}", mob, ex);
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
                    player.sendSystemMessage(Component.translatable(BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace() + ".evolve.player",
                        stages.get(0).name(), st.name()));
                    player.playSound(target == stages.size() - 1 ? SoundEvents.WITHER_SPAWN : SoundEvents.TOTEM_USE, 0.6f, 1.0f);
                    releaseVfx(player, target == stages.size() - 1);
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
        int target = Math.min(stages.size() - 1, MIN_STAGE.getOrDefault(EntityType.getKey(mob.getType()), 0));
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
            Component line = Component.translatable(BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace() + ".evolve.mob",
                mob.getDisplayName(), Component.literal(st.shout()));
            for (ServerPlayer p : level.players()) {
                if (p.distanceToSqr(mob) < 48 * 48) p.sendSystemMessage(line);
            }
        }
        mob.playSound(target == stages.size() - 1 ? SoundEvents.WITHER_SPAWN : SoundEvents.TOTEM_USE, 0.8f, 1.0f);
        releaseVfx(mob, target == stages.size() - 1);
    }

    private static final ContentId RELEASE_VFX = ContentId.parse("animecombat:evolve/release");
    private static final ContentId FINAL_RELEASE_VFX = ContentId.parse("animecombat:evolve/final_release");
    private static final ContentId TRANSFORM_VFX = ContentId.parse("animecombat:evolve/transform");

    /** A weapon release (Shikai, Lostvayne...) gets a burst of light; the final stage (Bankai...) gets the full show. */
    private static void releaseVfx(LivingEntity who, boolean finalStage) {
        VfxSender.send(who, finalStage ? FINAL_RELEASE_VFX : RELEASE_VFX, who.position(), who.getLookAngle(), null);
    }

    /** Turns a character mob into its next form once its health falls far enough. */
    private static boolean transform(ServerLevel level, Mob mob) {
        Form form = FORMS.get(EntityType.getKey(mob.getType()));
        if (form == null || mob.isRemoved() || mob.isDeadOrDying()) return false;
        float frac = mob.getHealth() / Math.max(1f, mob.getMaxHealth());
        if (frac > form.mobHealth()) return false;
        EntityType<? extends Mob> type = JjkContent.type(form.into().toString());
        if (type == null || !(type.create(level, EntitySpawnReason.CONVERSION) instanceof Mob next)) return false;
        next.snapTo(mob.getX(), mob.getY(), mob.getZ(), mob.getYRot(), mob.getXRot());
        next.finalizeSpawn(level, level.getCurrentDifficultyAt(mob.blockPosition()), EntitySpawnReason.CONVERSION, null);
        next.setHealth(Math.max(1f, Math.min(1f, frac + 0.15f) * next.getMaxHealth()));
        for (String tag : mob.entityTags()) next.addTag(tag);
        if (mob.isPersistenceRequired()) next.setPersistenceRequired();
        if (mob.hasCustomName()) next.setCustomName(mob.getCustomName());
        ItemStack held = mob.getMainHandItem();
        if (!held.isEmpty() && WEAPONS.containsKey(BuiltInRegistries.ITEM.getKey(held.getItem()))) {
            next.setItemSlot(EquipmentSlot.MAINHAND, held.copy());
        }
        LivingEntity target = mob.getTarget();
        level.addFreshEntity(next);
        if (target != null && target.isAlive()) next.setTarget(target);
        String ns = form.into().getNamespace();
        if (form.shout() != null) {
            Component line = Component.translatable(ns + ".evolve.mob", mob.getDisplayName(), Component.literal(form.shout()));
            for (ServerPlayer p : level.players()) {
                if (p.distanceToSqr(mob) < 48 * 48) p.sendSystemMessage(line);
            }
        }
        VfxSender.send(mob, TRANSFORM_VFX, mob.position(), mob.getLookAngle(), null);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, mob.getX(), mob.getY() + 1.0, mob.getZ(), 1, 0, 0, 0, 0);
        level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, mob.getX(), mob.getY() + 1.0, mob.getZ(), 60, 0.6, 1.0, 0.6, 0.08);
        level.playSound(null, mob.blockPosition(), SoundEvents.WITHER_SPAWN, mob.getSoundSource(), 0.8f, 1.2f);
        mob.discard();
        return true;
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
