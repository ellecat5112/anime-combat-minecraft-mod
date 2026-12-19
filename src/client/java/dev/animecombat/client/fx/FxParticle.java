package dev.animecombat.client.fx;

import dev.animecombat.fx.FxParticles;
import net.fabricmc.fabric.api.client.particle.v1.ParticleProviderRegistry;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.SingleQuadParticle;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.util.Mth;

/**
 * The VFX engine's particle: a full-bright soft sprite that pops in, shifts from its colour to its fade colour and
 * dies away. Glow and core shrink as they fade, sparks keep their speed and fall, smoke swells and stays lit by the world.
 */
public final class FxParticle extends SingleQuadParticle {
   private static final int FULL_BRIGHT = 15728880;
   private final int style;
   private final float baseSize;
   private final float r0;
   private final float g0;
   private final float b0;
   private final float r1;
   private final float g1;
   private final float b1;
   private final float spin;

   private FxParticle(ClientLevel level, double x, double y, double z, double vx, double vy, double vz, FxParticles.FxOptions o, SpriteSet sprites) {
      super(level, x, y, z, sprites.get(Math.clamp(o.style(), 0, 3), 3));
      this.style = o.style();
      this.xd = vx;
      this.yd = vy;
      this.zd = vz;
      this.baseSize = Math.max(0.01F, o.size()) * 0.5F;
      this.quadSize = this.baseSize;
      this.lifetime = Math.max(1, o.life() > 0 ? o.life() : 8);
      this.gravity = o.gravity() / 0.04F;
      this.hasPhysics = this.style == FxParticles.SPARK;
      this.friction = switch (this.style) {
         case FxParticles.SPARK -> 0.9F;
         case FxParticles.SMOKE -> 0.88F;
         default -> 0.86F;
      };
      this.r0 = (o.color() >> 16 & 0xFF) / 255.0F;
      this.g0 = (o.color() >> 8 & 0xFF) / 255.0F;
      this.b0 = (o.color() & 0xFF) / 255.0F;
      int fade = o.fade() == 0 ? o.color() : o.fade();
      this.r1 = (fade >> 16 & 0xFF) / 255.0F;
      this.g1 = (fade >> 8 & 0xFF) / 255.0F;
      this.b1 = (fade & 0xFF) / 255.0F;
      this.spin = (this.random.nextFloat() - 0.5F) * (this.style == FxParticles.SMOKE ? 0.08F : 0.3F);
      this.roll = this.random.nextFloat() * (float) (Math.PI * 2);
      this.oRoll = this.roll;
      this.setColor(this.r0, this.g0, this.b0);
      this.setAlpha(this.style == FxParticles.SMOKE ? 0.55F : 0.95F);
   }

   public static void register() {
      ParticleProviderRegistry.getInstance()
         .register(FxParticles.FX, sprites -> (o, level, x, y, z, vx, vy, vz, random) -> new FxParticle(level, x, y, z, vx, vy, vz, o, sprites));
   }

   @Override
   public void tick() {
      super.tick();
      float t = Math.min(1.0F, (float)this.age / this.lifetime);
      this.setColor(Mth.lerp(t, this.r0, this.r1), Mth.lerp(t, this.g0, this.g1), Mth.lerp(t, this.b0, this.b1));
      this.oRoll = this.roll;
      this.roll = this.roll + this.spin;
      float pop = Math.min(1.0F, (this.age + 1) / 2.0F);
      switch (this.style) {
         case FxParticles.SMOKE:
            this.quadSize = this.baseSize * (0.6F + 1.2F * t) * pop;
            this.setAlpha(0.55F * (1.0F - t) * (1.0F - t));
            this.yd += 0.002;
            break;
         case FxParticles.SPARK:
            this.quadSize = this.baseSize * (1.0F - 0.7F * t);
            this.setAlpha(1.0F - t * t);
            break;
         case FxParticles.CORE:
            this.quadSize = this.baseSize * (1.0F - 0.6F * t) * (0.7F + 0.3F * pop);
            this.setAlpha(1.0F - t);
            break;
         default:
            this.quadSize = this.baseSize * (1.0F - 0.55F * t) * (0.6F + 0.4F * pop);
            this.setAlpha(0.95F * (float)Math.pow(1.0F - t, 1.3));
      }
   }

   @Override
   protected SingleQuadParticle.Layer getLayer() {
      return SingleQuadParticle.Layer.TRANSLUCENT;
   }

   @Override
   public int getLightCoords(float partialTick) {
      return this.style == FxParticles.SMOKE ? super.getLightCoords(partialTick) : FULL_BRIGHT;
   }
}
