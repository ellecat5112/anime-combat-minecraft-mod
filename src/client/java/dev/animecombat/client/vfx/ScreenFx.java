package dev.animecombat.client.vfx;

import dev.animecombat.vfx.VfxPart;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.SplittableRandom;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElement;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.GuiPipeline;

/**
 * Full-screen anime effects drawn under the HUD: white flashes, inverted impact frames, colour tints, vignettes,
 * radial speed lines and cinematic letterbox bars. {@link VfxSettings} can tone them down or switch them off.
 */
public final class ScreenFx implements HudElement {
   private static final int MAX_ACTIVE = 16;
   private static final List<ScreenFx.Active> ACTIVE = new ArrayList<>();

   public static void add(VfxPart.Screen.Effect effect, int duration, int color, double intensity) {
      VfxSettings.Screen mode = VfxSettings.screen();
      if (mode != VfxSettings.Screen.OFF && intensity > 0.01) {
         if (mode == VfxSettings.Screen.REDUCED) {
            // reduced: no inverted frames, and everything else at half strength
            if (effect == VfxPart.Screen.Effect.IMPACT) {
               effect = VfxPart.Screen.Effect.FLASH;
               intensity *= 0.35;
            } else {
               intensity *= 0.5;
            }
         }

         if (ACTIVE.size() >= MAX_ACTIVE) {
            ACTIVE.removeFirst();
         }

         ACTIVE.add(new ScreenFx.Active(effect, Math.max(1, duration), color, (float)Math.min(1.5, intensity)));
      }
   }

   static void tick() {
      Iterator<ScreenFx.Active> it = ACTIVE.iterator();

      while (it.hasNext()) {
         ScreenFx.Active a = it.next();
         if (++a.age >= a.duration) {
            it.remove();
         }
      }
   }

   static void clear() {
      ACTIVE.clear();
   }

   public void extractRenderState(GuiGraphicsExtractor g) {
      if (!ACTIVE.isEmpty()) {
         Minecraft mc = Minecraft.getInstance();
         float partial = mc.getDeltaTracker().getGameTimeDeltaPartialTick(false);
         int w = g.guiWidth();
         int h = g.guiHeight();

         for (ScreenFx.Active a : ACTIVE) {
            float t = Math.min(1.0F, (a.age + partial) / a.duration);
            switch (a.effect) {
               case FLASH:
                  fill(g, w, h, rgb(a.color, 0xFFFFFF), 0.85F * a.intensity * (1.0F - t) * (1.0F - t));
                  break;
               case TINT:
                  fill(g, w, h, rgb(a.color, 0x400060), 0.32F * a.intensity * envelope(a, partial, 4));
                  break;
               case VIGNETTE:
                  vignette(g, w, h, rgb(a.color, 0x000000), 0.75F * a.intensity * envelope(a, partial, 5));
                  break;
               case LETTERBOX:
                  letterbox(g, w, h, envelope(a, partial, 6));
                  break;
               case SPEEDLINES:
                  speedLines(g, w, h, rgb(a.color, 0xFFFFFF), 0.55F * a.intensity * envelope(a, partial, 2), a.age);
                  break;
               case IMPACT:
                  impact(g, w, h, a);
            }
         }
      }
   }

   /** The manga impact frame: an inverted frame, then a near-black frame slashed with white lines, then inverted again. */
   private static void impact(GuiGraphicsExtractor g, int w, int h, ScreenFx.Active a) {
      int phase = a.age % 3;
      if (phase == 0 || phase == 2 && a.intensity > 0.6F) {
         g.fill(GuiPipeline.INVERT, 0, 0, w, h, 0xFFFFFFFF);
      } else {
         fill(g, w, h, 0x000000, Math.min(0.9F, 0.75F * a.intensity));
         speedLines(g, w, h, rgb(a.color, 0xFFFFFF), 0.9F, a.age * 7 + 3);
      }
   }

   private static void speedLines(GuiGraphicsExtractor g, int w, int h, int rgb, float alpha, int seed) {
      if (!(alpha <= 0.01F)) {
         SplittableRandom r = new SplittableRandom(seed * 31L + 17L);
         float cx = w / 2.0F;
         float cy = h / 2.0F;
         float reach = (float)Math.hypot(w, h) * 0.6F;
         float inner = Math.min(w, h) * 0.28F;
         int lines = 56;

         for (int i = 0; i < lines; i++) {
            float ang = (float)(r.nextDouble() * Math.PI * 2.0);
            float start = inner * (0.8F + (float)r.nextDouble() * 0.6F);
            float thick = 0.5F + (float)r.nextDouble() * 1.6F;
            int a = (int)(255.0F * alpha * (0.4F + 0.6F * (float)r.nextDouble()));
            g.pose().pushMatrix();
            g.pose().translate(cx, cy);
            g.pose().rotate(ang);
            g.fill((int)start, (int)(-thick), (int)reach, (int)Math.max(1.0F, thick), a << 24 | rgb);
            g.pose().popMatrix();
         }
      }
   }

   private static void vignette(GuiGraphicsExtractor g, int w, int h, int rgb, float alpha) {
      int bands = 10;
      int depthX = w / 5;
      int depthY = h / 5;

      for (int i = 0; i < bands; i++) {
         float k = 1.0F - (float)i / bands;
         int a = (int)(255.0F * alpha * k * k / 3.0F);
         if (a > 0) {
            int c = a << 24 | rgb;
            int dx = depthX * (i + 1) / bands;
            int dy = depthY * (i + 1) / bands;
            g.fill(0, 0, w, dy, c);
            g.fill(0, h - dy, w, h, c);
            g.fill(0, dy, dx, h - dy, c);
            g.fill(w - dx, dy, w, h - dy, c);
         }
      }
   }

   private static void letterbox(GuiGraphicsExtractor g, int w, int h, float k) {
      int bar = (int)(h * 0.11F * k);
      if (bar > 0) {
         g.fill(0, 0, w, bar, 0xF0000000);
         g.fill(0, h - bar, w, h, 0xF0000000);
      }
   }

   private static void fill(GuiGraphicsExtractor g, int w, int h, int rgb, float alpha) {
      int a = (int)(255.0F * Math.min(1.0F, alpha));
      if (a > 0) {
         g.fill(0, 0, w, h, a << 24 | rgb);
      }
   }

   /** Ease in over {@code edge} ticks, hold, ease out over the last {@code edge} ticks. */
   private static float envelope(ScreenFx.Active a, float partial, int edge) {
      float age = a.age + partial;
      float in = Math.min(1.0F, age / edge);
      float out = Math.min(1.0F, (a.duration - age) / edge);
      return Math.max(0.0F, Math.min(in, out));
   }

   private static int rgb(int color, int fallback) {
      return color == 0 ? fallback : color & 16777215;
   }

   private static final class Active {
      final VfxPart.Screen.Effect effect;
      final int duration;
      final int color;
      final float intensity;
      int age;

      Active(VfxPart.Screen.Effect effect, int duration, int color, float intensity) {
         this.effect = effect;
         this.duration = duration;
         this.color = color;
         this.intensity = intensity;
      }
   }
}
