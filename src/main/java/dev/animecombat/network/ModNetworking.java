package dev.animecombat.network;

import dev.animecombat.server.CombatServer;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.RegistryFriendlyByteBuf;

public final class ModNetworking {
   private ModNetworking() {
   }

   public static void registerPayloads() {
      PayloadTypeRegistry<RegistryFriendlyByteBuf> c2s = PayloadTypeRegistry.serverboundPlay();
      c2s.register(Payloads.ToggleCombatMode.TYPE, Payloads.ToggleCombatMode.CODEC);
      c2s.register(Payloads.UseAbility.TYPE, Payloads.UseAbility.CODEC);
      c2s.register(Payloads.ComboInput.TYPE, Payloads.ComboInput.CODEC);
      c2s.register(Payloads.Movement.TYPE, Payloads.Movement.CODEC);
      c2s.register(Payloads.ModeAction.TYPE, Payloads.ModeAction.CODEC);
      c2s.register(Payloads.SlotAction.TYPE, Payloads.SlotAction.CODEC);
      c2s.register(Payloads.LoadoutAction.TYPE, Payloads.LoadoutAction.CODEC);
      c2s.register(Payloads.AllocateStat.TYPE, Payloads.AllocateStat.CODEC);
      c2s.register(Payloads.QuestAction.TYPE, Payloads.QuestAction.CODEC);
      c2s.register(Payloads.RaceAction.TYPE, Payloads.RaceAction.CODEC);
      PayloadTypeRegistry<RegistryFriendlyByteBuf> s2c = PayloadTypeRegistry.clientboundPlay();
      s2c.registerLarge(Payloads.ContentSync.TYPE, Payloads.ContentSync.CODEC, Payloads.ContentSync.MAX_BYTES + 1024);
      s2c.registerLarge(Payloads.ProfileSync.TYPE, Payloads.ProfileSync.CODEC, 12582912);
      s2c.register(Payloads.CombatState.TYPE, Payloads.CombatState.CODEC);
      s2c.register(Payloads.ModeAura.TYPE, Payloads.ModeAura.CODEC);
      s2c.register(Payloads.VfxCue.TYPE, Payloads.VfxCue.CODEC);
   }

   public static void registerServerReceivers() {
      ServerPlayNetworking.registerGlobalReceiver(Payloads.ToggleCombatMode.TYPE, (p, ctx) -> CombatServer.get().actions().toggleCombatMode(ctx.player()));
      ServerPlayNetworking.registerGlobalReceiver(Payloads.UseAbility.TYPE, (p, ctx) -> {
         if (!dev.animecombat.mecha.MechControl.useAbility(ctx.player(), p.index())) {
            CombatServer.get().actions().useAbility(ctx.player(), p.index());
         }
      });
      ServerPlayNetworking.registerGlobalReceiver(Payloads.ComboInput.TYPE, (p, ctx) -> {
         if (!dev.animecombat.mecha.MechControl.comboKey(ctx.player(), p.key())) {
            CombatServer.get().actions().comboKey(ctx.player(), p.key());
         }
      });
      ServerPlayNetworking.registerGlobalReceiver(Payloads.Movement.TYPE, (p, ctx) -> {
         if (!dev.animecombat.mecha.MechControl.movement(ctx.player(), p)) {
            CombatServer.get().actions().movement(ctx.player(), p);
         }
      });
      ServerPlayNetworking.registerGlobalReceiver(Payloads.ModeAction.TYPE, (p, ctx) -> CombatServer.get().actions().modeAction(ctx.player(), p.op()));
      ServerPlayNetworking.registerGlobalReceiver(Payloads.SlotAction.TYPE, (p, ctx) -> CombatServer.get().actions().slotAction(ctx.player(), p));
      ServerPlayNetworking.registerGlobalReceiver(Payloads.LoadoutAction.TYPE, (p, ctx) -> CombatServer.get().actions().loadoutAction(ctx.player(), p));
      ServerPlayNetworking.registerGlobalReceiver(
         Payloads.AllocateStat.TYPE, (p, ctx) -> CombatServer.get().actions().allocateStat(ctx.player(), p.stat(), p.points())
      );
      ServerPlayNetworking.registerGlobalReceiver(Payloads.QuestAction.TYPE, (p, ctx) -> CombatServer.get().actions().questAction(ctx.player(), p));
      ServerPlayNetworking.registerGlobalReceiver(Payloads.RaceAction.TYPE, (p, ctx) -> CombatServer.get().actions().raceAction(ctx.player(), p));
   }
}
