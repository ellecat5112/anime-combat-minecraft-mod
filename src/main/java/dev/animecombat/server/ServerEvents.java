package dev.animecombat.server;

import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import java.util.Set;
import java.util.UUID;
import dev.animecombat.jjk.ShikigamiEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.damagesource.DamageSource;
import java.util.stream.Collectors;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.AfterDeath;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents.AfterRespawn;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents.Load;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents.Unload;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.EndDataPackReload;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.ServerStopping;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.EndTick;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents.Before;
import net.fabricmc.fabric.api.networking.v1.EntityTrackingEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.EntityTrackingEvents.StartTracking;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.Disconnect;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.Join;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;

public final class ServerEvents {
   private ServerEvents() {
   }

   public static void register() {
      ServerLifecycleEvents.SERVER_STARTING.register(CombatServer::start);
      ServerLifecycleEvents.SERVER_STOPPING.register((ServerStopping)server -> {
         CombatServer.stop();
         MeleeHooks.clear();
         ProgressionHooks.clear();
         WorldEffects.clear(server);
      });
      ServerLifecycleEvents.END_DATA_PACK_RELOAD.register((EndDataPackReload)(server, resources, success) -> {
         if (success && CombatServer.running()) {
            CombatServer.get().players().onContentReloaded();
         }
      });
      ServerPlayConnectionEvents.JOIN.register((Join)(handler, sender, server) -> CombatServer.get().players().onJoin(handler.getPlayer()));
      ServerPlayConnectionEvents.DISCONNECT.register((Disconnect)(handler, server) -> {
         if (CombatServer.running()) {
            CombatServer.get().players().onLeave(handler.getPlayer().getUUID());
         }
      });
      ServerTickEvents.END_SERVER_TICK.register((EndTick)server -> {
         if (CombatServer.running()) {
            CombatServer.get().players().tick();
            if (server.getTickCount() % 100 == 0) {
               PassiveAbilities.tick(server);
            }
         }

         WorldEffects.tick(server);
      });
      ServerEntityEvents.ENTITY_LOAD.register((Load)(entity, level) -> WorldEffects.onEntityLoad(entity));
      PlayerBlockBreakEvents.BEFORE
         .register((Before)(level, player, pos, state, be) -> !(level instanceof ServerLevel sl && WorldEffects.breakTemporary(sl, pos)));
      ServerPlayerEvents.AFTER_RESPAWN.register((AfterRespawn)(oldPlayer, newPlayer, alive) -> {
         if (CombatServer.running()) {
            CombatServer.get().players().onRespawn(newPlayer);
         }
      });
      EntityTrackingEvents.START_TRACKING.register((StartTracking)(entity, tracker) -> {
         if (entity instanceof ServerPlayer target && CombatServer.running()) {
            VfxSender.sendAuraTo(tracker, target, CombatServer.get().players().get(target).session().mode().orElse(null));
         }
      });
      ServerEntityEvents.ENTITY_UNLOAD.register((Unload)(entity, level) -> ProgressionHooks.forget(entity));
      ServerLivingEntityEvents.AFTER_DEATH.register((AfterDeath)(entity, source) -> {
         if (CombatServer.running()) {
            if (entity instanceof ServerPlayer dead) {
               CombatServer.get().players().resetSession(dead);
            }

            ProgressionHooks.onEntityDeath(entity);
            ServerPlayer killer = questKiller(entity, source);
            if (killer != null) {
               Set<String> tags = entity.typeHolder().tags().map(t -> "#" + t.location()).collect(Collectors.toSet());
               QuestEvent event = new QuestEvent(ObjectiveTypes.KILL_ENTITY, EntityType.getKey(entity.getType()).toString(), tags, 1);
               CombatServer.get().actions().questEvent(killer, event);
            }
         }
      });
      AttackEntityCallback.EVENT.register(MeleeHooks::onAttack);
   }

   /**
    * Works out which player should get quest credit for a kill. Direct hits count, and so do
    * kills by a player's summons (shikigami, chimeras and other owned mobs) and kills where the
    * last blow came from fire, a fall, an effect or anything else after a player hit the mob.
    */
   static ServerPlayer questKiller(LivingEntity victim, DamageSource source) {
      ServerPlayer p = playerBehind(source.getEntity(), victim);
      if (p == null) {
         p = playerBehind(source.getDirectEntity(), victim);
      }

      if (p == null) {
         p = playerBehind(victim.getKillCredit(), victim);
      }

      return p;
   }

   private static ServerPlayer playerBehind(Entity e, LivingEntity victim) {
      if (e == null || e == victim) {
         return null;
      } else if (e instanceof ServerPlayer sp) {
         return sp;
      } else {
         if (e instanceof OwnableEntity own && own.getOwner() instanceof ServerPlayer sp && sp != victim) {
            return sp;
         }

         if (e instanceof ShikigamiEntity shiki && shiki.owner() instanceof ServerPlayer sp && sp != victim) {
            return sp;
         }

         if (e.level() instanceof ServerLevel level) {
            UUID owner = WorldEffects.ownerOf(e).orElse(null);
            if (owner != null && level.getServer().getPlayerList().getPlayer(owner) instanceof ServerPlayer sp && sp != victim) {
               return sp;
            }
         }

         return null;
      }
   }
}
