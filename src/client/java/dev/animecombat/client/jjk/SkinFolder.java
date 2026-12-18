package dev.animecombat.client.jjk;

import com.mojang.blaze3d.platform.NativeImage;
import dev.animecombat.AnimeCombat;
import dev.animecombat.jjk.CharacterDef;
import dev.animecombat.jjk.JjkContent;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.Map.Entry;
import java.util.stream.Stream;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.ExternalTextureProvider;
import net.minecraft.client.renderer.texture.TextureResources;
import net.minecraft.resources.Identifier;

public final class SkinFolder {
   private static final Map<String, SkinFolder.Skin> SKINS = new HashMap<>();
   private static final List<String> PROBLEMS = new ArrayList<>();
   private static final Map<String, String> CREDITS = new TreeMap<>();
   private static String signature = "";
   private static int counter;
   private static int ticks;
   private static final Set<String> NOISE = Set.of(
      "skin",
      "skins",
      "minecraft",
      "mc",
      "jjk",
      "jujutsu",
      "kaisen",
      "planet",
      "planetminecraft",
      "pmc",
      "by",
      "hd",
      "new",
      "v",
      "version",
      "copy",
      "download",
      "final",
      "edit",
      "remake",
      "custom",
      "fma",
      "fullmetal",
      "alchemist",
      "brotherhood",
      "fmab"
   );

   private SkinFolder() {
   }

   public static Path dir() {
      return FabricLoader.getInstance().getGameDir().resolve("animecombat").resolve("skins");
   }

   private static Path credits() {
      return dir().resolve("credits.txt");
   }

   private static Path old() {
      return dir().resolve("old");
   }

   public static Map<String, CharacterDef> people() {
      Map<String, CharacterDef> out = new LinkedHashMap<>();
      JjkContent.characters()
         .values()
         .stream()
         .filter(CharacterDef::humanoid)
         .sorted(Comparator.comparing(CharacterDef::name))
         .forEach(c -> out.put(c.id(), c));
      return out;
   }

   public static Identifier texture(String id) {
      SkinFolder.Skin s = SKINS.get(id);
      return s == null ? null : s.texture();
   }

   public static SkinFolder.Skin skin(String id) {
      return SKINS.get(id);
   }

   public static List<String> problems() {
      return List.copyOf(PROBLEMS);
   }

   public static String credit(String id) {
      return CREDITS.getOrDefault(id, "");
   }

   public static void init() {
      try {
         Files.createDirectories(dir());
         writeReadme();
         if (!Files.exists(credits())) {
            writeCredits();
         }
      } catch (IOException var1) {
         AnimeCombat.LOGGER.warn("cannot create the skins folder {}: {}", dir(), var1.toString());
      }
   }

   public static void tick(Minecraft mc) {
      if (++ticks % 40 == 1) {
         String sig = scanSignature();
         if (!sig.equals(signature)) {
            signature = sig;
            reload(mc);
         }
      }
   }

   public static void refresh() {
      signature = "";
      ticks = 0;
   }

   private static String scanSignature() {
      StringBuilder sb = new StringBuilder();

      for (Path p : listPngs()) {
         try {
            sb.append(p.getFileName()).append(':').append(Files.getLastModifiedTime(p).toMillis()).append(':').append(Files.size(p)).append(';');
         } catch (IOException var5) {
            sb.append(p.getFileName()).append("?;");
         }
      }

      try {
         if (Files.exists(credits())) {
            sb.append("credits:").append(Files.getLastModifiedTime(credits()).toMillis());
         }
      } catch (IOException var4) {
      }

      return sb.toString();
   }

   private static List<Path> listPngs() {
      if (!Files.isDirectory(dir())) {
         return List.of();
      } else {
         try {
            List var1;
            try (Stream<Path> s = Files.list(dir())) {
               var1 = s.filter(p -> Files.isRegularFile(p) && p.getFileName().toString().toLowerCase(Locale.ROOT).endsWith(".png")).sorted().toList();
            }

            return var1;
         } catch (IOException var5) {
            return List.of();
         }
      }
   }

