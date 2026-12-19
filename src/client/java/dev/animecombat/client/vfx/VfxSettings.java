package dev.animecombat.client.vfx;

import dev.animecombat.AnimeCombat;
import java.io.IOException;
import java.io.Reader;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.Properties;
import net.minecraft.client.Minecraft;

/**
 * Player comfort switches for the effects, saved to config/animecombat-vfx.properties and changed with /vfx.
 * Screen effects can be turned down or off (impact frames invert the screen), and camera shake can be scaled.
 */
public final class VfxSettings {
   public static enum Screen {
      FULL,
      REDUCED,
      OFF;
   }

   private static VfxSettings.Screen screen = VfxSettings.Screen.FULL;
   private static float shake = 1.0F;
   private static boolean poses = true;
   private static boolean loaded;

   private VfxSettings() {
   }

   public static VfxSettings.Screen screen() {
      load();
      return screen;
   }

   public static float shake() {
      load();
      return shake;
   }

   public static boolean poses() {
      load();
      return poses;
   }

   public static void setScreen(VfxSettings.Screen s) {
      load();
      screen = s;
      save();
   }

   public static void setShake(float s) {
      load();
      shake = Math.clamp(s, 0.0F, 2.0F);
      save();
   }

   public static void setPoses(boolean p) {
      load();
      poses = p;
      save();
   }

   private static Path file() {
      return Minecraft.getInstance().gameDirectory.toPath().resolve("config").resolve("animecombat-vfx.properties");
   }

   private static void load() {
      if (!loaded) {
         loaded = true;
         Path f = file();
         if (Files.isRegularFile(f)) {
            Properties p = new Properties();

            try (Reader r = Files.newBufferedReader(f)) {
               p.load(r);
               screen = VfxSettings.Screen.valueOf(p.getProperty("screen_effects", "full").toUpperCase(Locale.ROOT));
               shake = Math.clamp(Float.parseFloat(p.getProperty("camera_shake", "1.0")), 0.0F, 2.0F);
               poses = Boolean.parseBoolean(p.getProperty("cast_poses", "true"));
            } catch (IllegalArgumentException | IOException var6) {
               AnimeCombat.LOGGER.warn("Could not read {}: {}", f, var6.getMessage());
            }
         }
      }
   }

   private static void save() {
      Path f = file();
      Properties p = new Properties();
      p.setProperty("screen_effects", screen.name().toLowerCase(Locale.ROOT));
      p.setProperty("camera_shake", Float.toString(shake));
      p.setProperty("cast_poses", Boolean.toString(poses));

      try {
         Files.createDirectories(f.getParent());

         try (Writer w = Files.newBufferedWriter(f)) {
            p.store(w, "Anime Combat visual effects: screen_effects = full | reduced | off, camera_shake = 0.0 to 2.0, cast_poses = true | false");
         }
      } catch (IOException var6) {
         AnimeCombat.LOGGER.warn("Could not save {}: {}", f, var6.getMessage());
      }
   }
}
