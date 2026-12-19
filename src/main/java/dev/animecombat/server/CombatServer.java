package dev.animecombat.server;

import dev.animecombat.bridge.ContentAccess;
import dev.animecombat.combat.CombatEngine;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.data.ContentLoader;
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

   public record Content(RawContent raw, String clientJson, CombatEngine engine) {
      Content(RawContent raw, ContentRegistry registry) {
         this(raw, ContentLoader.toJson(raw), new CombatEngine(new ProgressionEngine(registry, SlotRules.DEFAULT)));
      }
   }
}
