package dev.animecombat.server;

import dev.animecombat.combat.ModeState;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.network.Payloads;
import java.util.HashSet;
import java.util.Set;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

public final class VfxSender {
   private VfxSender() {
   }

   public static void send(Entity source, ContentId vfx, Vec3 origin, Vec3 dir, Entity target) {
      if (vfx != null) {
         Payloads.VfxCue cue = new Payloads.VfxCue(
            vfx.toString(),
            origin.x,
            origin.y,
            origin.z,
            (float)dir.x,
            (float)dir.y,
            (float)dir.z,
            source.getId(),
            target == null ? -1 : target.getId(),
            source.level().getRandom().nextLong(),
            1.0F
         );
         Set<ServerPlayer> receivers = new HashSet<>(PlayerLookup.tracking(source));
         if (source instanceof ServerPlayer sp) {
            receivers.add(sp);
         }

         for (ServerPlayer p : receivers) {
            if (ServerPlayNetworking.canSend(p, Payloads.VfxCue.TYPE)) {
               ServerPlayNetworking.send(p, cue);
            }
         }
      }
   }

   public static void sendAura(ServerPlayer player, ModeState mode) {
      Payloads.ModeAura aura = aura(player, mode);
      Set<ServerPlayer> receivers = new HashSet<>(PlayerLookup.tracking(player));
      receivers.add(player);

      for (ServerPlayer p : receivers) {
         if (ServerPlayNetworking.canSend(p, Payloads.ModeAura.TYPE)) {
            ServerPlayNetworking.send(p, aura);
         }
      }
   }

   public static void sendAuraFor(Entity entity, ContentId power, int stage) {
      Payloads.ModeAura aura = stage <= 0 ? new Payloads.ModeAura(entity.getId(), "", 0) : new Payloads.ModeAura(entity.getId(), power.toString(), stage);

      for (ServerPlayer p : PlayerLookup.tracking(entity)) {
         if (ServerPlayNetworking.canSend(p, Payloads.ModeAura.TYPE)) {
            ServerPlayNetworking.send(p, aura);
         }
      }
   }

   public static void sendAuraTo(ServerPlayer receiver, Entity entity, ModeState mode) {
      if (mode != null && ServerPlayNetworking.canSend(receiver, Payloads.ModeAura.TYPE)) {
         ServerPlayNetworking.send(receiver, aura(entity, mode));
      }
   }

   private static Payloads.ModeAura aura(Entity entity, ModeState mode) {
      return mode == null ? new Payloads.ModeAura(entity.getId(), "", 0) : new Payloads.ModeAura(entity.getId(), mode.power().toString(), mode.stage());
   }

   public static void fromCaster(LivingEntity caster, ContentId vfx, Entity target) {
      send(caster, vfx, caster.position(), caster.getLookAngle(), target);
   }
}
