package dev.animecombat.server;

import dev.animecombat.bridge.ContentAccess;
import dev.animecombat.combat.CombatEngine;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.data.ContentLoader;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.OutputStreamWriter;
import java.io.UncheckedIOException;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.util.zip.GZIPOutputStream;
import dev.animecombat.core.data.ContentLoader.RawContent;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.SlotRules;
import net.minecraft.server.MinecraftServer;

public final class CombatServer {
   private static volatile CombatServer.Content content = new CombatServer.Content(new RawContent(), ContentRegistry.EMPTY);
   private static volatile CombatServer instance;
   private final MinecraftServer server;
   private final PlayerDataManager players;
   private final ServerActions actions;

   private CombatServer(MinecraftServer server) {
      this.server = server;
      this.players = new PlayerDataManager(server, new ProfileStore(server));
      this.actions = new ServerActions(this);
   }

   static void start(MinecraftServer server) {
      instance = new CombatServer(server);
   }

   static void stop() {
      if (instance != null) {
         instance.players.saveAll();
      }

      instance = null;
   }

   public static CombatServer get() {
      CombatServer s = instance;
      if (s == null) {
         throw new IllegalStateException("Anime Combat server state is not running");
      } else {
         return s;
      }
   }

   public static boolean running() {
      return instance != null;
   }

   public static CombatEngine engine() {
      return content.engine();
   }

   public static ProgressionEngine progression() {
      return content.engine().progression();
   }

   public static CombatServer.Content content() {
      return content;
   }

   static void setContent(RawContent raw, ContentRegistry registry) {
      content = new CombatServer.Content(raw, registry);
      Races.clearCache();
      ContentAccess.set(registry);
   }

   public MinecraftServer server() {
      return this.server;
   }

   public PlayerDataManager players() {
      return this.players;
   }

   public ServerActions actions() {
      return this.actions;
   }

   // Holds only the built registry and the gzipped sync payload. Keeping the raw JSON trees or the
   // 100+ MB JSON text alive here used gigabytes of heap once every pack was loaded.
   public record Content(byte[] clientSync, CombatEngine engine) {
      Content(RawContent raw, ContentRegistry registry) {
         this(gzipContent(raw), new CombatEngine(new ProgressionEngine(registry, SlotRules.DEFAULT)));
      }

      public ContentRegistry registry() {
         return this.engine.progression().registry();
      }

      private static byte[] gzipContent(RawContent raw) {
         ByteArrayOutputStream bytes = new ByteArrayOutputStream(1 << 20);

         try (Writer out = new OutputStreamWriter(new GZIPOutputStream(bytes, 1 << 16), StandardCharsets.UTF_8)) {
            ContentLoader.writeJson(raw, out);
         } catch (IOException var7) {
            throw new UncheckedIOException(var7);
         }

         return bytes.toByteArray();
      }
   }
}
