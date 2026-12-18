package dev.animecombat.codegeass;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.jjk.JjkContent;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;

/**
 * Code Geass runtime: registers the Geass behaviours, gives the Code bearers their immortality,
 * and lets hostile pilots board their Knightmare Frame mid-fight and eject when it is destroyed.
 *
 * The tables live in /animecombat/codegeass_mechs.json ("pilots", "immortals").
 */
public final class CodeGeass implements ModInitializer {
   public static final String NS = "codegeass";
   private static final String DEPLOYED = "codegeass_deployed";
   private static final String PILOT_PREFIX = "codegeass_pilot=";

   record Pilot(String character, String unit, double at, String shout) {
   }

   private static final Map<String, Pilot> PILOTS = new HashMap<>();
   private static final Set<String> IMMORTALS = new HashSet<>();

   @Override
   public void onInitialize() {
      GeassExecutors.register();
      load();
      ServerTickEvents.END_SERVER_TICK.register(CodeGeass::tick);
      ServerLivingEntityEvents.AFTER_DEATH.register(CodeGeass::afterDeath);
      ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
         if (entity instanceof LivingEntity le && IMMORTALS.contains(id(entity))) {
            GeassExecutors.bestowCode(le, 2);
         }
      });
      AnimeCombat.LOGGER.info("Code Geass: {} pilots can deploy Knightmares, {} Code bearers", PILOTS.size(), IMMORTALS.size());
   }

   private static String id(Entity e) {
      var key = EntityType.getKey(e.getType());
      return NS.equals(key.getNamespace()) ? key.getPath() : "";
   }

   private static void load() {
      try (InputStream in = CodeGeass.class.getResourceAsStream("/animecombat/codegeass_mechs.json")) {
         if (in == null) {
            return;
         }
         JsonObject root = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
         if (root.has("pilots")) {
            for (JsonElement e : root.getAsJsonArray("pilots")) {
               JsonObject o = e.getAsJsonObject();
               PILOTS.put(o.get("character").getAsString(), new Pilot(o.get("character").getAsString(), o.get("unit").getAsString(),
                  o.has("at") ? o.get("at").getAsDouble() : 0.6, o.has("shout") ? o.get("shout").getAsString() : null));
            }
         }
         if (root.has("immortals")) {
            root.getAsJsonArray("immortals").forEach(x -> IMMORTALS.add(x.getAsString()));
         }
      } catch (Exception ex) {
         AnimeCombat.LOGGER.error("Cannot read codegeass_mechs.json", ex);
      }
   }

   private static void tick(MinecraftServer server) {
      if (PILOTS.isEmpty() || server.getTickCount() % 10 != 0) {
         return;
      }
      for (ServerLevel level : server.getAllLevels()) {
         for (Entity e : level.getAllEntities()) {
            if (e instanceof Mob mob && mob.isAlive() && mob.getTarget() != null && !mob.entityTags().contains(DEPLOYED)) {
               Pilot p = PILOTS.get(id(mob));
               if (p != null && mob.getHealth() / mob.getMaxHealth() <= p.at()) {
                  deploy(level, mob, p);
               }
            }
         }
      }
   }

   private static void deploy(ServerLevel level, Mob pilot, Pilot p) {
      pilot.addTag(DEPLOYED);
      EntityType<? extends Mob> type = JjkContent.type(p.unit());
      if (type == null || !(type.create(level, EntitySpawnReason.TRIGGERED) instanceof Mob unit)) {
         return;
      }
      unit.snapTo(pilot.getX(), pilot.getY(), pilot.getZ(), pilot.getYRot(), 0.0F);
      unit.finalizeSpawn(level, level.getCurrentDifficultyAt(pilot.blockPosition()), EntitySpawnReason.TRIGGERED, null);
      unit.addTag(PILOT_PREFIX + p.character() + "=" + Math.max(0.25F, pilot.getHealth() / pilot.getMaxHealth()));
      unit.setPersistenceRequired();
      unit.setTarget(pilot.getTarget());
      level.addFreshEntity(unit);
      level.sendParticles(ParticleTypes.CLOUD, pilot.getX(), pilot.getY() + 1, pilot.getZ(), 30, 1.0, 1.5, 1.0, 0.05);
      level.playSound(null, pilot.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.HOSTILE, 2.0F, 0.6F);
      Component line = p.shout() == null ? Component.translatable("codegeass.pilot.deploy", pilot.getDisplayName(), unit.getDisplayName())
         : Component.translatable("codegeass.pilot.shout", pilot.getDisplayName(), Component.literal(p.shout()));
      for (ServerPlayer pl : level.players()) {
         if (pl.distanceToSqr(pilot) < 64 * 64) {
            pl.sendSystemMessage(line.copy().withStyle(ChatFormatting.GOLD));
         }
      }
      pilot.discard();
   }

   private static void afterDeath(LivingEntity dead, net.minecraft.world.damagesource.DamageSource source) {
      if (!(dead.level() instanceof ServerLevel level)) {
         return;
      }
      for (String tag : dead.entityTags()) {
         if (!tag.startsWith(PILOT_PREFIX)) {
            continue;
         }
         String[] parts = tag.substring(PILOT_PREFIX.length()).split("=");
         EntityType<? extends Mob> type = JjkContent.type(parts[0]);
         if (type != null && type.create(level, EntitySpawnReason.TRIGGERED) instanceof Mob pilot) {
            pilot.snapTo(dead.getX(), dead.getY() + dead.getBbHeight(), dead.getZ(), dead.getYRot(), 0.0F);
            pilot.finalizeSpawn(level, level.getCurrentDifficultyAt(dead.blockPosition()), EntitySpawnReason.TRIGGERED, null);
            pilot.addTag(DEPLOYED);
            pilot.setPersistenceRequired();
            float frac = 0.4F;
            try {
               frac = Math.min(0.6F, Float.parseFloat(parts[1]));
            } catch (RuntimeException ignored) {
            }
            pilot.setHealth(pilot.getMaxHealth() * frac);
            pilot.setDeltaMovement(0, 1.1, 0);
            pilot.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 120, 0));
            if (source.getEntity() instanceof LivingEntity killer) {
               pilot.setTarget(killer);
            }
            level.addFreshEntity(pilot);
            for (ServerPlayer pl : level.players()) {
               if (pl.distanceToSqr(dead) < 64 * 64) {
                  pl.sendSystemMessage(Component.translatable("codegeass.pilot.eject", pilot.getDisplayName()).withStyle(ChatFormatting.YELLOW));
               }
            }
         }
         return;
      }
   }
}
