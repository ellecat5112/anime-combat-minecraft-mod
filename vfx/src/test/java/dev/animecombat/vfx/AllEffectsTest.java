package dev.animecombat.vfx;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonParser;
import dev.animecombat.core.id.ContentId;
import java.io.IOException;
import java.io.Reader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/** Every effect file in every pack parses, and every part plays to the end without errors or runaway particle counts. */
class AllEffectsTest {
   private static List<Path> files() throws IOException {
      Path root = Path.of(System.getProperty("animecombat.root", ".."));
      List<Path> out = new ArrayList<>();

      for (String side : List.of("src/client/resources/assets", "src/main/resources/assets")) {
         Path base = root.resolve(side);
         if (Files.isDirectory(base)) {
            try (Stream<Path> s = Files.walk(base)) {
               s.filter(p -> p.toString().replace('\\', '/').contains("/animecombat_vfx/") && p.toString().endsWith(".json")).forEach(out::add);
            }
         }
      }

      return out;
   }

   @Test
   void everyEffectParsesAndPlays() throws IOException {
      List<Path> files = files();
      assertTrue(files.size() > 1000, "expected the packs' effect files, found " + files.size());
      List<String> failures = new ArrayList<>();
      int[] spawned = new int[1];
      VfxEmitter.Sink sink = (kind, vanilla, pos, vel, color, fade, size, life, gravity) -> {
         if (!Double.isFinite(pos.x()) || !Double.isFinite(pos.y()) || !Double.isFinite(pos.z())) {
            throw new IllegalStateException("non-finite particle position");
         }

         spawned[0]++;
      };

      for (Path f : files) {
         try (Reader r = Files.newBufferedReader(f)) {
            VfxDef def = VfxParser.parse(ContentId.of("test", "x"), JsonParser.parseReader(r).getAsJsonObject());
            long seed = 1;

            for (VfxPart part : def.parts()) {
               int perPart = 0;
               VfxEmitter.Frame frame = new VfxEmitter.Frame(new V3(0, 64, 0), new V3(0, 0, 1), new V3(0, 65, 8), 1.0, 1.0);
               SplittableRandom rnd = new SplittableRandom(seed++);

               for (int age = 0; age < 400; age++) {
                  int before = spawned[0];
                  boolean alive = VfxEmitter.emit(part, age, frame, rnd, sink);
                  perPart += spawned[0] - before;
                  if (!alive) {
                     break;
                  }
               }

               if (perPart > 60000) {
                  failures.add(f + ": " + part.getClass().getSimpleName() + " spawns " + perPart + " particles");
               }
            }
         } catch (RuntimeException e) {
            failures.add(f + ": " + e);
         }
      }

      assertEquals(List.of(), failures.subList(0, Math.min(20, failures.size())), failures.size() + " effect files failed");
   }
}
