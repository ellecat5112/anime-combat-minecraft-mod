package dev.animecombat.client;

import dev.animecombat.client.vfx.ModeAuras;
import dev.animecombat.client.vfx.VfxDispatcher;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.network.Payloads;
import dev.animecombat.vfx.VfxCue;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

public final class ClientNetworking {
   private ClientNetworking() {
   }

   static void register() {
      ClientPlayNetworking.registerGlobalReceiver(Payloads.ContentSync.TYPE, (p, ctx) -> ClientState.onContent(p.gzipped()));
      ClientPlayNetworking.registerGlobalReceiver(Payloads.ProfileSync.TYPE, (p, ctx) -> ClientState.onProfile(p.json()));
      ClientPlayNetworking.registerGlobalReceiver(Payloads.CombatState.TYPE, (p, ctx) -> ClientState.onCombatState(p));
      ClientPlayNetworking.registerGlobalReceiver(Payloads.ModeAura.TYPE, (p, ctx) -> ModeAuras.set(p.entityId(), p.power(), p.stage()));
      ClientPlayNetworking.registerGlobalReceiver(
         Payloads.VfxCue.TYPE,
         (p, ctx) -> ContentId.tryParse(p.vfx())
            .ifPresent(id -> VfxDispatcher.play(new VfxCue(id, p.x(), p.y(), p.z(), p.dirX(), p.dirY(), p.dirZ(), p.source(), p.target(), p.seed(), p.scale())))
      );
   }

   public static void send(CustomPacketPayload payload) {
      if (ClientPlayNetworking.canSend(payload.type())) {
         ClientPlayNetworking.send(payload);
      }
   }
}
