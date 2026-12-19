import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.vfx.V3;
import dev.animecombat.vfx.VfxColor;
import dev.animecombat.vfx.VfxDef;
import dev.animecombat.vfx.VfxEmitter;
import dev.animecombat.vfx.VfxParser;
import dev.animecombat.vfx.VfxPart;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;
import javax.imageio.ImageIO;

/**
 * Offline preview of a VFX file: renders "before" (the old dust-particle renderer, re-created here) next to
 * "after" (the real {@link VfxEmitter} the game uses, with the new particle behaviour and screen effects).
 *
 * <pre>
 * java -cp vfx.jar:core.jar:gson.jar tools/vfx/preview/VfxPreview.java before.json after.json outDir [title]
 * </pre>
 * Writes one PNG per game tick (20 per second) into outDir; tools/vfx/preview/gif.py turns them into a GIF.
 */
public class VfxPreview {
   static final int W = 480;
   static final int H = 300;
   static V3 CAM = new V3(-10.5, 5.2, -5.0);
   static final V3 LOOK = new V3(0.0, 2.0, 5.0);
   static final V3 TARGET = new V3(0.0, 0.0, 8.0);

   public static void main(String[] args) throws Exception {
      VfxDef before = load(args[0]);
      VfxDef after = load(args[1]);
      File out = new File(args[2]);
      // pull the camera back far enough to see a whole domain from outside
      double reach = 0.0;

      for (VfxPart p : after.parts()) {
         if (p instanceof VfxPart.Dome d) {
            reach = Math.max(reach, d.radius());
         }
      }

      if (reach > 6.0) {
         CAM = LOOK.add(CAM.sub(LOOK).scale(reach * 1.9 / CAM.sub(LOOK).length()));
      }

      out.mkdirs();
      int ticks = Math.min(110, Math.max(before.totalTicks(), after.totalTicks()) + 18);
      Sim a = new Sim(true);
      Sim b = new Sim(false);
      a.start(before);
      b.start(after);

      for (int t = 0; t < ticks; t++) {
         a.tick();
         b.tick();
         BufferedImage img = new BufferedImage(W * 2 + 6, H, BufferedImage.TYPE_INT_RGB);
         paste(img, a.render(), 0);
         paste(img, b.render(), W + 6);
         ImageIO.write(img, "png", new File(out, String.format("f%03d.png", t)));
      }
   }

   static VfxDef load(String path) throws Exception {
      JsonObject o = JsonParser.parseString(Files.readString(Path.of(path))).getAsJsonObject();
      return VfxParser.parse(ContentId.of("preview", "x"), o);
   }

   static void paste(BufferedImage dst, float[][] rgb, int x0) {
      for (int y = 0; y < H; y++) {
         for (int x = 0; x < W; x++) {
            int i = y * W + x;
            int r = clamp(rgb[0][i]);
            int g = clamp(rgb[1][i]);
            int b = clamp(rgb[2][i]);
            dst.setRGB(x0 + x, y, r << 16 | g << 8 | b);
         }
      }
   }

   static int clamp(float v) {
      return Math.max(0, Math.min(255, Math.round(v * 255.0F)));
   }

   enum Look {
      GLOW,
      CORE,
      SPARK,
      SMOKE,
      DEBRIS,
      DUST,
      VANILLA;
   }

   static final class P {
      Look look;
      double x, y, z, vx, vy, vz;
      int color, fade, life, age;
      float size, gravity, friction;
   }

   static final class ScreenOn {
      VfxPart.Screen.Effect effect;
      int duration, color, age;
      float intensity;
   }

   static final class Sim implements VfxEmitter.Sink {
      final boolean legacy;
      final List<P> ps = new ArrayList<>();
      final List<Object[]> instances = new ArrayList<>();
      final List<ScreenOn> screens = new ArrayList<>();
      int frame;

      Sim(boolean legacy) {
         this.legacy = legacy;
      }

      void start(VfxDef def) {
         long seed = 42;

         for (VfxPart p : def.parts()) {
            instances.add(new Object[]{p, -p.delayTicks(), new SplittableRandom(seed++), null});
         }
      }

