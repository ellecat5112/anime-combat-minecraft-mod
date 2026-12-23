package dev.animecombat.network;

import dev.animecombat.AnimeCombat;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload.Type;

public final class Payloads {
   static final int MAX_ID = 256;
   static final int MAX_NAME = 64;
   static final int MAX_JSON = 4194304;

   private Payloads() {
   }

   private static <T extends CustomPacketPayload> Type<T> typeOf(String path) {
      return new Type(AnimeCombat.id(path));
   }

   static <E extends Enum<E>> E readEnum(RegistryFriendlyByteBuf buf, E[] values) {
      int i = buf.readVarInt();
      if (i >= 0 && i < values.length) {
         return values[i];
      } else {
         throw new IllegalArgumentException("Bad enum ordinal " + i);
      }
   }

   static float clampUnit(float f) {
      return Float.isFinite(f) ? Math.max(-1.0F, Math.min(1.0F, f)) : 0.0F;
   }

   public record AllocateStat(String stat, int points) implements CustomPacketPayload {
      public static final Type<Payloads.AllocateStat> TYPE = Payloads.typeOf("allocate_stat");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.AllocateStat> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeUtf(p.stat, 256);
         b.writeVarInt(p.points);
      }, b -> new Payloads.AllocateStat(b.readUtf(256), b.readVarInt()));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record Bar(String id, float current, float max, int color) {
   }

   public record CombatState(
      boolean combatMode, List<Payloads.Bar> bars, String modePower, int modeStage, int modeLockout, int dashCooldown, int airJumpsLeft, String cooldowns
   ) implements CustomPacketPayload {
      public static final Type<Payloads.CombatState> TYPE = Payloads.typeOf("combat_state");
      private static final int MAX_BARS = 32;
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.CombatState> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeBoolean(p.combatMode);
         b.writeVarInt(p.bars.size());

         for (Payloads.Bar bar : p.bars) {
            b.writeUtf(bar.id, 256);
            b.writeFloat(bar.current);
            b.writeFloat(bar.max);
            b.writeInt(bar.color);
         }

         b.writeUtf(p.modePower, 256);
         b.writeVarInt(p.modeStage);
         b.writeVarInt(p.modeLockout);
         b.writeVarInt(p.dashCooldown);
         b.writeVarInt(p.airJumpsLeft);
         b.writeUtf(p.cooldowns, 4194304);
      }, b -> {
         boolean on = b.readBoolean();
         int n = b.readVarInt();
         if (n >= 0 && n <= 32) {
            List<Payloads.Bar> bars = new ArrayList<>(n);

            for (int i = 0; i < n; i++) {
               bars.add(new Payloads.Bar(b.readUtf(256), b.readFloat(), b.readFloat(), b.readInt()));
            }

            return new Payloads.CombatState(on, bars, b.readUtf(256), b.readVarInt(), b.readVarInt(), b.readVarInt(), b.readVarInt(), b.readUtf(4194304));
         } else {
            throw new IllegalArgumentException("Bad bar count " + n);
         }
      });

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record ComboInput(Payloads.ComboKey key) implements CustomPacketPayload {
      public static final Type<Payloads.ComboInput> TYPE = Payloads.typeOf("combo_input");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.ComboInput> CODEC = StreamCodec.ofMember(
         (p, b) -> b.writeVarInt(p.key.ordinal()), b -> new Payloads.ComboInput(Payloads.readEnum(b, Payloads.ComboKey.values()))
      );

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   static byte[] gzip(String text) {
      try {
         java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();

         try (java.util.zip.GZIPOutputStream out = new java.util.zip.GZIPOutputStream(bytes)) {
            out.write(text.getBytes(java.nio.charset.StandardCharsets.UTF_8));
         }

         return bytes.toByteArray();
      } catch (java.io.IOException var6) {
         throw new io.netty.handler.codec.EncoderException(var6);
      }
   }

   static String gunzip(byte[] data) {
      try (java.util.zip.GZIPInputStream in = new java.util.zip.GZIPInputStream(new java.io.ByteArrayInputStream(data))) {
         return new String(in.readAllBytes(), java.nio.charset.StandardCharsets.UTF_8);
      } catch (java.io.IOException var6) {
         throw new io.netty.handler.codec.DecoderException(var6);
      }
   }

   public static enum ComboKey {
      HEAVY,
      GUARD,
      GUARD_HOLD;
   }

   // Gzipped content JSON. The server compresses it once per reload; every pack together is over
   // 100 MB of JSON and about 13 MB compressed, so it is never held as a String.
   public record ContentSync(byte[] gzipped) implements CustomPacketPayload {
      public static final int MAX_BYTES = 64 * 1024 * 1024;
      public static final Type<Payloads.ContentSync> TYPE = Payloads.typeOf("content_sync");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.ContentSync> CODEC = StreamCodec.ofMember(
         (p, b) -> b.writeByteArray(p.gzipped), b -> new Payloads.ContentSync(b.readByteArray(MAX_BYTES))
      );

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record LoadoutAction(Payloads.LoadoutOp op, String id, int index) implements CustomPacketPayload {
      public static final Type<Payloads.LoadoutAction> TYPE = Payloads.typeOf("loadout_action");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.LoadoutAction> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeVarInt(p.op.ordinal());
         b.writeUtf(p.id, 256);
         b.writeVarInt(p.index);
      }, b -> new Payloads.LoadoutAction(Payloads.readEnum(b, Payloads.LoadoutOp.values()), b.readUtf(256), b.readVarInt()));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public static enum LoadoutOp {
      EQUIP_POWER,
      UNEQUIP_POWER,
      EQUIP_STYLE,
      UNEQUIP_STYLE,
      BIND_ABILITY;
   }

   public record ModeAction(Payloads.ModeOp op) implements CustomPacketPayload {
      public static final Type<Payloads.ModeAction> TYPE = Payloads.typeOf("mode_action");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.ModeAction> CODEC = StreamCodec.ofMember(
         (p, b) -> b.writeVarInt(p.op.ordinal()), b -> new Payloads.ModeAction(Payloads.readEnum(b, Payloads.ModeOp.values()))
      );

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record ModeAura(int entityId, String power, int stage) implements CustomPacketPayload {
      public static final Type<Payloads.ModeAura> TYPE = Payloads.typeOf("mode_aura");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.ModeAura> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeVarInt(p.entityId);
         b.writeUtf(p.power, 256);
         b.writeVarInt(p.stage);
      }, b -> new Payloads.ModeAura(b.readVarInt(), b.readUtf(256), b.readVarInt()));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public static enum ModeOp {
      ADVANCE,
      EXIT,
      TRANSFORM;
   }

   public static enum RaceOp {
      CHOOSE,
      SELECT_FORM,
      CLEAR;
   }

   public record RaceAction(Payloads.RaceOp op, String id) implements CustomPacketPayload {
      public static final Type<Payloads.RaceAction> TYPE = Payloads.typeOf("race_action");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.RaceAction> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeVarInt(p.op.ordinal());
         b.writeUtf(p.id, 256);
      }, b -> new Payloads.RaceAction(Payloads.readEnum(b, Payloads.RaceOp.values()), b.readUtf(256)));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public static enum MoveKind {
      DASH,
      DOUBLE_JUMP;
   }

   public record Movement(Payloads.MoveKind kind, float forward, float strafe) implements CustomPacketPayload {
      public static final Type<Payloads.Movement> TYPE = Payloads.typeOf("movement");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.Movement> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeVarInt(p.kind.ordinal());
         b.writeFloat(p.forward);
         b.writeFloat(p.strafe);
      }, b -> new Payloads.Movement(Payloads.readEnum(b, Payloads.MoveKind.values()), Payloads.clampUnit(b.readFloat()), Payloads.clampUnit(b.readFloat())));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record ProfileSync(String json) implements CustomPacketPayload {
      public static final Type<Payloads.ProfileSync> TYPE = Payloads.typeOf("profile_sync");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.ProfileSync> CODEC = StreamCodec.ofMember(
         (p, b) -> b.writeUtf(p.json, 4194304), b -> new Payloads.ProfileSync(b.readUtf(4194304))
      );

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record QuestAction(Payloads.QuestOp op, String quest) implements CustomPacketPayload {
      public static final Type<Payloads.QuestAction> TYPE = Payloads.typeOf("quest_action");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.QuestAction> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeVarInt(p.op.ordinal());
         b.writeUtf(p.quest, 256);
      }, b -> new Payloads.QuestAction(Payloads.readEnum(b, Payloads.QuestOp.values()), b.readUtf(256)));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public static enum QuestOp {
      ACCEPT,
      ABANDON,
      CLAIM;
   }

   public record SlotAction(Payloads.SlotOp op, int index, String name) implements CustomPacketPayload {
      public static final Type<Payloads.SlotAction> TYPE = Payloads.typeOf("slot_action");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.SlotAction> CODEC = StreamCodec.ofMember((p, b) -> {
         b.writeVarInt(p.op.ordinal());
         b.writeVarInt(p.index);
         b.writeUtf(p.name, 64);
      }, b -> new Payloads.SlotAction(Payloads.readEnum(b, Payloads.SlotOp.values()), b.readVarInt(), b.readUtf(64)));

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public static enum SlotOp {
      CREATE,
      SWITCH,
      DELETE,
      RESET,
      RENAME;
   }

   public record ToggleCombatMode() implements CustomPacketPayload {
      public static final Type<Payloads.ToggleCombatMode> TYPE = Payloads.typeOf("toggle_combat_mode");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.ToggleCombatMode> CODEC = StreamCodec.unit(new Payloads.ToggleCombatMode());

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record UseAbility(int index) implements CustomPacketPayload {
      public static final Type<Payloads.UseAbility> TYPE = Payloads.typeOf("use_ability");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.UseAbility> CODEC = StreamCodec.ofMember(
         (p, b) -> b.writeVarInt(p.index), b -> new Payloads.UseAbility(b.readVarInt())
      );

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }

   public record VfxCue(String vfx, double x, double y, double z, float dirX, float dirY, float dirZ, int source, int target, long seed, float scale)
      implements CustomPacketPayload {
      public static final Type<Payloads.VfxCue> TYPE = Payloads.typeOf("vfx_cue");
      public static final StreamCodec<RegistryFriendlyByteBuf, Payloads.VfxCue> CODEC = StreamCodec.ofMember(
         (p, b) -> {
            b.writeUtf(p.vfx, 256);
            b.writeDouble(p.x);
            b.writeDouble(p.y);
            b.writeDouble(p.z);
            b.writeFloat(p.dirX);
            b.writeFloat(p.dirY);
            b.writeFloat(p.dirZ);
            b.writeVarInt(p.source);
            b.writeVarInt(p.target);
            b.writeLong(p.seed);
            b.writeFloat(p.scale);
         },
         b -> new Payloads.VfxCue(
            b.readUtf(256),
            b.readDouble(),
            b.readDouble(),
            b.readDouble(),
            b.readFloat(),
            b.readFloat(),
            b.readFloat(),
            b.readVarInt(),
            b.readVarInt(),
            b.readLong(),
            b.readFloat()
         )
      );

      public Type<? extends CustomPacketPayload> type() {
         return TYPE;
      }
   }
}
