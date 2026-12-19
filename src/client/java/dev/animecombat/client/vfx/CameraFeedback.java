package dev.animecombat.client.vfx;

import net.minecraft.util.Mth;

/**
 * Camera feel for hits and big moves. Shake uses a trauma model (strength squared, layered noise, smooth decay)
 * so small hits tick and big ones rattle; FOV punches ride a spring so they overshoot and settle;
 * hitstop holds both for a few ticks on the frames that connect.
 */
public final class CameraFeedback {
   private static final float MAX_SHAKE_DEGREES = 4.5F;
   private static final float MAX_FOV_PUNCH = 0.3F;
   private static float trauma;
   private static int shakeTicks;
   private static float fov;
   private static float fovVelocity;
   private static int hitstop;
   private static long ticks;

   private CameraFeedback() {
   }

   public static void add(double intensity, int shakeDuration, double fovPunch, int hitstopTicks) {
      float scale = VfxSettings.shake();
      if (intensity > 0.0 && shakeDuration > 0 && scale > 0.0F) {
         float add = (float)Math.min(1.0, intensity * 0.7) * scale;
         trauma = Math.min(1.0F, trauma + add);
         shakeTicks = Math.max(shakeTicks, shakeDuration);
      }

      if (fovPunch != 0.0) {
         // a kick to the spring's velocity: it overshoots, swings back and settles
         fovVelocity = fovVelocity + (float)fovPunch * 0.9F;
      }

      hitstop = Math.max(hitstop, hitstopTicks);
   }

   static void tick() {
      ticks++;
      if (hitstop > 0) {
         hitstop--;
      } else {
         if (shakeTicks > 0) {
            // linear fall to zero over the remaining shake ticks; squared in rotationOffset, so it eases out
            trauma = Math.max(0.0F, trauma - trauma / shakeTicks);
            shakeTicks--;
         } else {
            trauma = 0.0F;
         }

         fovVelocity += -fov * 0.35F;
         fovVelocity *= 0.62F;
         fov = Math.clamp(fov + fovVelocity, -MAX_FOV_PUNCH, MAX_FOV_PUNCH);
         if (Math.abs(fov) < 5.0E-4F && Math.abs(fovVelocity) < 5.0E-4F) {
            fov = 0.0F;
            fovVelocity = 0.0F;
         }
      }
   }

   public static float[] rotationOffset(float partialTick) {
      if (trauma <= 0.0F) {
         return null;
      } else {
         float t = (float)ticks + partialTick;
         float amp = MAX_SHAKE_DEGREES * trauma * trauma;
         float yaw = amp * (0.6F * Mth.sin(t * 2.1F) + 0.3F * Mth.sin(t * 5.3F + 1.7F) + 0.1F * Mth.sin(t * 11.9F + 0.3F));
         float pitch = amp * 0.7F * (0.6F * Mth.cos(t * 2.7F + 0.5F) + 0.3F * Mth.sin(t * 6.1F + 2.2F) + 0.1F * Mth.cos(t * 13.1F));
         return new float[]{yaw, pitch};
      }
   }

   public static float fovMultiplier() {
      return 1.0F + fov;
   }

   public static boolean inHitstop() {
      return hitstop > 0;
   }

   static void clear() {
      trauma = 0.0F;
      shakeTicks = 0;
      fov = 0.0F;
      fovVelocity = 0.0F;
      hitstop = 0;
   }
}