      void tick() {
         frame++;
         // particles first, like the client: existing ones move, then this tick's spawns appear
         List<P> dead = new ArrayList<>();

         for (P p : ps) {
            if (++p.age >= p.life) {
               dead.add(p);
               continue;
            }

            p.vy -= p.gravity;
            p.x += p.vx;
            p.y += p.vy;
            p.z += p.vz;
            if ((p.look == Look.SPARK || p.look == Look.DEBRIS) && p.y < 0.02) {
               p.y = 0.02;
               p.vy = -p.vy * 0.3;
               p.vx *= 0.6;
               p.vz *= 0.6;
            }

            p.vx *= p.friction;
            p.vy *= p.friction;
            p.vz *= p.friction;
            if (p.look == Look.SMOKE) {
               p.vy += 0.002;
            }

            if (p.look == Look.DUST) {
               p.vy += 0.004;
            }
         }

         ps.removeAll(dead);
         screens.removeIf(s -> ++s.age >= s.duration);
         List<Object[]> done = new ArrayList<>();

         for (Object[] in : instances) {
            VfxPart part = (VfxPart)in[0];
            int age = (Integer)in[1];
            if (age >= 0) {
               boolean alive = legacy ? LegacyEmitter.emit(part, age, (SplittableRandom)in[2], this) : play(part, age, (SplittableRandom)in[2]);
               if (!alive) {
                  done.add(in);
               }
            }

            in[1] = age + 1;
         }

         instances.removeAll(done);
      }

      boolean play(VfxPart part, int age, SplittableRandom rnd) {
         if (part instanceof VfxPart.Screen s) {
            ScreenOn on = new ScreenOn();
            on.effect = s.effect();
            on.duration = Math.max(1, s.durationTicks());
            on.color = s.color();
            on.intensity = (float)Math.min(1.5, s.intensity());
            screens.add(on);
            return false;
         } else {
            VfxEmitter.Frame f = new VfxEmitter.Frame(anchor(part), new V3(0, 0, 1), TARGET.add(0, 1.0, 0), 1.0, 1.0);
            return VfxEmitter.emit(part, age, f, rnd, this);
         }
      }

      static V3 anchor(VfxPart p) {
         return p.anchor() == VfxPart.Anchor.TARGET ? TARGET : V3.ZERO;
      }

      @Override
      public void spawn(VfxEmitter.Kind kind, String vanilla, V3 pos, V3 vel, int color, int fade, float size, int life, float gravity) {
         P p = new P();
         p.x = pos.x();
         p.y = pos.y();
         p.z = pos.z();
         p.vx = vel.x();
         p.vy = vel.y();
         p.vz = vel.z();
         p.color = color;
         p.fade = fade == 0 ? color : fade;
         p.size = size;
         p.life = Math.max(1, life);
         p.gravity = gravity;
         switch (kind) {
            case GLOW -> { p.look = Look.GLOW; p.friction = 0.86F; }
            case CORE -> { p.look = Look.CORE; p.friction = 0.86F; }
            case SPARK -> { p.look = Look.SPARK; p.friction = 0.9F; }
            case SMOKE -> { p.look = Look.SMOKE; p.friction = 0.88F; }
            case DEBRIS -> { p.look = Look.DEBRIS; p.friction = 0.98F; p.color = 0xFF6B5A44; p.size = 0.16F; }
            case VANILLA -> vanilla(p, vanilla);
         }
         ps.add(p);
      }

      void vanilla(P p, String id) {
         p.look = Look.VANILLA;
         p.color = VfxColor.ofParticle(id);
         p.fade = p.color;
         p.size = 0.16F;
         p.life = 8 + (int)(Math.random() * 12);
         p.friction = 0.96F;
         if (VfxColor.isSmoky(id)) {
            p.size = 0.3F;
         }
      }

