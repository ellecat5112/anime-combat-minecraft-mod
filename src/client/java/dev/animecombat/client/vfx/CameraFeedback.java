package dev.animecombat.client.vfx;

import net.minecraft.util.Mth;

public final class CameraFeedback {
   private static final float MAX_SHAKE = 3.0F;
   private static final float MAX_FOV_PUNCH = 0.3F;
   private static float shake;
   private static int shakeTicks;
   private static int shakeTotal = 1;
   private static float fovPunch;
   private static int hitstop;
   private static long ticks;

   private CameraFeedback() {
   }

   public static void add(double intensity, int shakeDuration, double fov, int hitstopTicks) {
      if (intensity > 0.0 && shakeDuration > 0) {
         shake = Math.min(3.0F, Math.max(shake, (float)intensity * 2.0F));
         shakeTicks = Math.max(shakeTicks, shakeDuration);
         shakeTotal = Math.max(1, shakeTicks);
      }

      if (fov != 0.0) {
         fovPunch = Math.clamp(fovPunch + (float)fov, -0.3F, 0.3F);
      }

      hitstop = Math.max(hitstop, hitstopTicks);
   }

   static void tick() {
      ticks++;
      if (hitstop > 0) {
         hitstop--;
      } else {
         if (shakeTicks > 0 && --shakeTicks == 0) {
            shake = 0.0F;
         }

         fovPunch *= 0.7F;
         if (Math.abs(fovPunch) < 0.001F) {
            fovPunch = 0.0F;
         }
      }
   }

   public static float[] rotationOffset(float partialTick) {
      if (!(shake <= 0.0F) && shakeTicks > 0) {
         float t = (float)ticks + partialTick;
         float fade = (float)shakeTicks / shakeTotal;
         float amp = shake * fade;
         return new float[]{amp * (Mth.sin(t * 2.7F) + 0.5F * Mth.sin(t * 6.1F)), amp * 0.6F * (Mth.cos(t * 3.3F) + 0.5F * Mth.sin(t * 7.7F))};
      } else {
         return null;
      }
   }

   public static float fovMultiplier() {
      return 1.0F + fovPunch;
   }

   static void clear() {
      shake = 0.0F;
      shakeTicks = 0;
      fovPunch = 0.0F;
      hitstop = 0;
   }
}
