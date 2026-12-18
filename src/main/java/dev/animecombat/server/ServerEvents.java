package dev.animecombat.server;

import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import java.util.Set;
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
            if (source.getEntity() instanceof ServerPlayer killer) {
               Set var6 = entity.typeHolder().tags().map(t -> "#" + t.location()).collect(Collectors.toSet());
               QuestEvent event = new QuestEvent(ObjectiveTypes.KILL_ENTITY, EntityType.getKey(entity.getType()).toString(), var6, 1);
               CombatServer.get().actions().questEvent(killer, event);
            }
         }
      });
      AttackEntityCallback.EVENT.register(MeleeHooks::onAttack);
   }
}