      /** Legacy dust: the old renderer drew everything with colour as flat, unlit dust squares. */
      void dust(V3 pos, V3 vel, int color, float scale) {
         P p = new P();
         p.look = Look.DUST;
         p.x = pos.x();
         p.y = pos.y();
         p.z = pos.z();
         p.vx = vel.x();
         p.vy = vel.y();
         p.vz = vel.z();
         p.color = color;
         p.fade = color;
         p.size = 0.13F * Math.min(4.0F, scale);
         p.life = (int)(8.0 / (Math.random() * 0.8 + 0.2));
         p.friction = 0.96F;
         ps.add(p);
      }

      float[][] render() {
         float[][] img = new float[3][W * H];
         background(img);
         // smoke, dust and debris are drawn normally; light is added on top
         for (P p : ps) {
            if (p.look == Look.SMOKE || p.look == Look.DEBRIS || p.look == Look.DUST || p.look == Look.VANILLA) {
               draw(img, p);
            }
         }

         for (P p : ps) {
            if (p.look == Look.GLOW || p.look == Look.CORE || p.look == Look.SPARK) {
               draw(img, p);
            }
         }

         for (ScreenOn s : screens) {
            screen(img, s);
         }

         label(img, legacy ? "BEFORE" : "AFTER");
         return img;
      }

      void draw(float[][] img, P p) {
         double[] s = project(p.x, p.y, p.z);
         if (s == null) {
            return;
         }

         float t = Math.min(1.0F, (float)p.age / p.life);
         float pop = Math.min(1.0F, (p.age + 1) / 2.0F);
         float size;
         float alpha;
         switch (p.look) {
            case SMOKE -> { size = p.size * 0.5F * (0.6F + 1.2F * t) * pop; alpha = 0.55F * (1 - t) * (1 - t); }
            case SPARK -> { size = p.size * 0.5F * (1 - 0.7F * t); alpha = 1 - t * t; }
            case CORE -> { size = p.size * 0.5F * (1 - 0.6F * t) * (0.7F + 0.3F * pop); alpha = 1 - t; }
            case GLOW -> { size = p.size * 0.5F * (1 - 0.55F * t) * (0.6F + 0.4F * pop); alpha = 0.95F * (float)Math.pow(1 - t, 1.3); }
            default -> { size = p.size; alpha = 1.0F; }
         }

         int c = VfxColor.lerp(p.color, p.fade, t);
         float r = (c >> 16 & 255) / 255.0F;
         float g = (c >> 8 & 255) / 255.0F;
         float b = (c & 255) / 255.0F;
         // a Minecraft particle quad spans 2 * quadSize blocks
         double px = Math.max(0.6, size * 2.0 * s[2]);
         int x0 = (int)Math.floor(s[0] - px);
         int x1 = (int)Math.ceil(s[0] + px);
         int y0 = (int)Math.floor(s[1] - px);
         int y1 = (int)Math.ceil(s[1] + px);
         boolean square = p.look == Look.DUST || p.look == Look.DEBRIS || p.look == Look.VANILLA;
         if (square) {
            px *= 0.5;
            x0 = (int)Math.round(s[0] - px);
            x1 = (int)Math.round(s[0] + px);
            y0 = (int)Math.round(s[1] - px);
            y1 = (int)Math.round(s[1] + px);
            if (x1 == x0) x1++;
            if (y1 == y0) y1++;
         }

         for (int y = Math.max(0, y0); y < Math.min(H, y1); y++) {
            for (int x = Math.max(0, x0); x < Math.min(W, x1); x++) {
               int i = y * W + x;
               if (square) {
                  float shade = p.look == Look.DUST ? 0.78F : 0.9F;
                  img[0][i] = r * shade;
                  img[1][i] = g * shade;
                  img[2][i] = b * shade;
                  continue;
               }

               double dx = (x + 0.5 - s[0]) / px;
               double dy = (y + 0.5 - s[1]) / px;
               double d2 = dx * dx + dy * dy;
               if (d2 >= 1.0) {
                  continue;
               }

               float k = switch (p.look) {
                  case CORE -> (float)(d2 < 0.12 ? 1.0 : Math.exp(-(Math.sqrt(d2) - 0.35) * (Math.sqrt(d2) - 0.35) * 14));
                  case SPARK -> (float)Math.max(Math.exp(-Math.abs(dx) * 9) * Math.exp(-Math.abs(dy) * 1.6), Math.max(Math.exp(-Math.abs(dy) * 9) * Math.exp(-Math.abs(dx) * 1.6), Math.exp(-d2 * 10)));
                  case SMOKE -> (float)(Math.exp(-d2 * 2.2) * 0.8);
                  default -> (float)Math.exp(-d2 * 3.2);
               };
               float a = alpha * k;
               if (p.look == Look.SMOKE) {
                  img[0][i] = img[0][i] * (1 - a) + r * 0.8F * a;
                  img[1][i] = img[1][i] * (1 - a) + g * 0.8F * a;
                  img[2][i] = img[2][i] * (1 - a) + b * 0.8F * a;
               } else {
                  // the game draws these as translucent full-bright sprites: blended over, not added
                  a = Math.min(1.0F, a);
                  img[0][i] = img[0][i] * (1 - a) + r * a;
                  img[1][i] = img[1][i] * (1 - a) + g * a;
                  img[2][i] = img[2][i] * (1 - a) + b * a;
               }
            }
         }
      }