   private static void reload(Minecraft mc) {
      readCredits();
      Map<String, CharacterDef> people = people();
      PROBLEMS.clear();
      Map<String, SkinFolder.Skin> fresh = new HashMap<>();

      for (Path p : listPngs()) {
         String file = p.getFileName().toString();
         String stem = norm(file.substring(0, file.length() - 4));
         Boolean forced = null;

         for (String suf : new String[]{"_slim", "_alex"}) {
            if (stem.endsWith(suf)) {
               forced = true;
               stem = stem.substring(0, stem.length() - suf.length());
            }
         }

         for (String sufx : new String[]{"_classic", "_steve", "_wide"}) {
            if (stem.endsWith(sufx)) {
               forced = false;
               stem = stem.substring(0, stem.length() - sufx.length());
            }
         }

         String id = match(stem, people);
         if (id == null) {
            PROBLEMS.add(file + ": no single character matches this name - rename it to a character id or drop it on a character in the Skins screen");
         } else if (fresh.containsKey(id)) {
            PROBLEMS.add(file + ": " + people.get(id).name() + " already uses " + fresh.get(id).file().getFileName() + "; this one is ignored");
         } else {
            NativeImage img;
            try (InputStream in = Files.newInputStream(p)) {
               img = normalise(NativeImage.read(in));
            } catch (RuntimeException | IOException var15) {
               PROBLEMS.add(file + ": " + (var15.getMessage() == null ? "not a readable PNG" : var15.getMessage()));
               continue;
            }

            boolean slim = forced != null ? forced : detectSlim(img);
            Identifier tex = Identifier.fromNamespaceAndPath("jjk", "skins_live/" + id + "_" + ++counter);
            TextureResources res = TextureResources.from2dImage(tex::toString, img);
            mc.getTextureManager().registerProvider(tex, new ExternalTextureProvider(res));
            fresh.put(id, new SkinFolder.Skin(id, p, slim, tex, res));
         }
      }

      for (SkinFolder.Skin s : SKINS.values()) {
         mc.getTextureManager().release(s.texture());
         s.resources().close();
      }

      SKINS.clear();
      SKINS.putAll(fresh);
      if (!fresh.isEmpty() || !PROBLEMS.isEmpty()) {
         AnimeCombat.LOGGER.info("animecombat skins: {} custom skin(s) loaded from {}", fresh.size(), dir());
         fresh.values()
            .forEach(
               sx -> AnimeCombat.LOGGER
                  .info(
                     "  {} <- {}{}{}",
                     new Object[]{
                        sx.id(), sx.file().getFileName(), sx.slim() ? " (slim arms)" : "", credit(sx.id()).isEmpty() ? "" : " - skin by " + credit(sx.id())
                     }
                  )
            );
         PROBLEMS.forEach(m -> AnimeCombat.LOGGER.warn("  {}", m));
      }
   }

   private static NativeImage normalise(NativeImage img) {
      int w = img.getWidth();
      int h = img.getHeight();
      if (w == 64 && h == 32) {
         NativeImage out = new NativeImage(64, 64, true);
         out.copyFrom(img);
         img.close();
         out.fillRect(0, 32, 64, 32, 0);
         out.copyRect(4, 16, 16, 32, 4, 4, true, false);
         out.copyRect(8, 16, 16, 32, 4, 4, true, false);
         out.copyRect(0, 20, 24, 32, 4, 12, true, false);
         out.copyRect(4, 20, 16, 32, 4, 12, true, false);
         out.copyRect(8, 20, 8, 32, 4, 12, true, false);
         out.copyRect(12, 20, 16, 32, 4, 12, true, false);
         out.copyRect(44, 16, -8, 32, 4, 4, true, false);
         out.copyRect(48, 16, -8, 32, 4, 4, true, false);
         out.copyRect(40, 20, 0, 32, 4, 12, true, false);
         out.copyRect(44, 20, -8, 32, 4, 12, true, false);
         out.copyRect(48, 20, -16, 32, 4, 12, true, false);
         out.copyRect(52, 20, -8, 32, 4, 12, true, false);
         return out;
      } else if (w == h && w >= 64 && w % 64 == 0 && Integer.bitCount(w / 64) == 1) {
         return img;
      } else {
         img.close();
         throw new IllegalArgumentException("is " + w + "x" + h + "; a skin must be 64x64 (or 64x32, 128x128, 256x256 ...)");
      }
   }

