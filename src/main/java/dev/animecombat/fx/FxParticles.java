package dev.animecombat.fx;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.animecombat.AnimeCombat;
import net.fabricmc.fabric.api.particle.v1.FabricParticleTypes;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;

/**
 * The mod's own effect particle. One type covers every look the VFX engine needs: {@link FxOptions#style()}
 * picks glow, core, spark or smoke, and the options carry colour, fade colour, size, lifetime and gravity.
 * Registered on both sides so the particle registry matches between client and server.
 */
public final class FxParticles {
   public static final int GLOW = 0;
   public static final int CORE = 1;
   public static final int SPARK = 2;
   public static final int SMOKE = 3;
   public static final ParticleType<FxParticles.FxOptions> FX = FabricParticleTypes.complex(
      true, type -> FxParticles.FxOptions.CODEC, type -> FxParticles.FxOptions.STREAM_CODEC
   );

   private FxParticles() {
   }

   public static void init() {
      Registry.register(BuiltInRegistries.PARTICLE_TYPE, AnimeCombat.id("fx"), FX);
   }

   public record FxOptions(int style, int color, int fade, float size, int life, float gravity) implements ParticleOptions {
      public static final MapCodec<FxParticles.FxOptions> CODEC = RecordCodecBuilder.mapCodec(
         i -> i.group(
               Codec.INT.fieldOf("style").forGetter(FxParticles.FxOptions::style),
               Codec.INT.fieldOf("color").forGetter(FxParticles.FxOptions::color),
               Codec.INT.fieldOf("fade").forGetter(FxParticles.FxOptions::fade),
               Codec.FLOAT.fieldOf("size").forGetter(FxParticles.FxOptions::size),
               Codec.INT.fieldOf("life").forGetter(FxParticles.FxOptions::life),
               Codec.FLOAT.fieldOf("gravity").forGetter(FxParticles.FxOptions::gravity)
            )
            .apply(i, FxParticles.FxOptions::new)
      );
      public static final StreamCodec<RegistryFriendlyByteBuf, FxParticles.FxOptions> STREAM_CODEC = StreamCodec.of(
         (buf, o) -> {
            buf.writeByte(o.style);
            buf.writeInt(o.color);
            buf.writeInt(o.fade);
            buf.writeFloat(o.size);
            buf.writeVarInt(o.life);
            buf.writeFloat(o.gravity);
         },
         buf -> new FxParticles.FxOptions(buf.readByte(), buf.readInt(), buf.readInt(), buf.readFloat(), buf.readVarInt(), buf.readFloat())
      );

      public ParticleType<FxParticles.FxOptions> getType() {
         return FxParticles.FX;
      }
   }
}