      void screen(float[][] img, ScreenOn s) {
         float t = Math.min(1.0F, (float)s.age / s.duration);
         float env = Math.max(0.0F, Math.min(Math.min(1.0F, s.age / 4.0F), (s.duration - s.age) / 4.0F));
         switch (s.effect) {
            case FLASH -> fill(img, s.color == 0 ? 0xFFFFFF : s.color, 0.85F * s.intensity * (1 - t) * (1 - t));
            case TINT -> fill(img, s.color == 0 ? 0x400060 : s.color, 0.32F * s.intensity * env);
            case VIGNETTE -> vignette(img, 0.75F * s.intensity * Math.max(0.0F, Math.min(Math.min(1.0F, s.age / 5.0F), (s.duration - s.age) / 5.0F)));
            case LETTERBOX -> {
               int bar = (int)(H * 0.11F * Math.max(0.0F, Math.min(Math.min(1.0F, s.age / 6.0F), (s.duration - s.age) / 6.0F)));
               for (int y = 0; y < H; y++) {
                  if (y < bar || y >= H - bar) {
                     for (int x = 0; x < W; x++) {
                        int i = y * W + x;
                        img[0][i] = img[1][i] = img[2][i] = 0.0F;
                     }
                  }
               }
            }
            case SPEEDLINES -> lines(img, 0.55F * s.intensity * Math.max(0.0F, Math.min(Math.min(1.0F, s.age / 2.0F), (s.duration - s.age) / 2.0F)), s.age);
            case IMPACT -> {
               int phase = s.age % 3;
               if (phase == 0 || phase == 2 && s.intensity > 0.6F) {
                  for (int i = 0; i < W * H; i++) {
                     for (int c = 0; c < 3; c++) {
                        img[c][i] = Math.max(0.0F, 1.0F - Math.min(1.0F, img[c][i]));
                     }
                  }
               } else {
                  fill(img, 0, Math.min(0.9F, 0.75F * s.intensity));
                  lines(img, 0.9F, s.age * 7 + 3);
               }
            }
         }
      }

      void fill(float[][] img, int rgb, float a) {
         a = Math.min(1.0F, a);
         float r = (rgb >> 16 & 255) / 255.0F;
         float g = (rgb >> 8 & 255) / 255.0F;
         float b = (rgb & 255) / 255.0F;

         for (int i = 0; i < W * H; i++) {
            img[0][i] = img[0][i] * (1 - a) + r * a;
            img[1][i] = img[1][i] * (1 - a) + g * a;
            img[2][i] = img[2][i] * (1 - a) + b * a;
         }
      }

      void vignette(float[][] img, float alpha) {
         for (int y = 0; y < H; y++) {
            for (int x = 0; x < W; x++) {
               double ex = Math.max(0.0, 1.0 - Math.min(x, W - 1 - x) / (W / 5.0));
               double ey = Math.max(0.0, 1.0 - Math.min(y, H - 1 - y) / (H / 5.0));
               float a = (float)(alpha * Math.max(ex * ex, ey * ey));
               int i = y * W + x;

               for (int c = 0; c < 3; c++) {
                  img[c][i] *= 1 - Math.min(1.0F, a);
               }
            }
         }
      }