   private static boolean detectSlim(NativeImage img) {
      int k = img.getWidth() / 64;

      for (int y = 20 * k; y < 32 * k; y++) {
         for (int x = 54 * k; x < 56 * k; x++) {
            if (img.getPixel(x, y) >>> 24 != 0) {
               return false;
            }
         }
      }

      return true;
   }

   static String norm(String s) {
      String n = s.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+", "_");
      return n.replaceAll("^_+|_+$", "");
   }

   public static String matchFile(String fileName) {
      String f = fileName.toLowerCase(Locale.ROOT).endsWith(".png") ? fileName.substring(0, fileName.length() - 4) : fileName;
      String stem = norm(f).replaceAll("_(slim|alex|classic|steve|wide)$", "");
      return match(stem, people());
   }

   static String match(String stem, Map<String, CharacterDef> people) {
      if (stem.isEmpty()) {
         return null;
      } else {
         for (CharacterDef c : people.values()) {
            if (c.id().equals(stem) || norm(c.name()).equals(stem)) {
               return c.id();
            }
         }

         Set<String> words = new HashSet<>();

         for (String w : stem.split("_")) {
            if (!NOISE.contains(w) && !w.matches("\\d+")) {
               words.add(w);
            }
         }

         if (words.isEmpty()) {
            return null;
         } else {
            String best = null;
            int bestLen = 0;
            boolean tie = false;

            for (CharacterDef cx : people.values()) {
               Set<String> idw = new HashSet<>(Arrays.asList(cx.id().split("_")));
               if (words.containsAll(idw)) {
                  if (idw.size() > bestLen) {
                     best = cx.id();
                     bestLen = idw.size();
                     tie = false;
                  } else if (idw.size() == bestLen) {
                     tie = true;
                  }
               }
            }

            if (best != null && !tie) {
               return best;
            } else {
               String only = null;

               for (CharacterDef cxx : people.values()) {
                  Set<String> all = new HashSet<>(Arrays.asList(cxx.id().split("_")));
                  all.addAll(Arrays.asList(norm(cxx.name()).split("_")));
                  if (all.containsAll(words)) {
                     if (only != null) {
                        return null;
                     }

                     only = cxx.id();
                  }
               }

               return only;
            }
         }
      }
   }

   public static String install(Path source, String id, Boolean slim) {
      try {
         Files.createDirectories(dir());
         Path target = dir().resolve(id + (slim == null ? "" : (slim ? "_slim" : "_classic")) + ".png");
         Path src = source.toAbsolutePath().normalize();
         boolean inFolder = dir().toAbsolutePath().normalize().equals(src.getParent());
         Path incoming = dir().resolve(".incoming.tmp");
         if (inFolder) {
            Files.move(src, incoming, StandardCopyOption.REPLACE_EXISTING);
         } else {
            Files.copy(src, incoming, StandardCopyOption.REPLACE_EXISTING);
         }

         retire(id);
         Files.move(incoming, target, StandardCopyOption.REPLACE_EXISTING);
         refresh();
         return null;
      } catch (IOException var7) {
         return var7.toString();
      }
   }

   public static String installAsNamed(Path source) {
      try {
         Files.createDirectories(dir());
         String id = matchFile(source.getFileName().toString());
         if (id != null && SKINS.containsKey(id) && !SKINS.get(id).file().getFileName().equals(source.getFileName())) {
            retire(id);
         }

         Files.copy(source, dir().resolve(source.getFileName().toString()), StandardCopyOption.REPLACE_EXISTING);
         refresh();
         return null;
      } catch (IOException var2) {
         return var2.toString();
      }
   }