      void lines(float[][] img, float alpha, int seed) {
         SplittableRandom r = new SplittableRandom(seed * 31L + 17L);
         double cx = W / 2.0;
         double cy = H / 2.0;

         for (int n = 0; n < 56; n++) {
            double ang = r.nextDouble() * Math.PI * 2;
            double start = Math.min(W, H) * 0.28 * (0.8 + r.nextDouble() * 0.6);
            double thick = 0.5 + r.nextDouble() * 1.2;
            float a = alpha * (0.4F + 0.6F * (float)r.nextDouble());
            double ca = Math.cos(ang);
            double sa = Math.sin(ang);

            for (double d = start; d < W; d += 0.5) {
               for (double w = -thick; w <= thick; w += 0.5) {
                  int x = (int)(cx + ca * d - sa * w);
                  int y = (int)(cy + sa * d + ca * w);
                  if (x >= 0 && y >= 0 && x < W && y < H) {
                     int i = y * W + x;

                     for (int c = 0; c < 3; c++) {
                        img[c][i] = img[c][i] * (1 - a) + a;
                     }
                  }
               }
            }
         }
      }

      void background(float[][] img) {
         // daylight-ish scene: sky gradient and a checkered grass floor, so both light and dark energy read
         V3 f = LOOK.sub(CAM).normalize();
         V3 r = f.cross(V3.UP).normalize();
         V3 u = r.cross(f);
         double focal = W * 0.95;

         for (int y = 0; y < H; y++) {
            for (int x = 0; x < W; x++) {
               int i = y * W + x;
               V3 ray = f.scale(focal).add(r.scale(x + 0.5 - W / 2.0)).add(u.scale(H / 2.0 - y - 0.5)).normalize();
               if (ray.y() < -1.0E-4) {
                  double t = -CAM.y() / ray.y();
                  double gx = CAM.x() + ray.x() * t;
                  double gz = CAM.z() + ray.z() * t;
                  boolean check = ((int)Math.floor(gx) + (int)Math.floor(gz) & 1) == 0;
                  float fog = (float)Math.min(1.0, t / 60.0);
                  float k = check ? 1.0F : 0.9F;
                  img[0][i] = (0.30F * k) * (1 - fog) + 0.52F * fog;
                  img[1][i] = (0.42F * k) * (1 - fog) + 0.62F * fog;
                  img[2][i] = (0.24F * k) * (1 - fog) + 0.74F * fog;
               } else {
                  float k = (float)Math.min(1.0, ray.y() * 3.0);
                  img[0][i] = 0.55F - 0.25F * k;
                  img[1][i] = 0.66F - 0.22F * k;
                  img[2][i] = 0.80F - 0.12F * k;
               }
            }
         }

         figure(img, 0, 0, 0.85F, 0.78F, 0.7F);
         figure(img, TARGET.x(), TARGET.z(), 0.55F, 0.6F, 0.7F);
      }

      /** A blocky stand-in for a player: legs, body, arms, head. */
      void figure(float[][] img, double fx, double fz, float r, float g, float b) {
         box(img, fx - 0.25, 0, fz - 0.12, fx + 0.25, 0.75, fz + 0.12, r * 0.45F, g * 0.45F, b * 0.6F);
         box(img, fx - 0.25, 0.75, fz - 0.12, fx + 0.25, 1.5, fz + 0.12, r * 0.7F, g * 0.4F, b * 0.4F);
         box(img, fx - 0.45, 0.8, fz - 0.12, fx - 0.25, 1.5, fz + 0.12, r * 0.8F, g * 0.7F, b * 0.6F);
         box(img, fx + 0.25, 0.8, fz - 0.12, fx + 0.45, 1.5, fz + 0.12, r * 0.8F, g * 0.7F, b * 0.6F);
         box(img, fx - 0.25, 1.5, fz - 0.25, fx + 0.25, 2.0, fz + 0.25, r * 0.95F, g * 0.8F, b * 0.7F);
      }

      void box(float[][] img, double x0, double y0, double z0, double x1, double y1, double z1, float r, float g, float b) {
         for (double y = y0; y <= y1; y += 0.03) {
            for (double x = x0; x <= x1; x += 0.03) {
               double[] s = project(x, y, z0);
               if (s != null) {
                  int px = (int)s[0];
                  int py = (int)s[1];
                  if (px >= 0 && py >= 0 && px < W && py < H) {
                     int i = py * W + px;
                     float shade = (float)(0.75 + 0.25 * (y - y0) / (y1 - y0));
                     img[0][i] = r * shade;
                     img[1][i] = g * shade;
                     img[2][i] = b * shade;
                  }
               }
            }
         }
      }

      void line3(float[][] img, double x0, double y0, double z0, double x1, double y1, double z1, float a) {
         double len = Math.sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0) + (z1 - z0) * (z1 - z0));

         for (double t = 0; t <= 1.0; t += 0.02 / len) {
            double[] s = project(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t);
            if (s != null) {
               int px = (int)s[0];
               int py = (int)s[1];
               if (px >= 0 && py >= 0 && px < W && py < H) {
                  int i = py * W + px;
                  img[0][i] += a * 0.6F;
                  img[1][i] += a * 0.7F;
                  img[2][i] += a;
               }
            }
         }
      }

      void label(float[][] img, String text) {
         // tiny 3x5 pixel font, scaled up
         String[] glyphs = {"B111110111101111", "E111100111100111", "F111100111100100", "O111101101101111", "R110101110101101", "A010101111101101", "T111010010010010"};
         int x = 10;

         for (char ch : text.toCharArray()) {
            String gph = null;

            for (String g : glyphs) {
               if (g.charAt(0) == ch) {
                  gph = g.substring(1);
               }
            }

            if (gph != null) {
               for (int gy = 0; gy < 5; gy++) {
                  for (int gx = 0; gx < 3; gx++) {
                     if (gph.charAt(gy * 3 + gx) == '1') {
                        for (int yy = 0; yy < 3; yy++) {
                           for (int xx = 0; xx < 3; xx++) {
                              int i = (10 + gy * 3 + yy) * W + x + gx * 3 + xx;
                              img[0][i] = img[1][i] = img[2][i] = 1.0F;
                           }
                        }
                     }
                  }
               }
            }

            x += 13;
         }
      }
   }

   static double[] project(double x, double y, double z) {
      V3 f = LOOK.sub(CAM).normalize();
      V3 r = f.cross(V3.UP).normalize();
      V3 u = r.cross(f);
      V3 d = new V3(x, y, z).sub(CAM);
      double depth = d.dot(f);
      if (depth < 0.3) {
         return null;
      } else {
         double focal = W * 0.95;
         double k = focal / depth;
         return new double[]{W / 2.0 + d.dot(r) * k, H / 2.0 - d.dot(u) * k, k};
      }
   }

   /** The pre-overhaul renderer, kept here only for the "before" panel. */
   static final class LegacyEmitter {
      static boolean emit(VfxPart part, int age, SplittableRandom rnd, Sim sim) {
         V3 anchor = Sim.anchor(part);
         V3 dir = new V3(0, 0, 1);
         switch (part) {
            case VfxPart.Slash s -> {
               V3 center = anchor.add(V3.of(s.offset()));
               V3 right = dir.cross(V3.UP).normalize();
               V3 localUp = right.cross(dir).normalize();
               double roll = Math.toRadians(s.rollDegrees());
               V3 r = right.scale(Math.cos(roll)).add(localUp.scale(Math.sin(roll)));
               int perTick = Math.max(1, (int)Math.ceil((double)s.segments() / s.durationTicks()));
               double arc = Math.toRadians(s.arcDegrees());

               for (int i = 0; i < perTick; i++) {
                  double t = (double)(age * perTick + i) / Math.max(1, s.segments() - 1);
                  if (t > 1.0) break;
                  double a = -arc / 2.0 + arc * t;
                  double taper = Math.sin(Math.PI * t);
                  V3 radial = dir.scale(Math.cos(a)).add(r.scale(Math.sin(a)));
                  V3 p = center.add(radial.scale(s.radius()));
                  V3 jitter = unit(rnd).scale(s.thickness() * taper);
                  if (s.glowColor() != 0) out(sim, s.particle(), s.glowColor(), p.add(radial.scale(s.thickness() * 1.5 * taper)).add(jitter), V3.ZERO, 1.6F + (float)taper);
                  out(sim, s.particle(), s.color(), p.add(jitter), V3.ZERO, 0.8F + (float)taper);
                  if (s.edgeColor() != 0) out(sim, s.particle(), s.edgeColor(), p.sub(radial.scale(s.thickness() * 1.2 * taper)), V3.ZERO, 0.5F);
               }

               return age + 1 < s.durationTicks();
            }
            case VfxPart.Ring rg -> {
               V3 center = anchor.add(V3.of(rg.offset()));
               double t = rg.durationTicks() <= 1 ? 1.0 : (double)age / (rg.durationTicks() - 1);
               double radius = rg.startRadius() + (rg.endRadius() - rg.startRadius()) * t;
               V3 side = new V3(-1, 0, 0);
               double tilt = Math.toRadians(rg.tiltDegrees());
               V3 axisB = dir.scale(Math.cos(tilt)).add(0.0, Math.sin(tilt), 0.0);
               int segments = Math.max(4, rg.segments());

               for (int i = 0; i < segments; i++) {
                  double a = Math.PI * 2 * i / segments;
                  out(sim, rg.particle(), rg.color(), center.add(side.scale(Math.cos(a) * radius)).add(axisB.scale(Math.sin(a) * radius)), V3.ZERO, (float)(1.4 - 0.8 * t));
               }

               return age + 1 < rg.durationTicks();
            }
            case VfxPart.Projectile p -> {
               V3 start = anchor.add(V3.of(p.offset()));
               V3 to = TARGET.add(0, 1.0, 0);
               V3 d = to.sub(start).normalize();
               int life = Math.min(p.lifetimeTicks(), (int)Math.ceil(to.distance(start) / Math.max(0.05, p.speed())));
               V3 pos = start.add(d.scale(p.speed() * age)).add(0.0, -0.5 * p.gravity() * age * age, 0.0);
               out(sim, p.headParticle(), p.color(), pos, V3.ZERO, 1.0F);

               for (int i = 0; i < p.trailDensity(); i++) {
                  out(sim, p.trailParticle(), 0, pos.sub(d.scale(p.speed() * i / Math.max(1, p.trailDensity()))).add(unit(rnd).scale(p.size() * 0.3)), V3.ZERO, 1.0F);
               }

               return age + 1 < life;
            }
            case VfxPart.Aura a -> {
               for (int i = 0; i < a.density(); i++) {
                  double ang = rnd.nextDouble() * Math.PI * 2;
                  out(sim, a.particle(), a.color(), anchor.add(Math.cos(ang) * a.radius(), rnd.nextDouble() * a.height(), Math.sin(ang) * a.radius()), new V3(0, 0.02, 0), 1.0F);
               }

               return age + 1 < a.durationTicks();
            }
            case VfxPart.Burst b -> {
               V3 at = anchor.add(V3.of(b.offset()));

               for (int i = 0; i < b.count(); i++) {
                  out(sim, b.particle(), b.color(), at.add(unit(rnd).scale(b.spread() * rnd.nextDouble())), unit(rnd).scale(b.speed()), 1.0F);
               }

               return false;
            }
            default -> {
               return false;
            }
         }
      }

      static void out(Sim sim, String particle, int color, V3 pos, V3 vel, float scale) {
         if (color != 0) {
            sim.dust(pos, vel, color, scale);
         } else {
            sim.spawn(VfxEmitter.Kind.VANILLA, particle, pos, vel, 0, 0, 1.0F, 0, 0.0F);
         }
      }

      static V3 unit(SplittableRandom r) {
         double z = r.nextDouble() * 2.0 - 1.0;
         double a = r.nextDouble() * Math.PI * 2.0;
         double s = Math.sqrt(1.0 - z * z);
         return new V3(s * Math.cos(a), z, s * Math.sin(a));
      }
   }
}