   public static String remove(String id) {
      try {
         retire(id);
         refresh();
         return null;
      } catch (IOException var2) {
         return var2.toString();
      }
   }

   private static void retire(String id) throws IOException {
      SkinFolder.Skin s = SKINS.get(id);
      if (s != null && Files.exists(s.file())) {
         Files.createDirectories(old());
         String stamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss"));
         Files.move(s.file(), old().resolve(stamp + "_" + s.file().getFileName()), StandardCopyOption.REPLACE_EXISTING);
      }
   }

   public static void setCredit(String id, String text) {
      String t = text == null ? "" : text.strip().replace('\n', ' ');
      if (t.isEmpty()) {
         CREDITS.remove(id);
      } else {
         CREDITS.put(id, t);
      }

      try {
         writeCredits();
      } catch (IOException var4) {
         AnimeCombat.LOGGER.warn("cannot write {}: {}", credits(), var4.toString());
      }
   }

   private static void readCredits() {
      CREDITS.clear();
      if (Files.exists(credits())) {
         try {
            for (String line : Files.readAllLines(credits(), StandardCharsets.UTF_8)) {
               String l = line.strip();
               if (!l.isEmpty() && !l.startsWith("#")) {
                  int eq = l.indexOf(61);
                  if (eq > 0) {
                     String who = l.substring(eq + 1).strip();
                     if (!who.isEmpty()) {
                        CREDITS.put(norm(l.substring(0, eq)), who);
                     }
                  }
               }
            }
         } catch (IOException var5) {
            AnimeCombat.LOGGER.warn("cannot read {}: {}", credits(), var5.toString());
         }
      }
   }

   private static void writeCredits() throws IOException {
      StringBuilder sb = new StringBuilder();
      sb.append("# Skin credits: one line per character, character_id = creator - link\n");
      sb.append("# e.g.  satoru_gojo = SomeSkinArtist - https://www.planetminecraft.com/skin/...\n");
      sb.append("# The Skins screen (Combat menu > Skins, or /jjkskins) fills this in for you.\n\n");

      for (Entry<String, String> e : CREDITS.entrySet()) {
         sb.append(e.getKey()).append(" = ").append(e.getValue()).append('\n');
      }

      Files.writeString(credits(), sb.toString(), StandardCharsets.UTF_8);
   }

   private static void writeReadme() throws IOException {
      StringBuilder sb = new StringBuilder();
      sb.append(
         "CHARACTER SKINS - drag and drop\n===============================\n\nEasiest: in game, open the Skins screen (Combat menu > Skins button, or type /jjkskins),\nclick a character, then drag the skin PNG from your file manager onto the Minecraft window.\nIt shows up straight away.\n\nOr just put PNG files in this folder, named after the character:\n    satoru_gojo.png   or   Satoru Gojo.png   or   gojo.png\nChanges are picked up within two seconds while the game runs. Delete or move a file\nto get the built-in skin back. Replaced skins are kept in the old/ folder.\n\nSlim (Alex, 3-pixel) arms are detected automatically. To force it, end the name with\n_slim or _classic (satoru_gojo_slim.png). 64x64, HD (128x128, 256x256) and old 64x32\nskins all work.\n\nCredit the creators in credits.txt (the Skins screen has a box for it):\n    satoru_gojo = CreatorName - https://www.planetminecraft.com/skin/...\n\nCharacters (file name = id):\n"
      );

      for (CharacterDef c : people().values()) {
         sb.append("    ").append(String.format("%-28s", c.id())).append(c.name()).append('\n');
      }

      Files.writeString(dir().resolve("README.txt"), sb.toString(), StandardCharsets.UTF_8);
   }

   public record Skin(String id, Path file, boolean slim, Identifier texture, TextureResources resources) {
   }
}
