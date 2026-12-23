package dev.animecombat.client;

import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.ContentAccess;
import dev.animecombat.client.screen.PlayerMenuScreen;
import dev.animecombat.client.vfx.ModeAuras;
import dev.animecombat.combat.CombatEngine;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.data.ContentLoader;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.registry.ContentRegistry.BuildResult;
import dev.animecombat.core.save.ProfileCodec;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.PlayerProfile;
import dev.animecombat.core.slot.SlotRules;
import dev.animecombat.network.Payloads;
import dev.animecombat.server.CombatServer;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.zip.GZIPInputStream;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.Minecraft;

public final class ClientState {
   private static final Payloads.CombatState NO_STATE = new Payloads.CombatState(false, List.of(), "", 0, 0, 0, 0, "");
   private static CombatEngine engine = newEngine(ContentRegistry.EMPTY);
   private static PlayerProfile profile;
   private static Payloads.CombatState state = NO_STATE;
   private static final Map<ContentId, Integer> cooldowns = new HashMap<>();
   private static int modeLockout;
   private static int dashCooldown;

   private ClientState() {
   }

   private static CombatEngine newEngine(ContentRegistry registry) {
      return new CombatEngine(new ProgressionEngine(registry, SlotRules.DEFAULT));
   }

   public static CombatEngine engine() {
      return engine;
   }

   public static ProgressionEngine progression() {
      return engine.progression();
   }

   public static ContentRegistry registry() {
      return engine.registry();
   }

   public static Optional<PlayerProfile> profile() {
      return Optional.ofNullable(profile);
   }

   public static Optional<CharacterSlot> slot() {
      return profile().filter(p -> !p.isEmpty()).map(PlayerProfile::active);
   }

   public static boolean combatMode() {
      return state.combatMode();
   }

   public static List<Payloads.Bar> bars() {
      return state.bars();
   }

   public static int modeLockout() {
      return modeLockout;
   }

   public static int dashCooldown() {
      return dashCooldown;
   }

   public static int airJumpsLeft() {
      return state.airJumpsLeft();
   }

   public static Optional<Payloads.Bar> bar(ContentId resource) {
      String key = resource.toString();
      return state.bars().stream().filter(b -> b.id().equals(key)).findFirst();
   }

   public static Optional<ClientState.ActiveMode> mode() {
      return state.modeStage() <= 0 ? Optional.empty() : ContentId.tryParse(state.modePower()).map(p -> new ClientState.ActiveMode(p, state.modeStage()));
   }

   public static int cooldown(ContentId ability) {
      return cooldowns.getOrDefault(ability, 0);
   }

   static void onContent(byte[] gzipped) {
      try {
         ContentRegistry registry;
         if (Minecraft.getInstance().hasSingleplayerServer() && CombatServer.running()) {
            // Singleplayer: the integrated server runs in this JVM and already built the registry.
            // Parsing a second copy doubled the mod's heap use and ran 4 GB games out of memory.
            registry = CombatServer.content().registry();
         } else {
            try (Reader in = new InputStreamReader(new GZIPInputStream(new ByteArrayInputStream(gzipped), 1 << 16), StandardCharsets.UTF_8)) {
               registry = ContentLoader.load(ContentLoader.fromJson(in)).registry();
            }
         }

         engine = newEngine(registry);
         ContentAccess.set(registry);
      } catch (IOException | RuntimeException var2) {
         AnimeCombat.LOGGER.error("Could not apply synced content", var2);
      }

      refreshScreen();
   }

   static void onProfile(String json) {
      try {
         profile = ProfileCodec.decode(JsonParser.parseString(json).getAsJsonObject());
      } catch (RuntimeException var2) {
         AnimeCombat.LOGGER.error("Could not apply synced profile", var2);
      }

      refreshScreen();
   }

   static void onCombatState(Payloads.CombatState s) {
      state = s;
      modeLockout = s.modeLockout();
      dashCooldown = s.dashCooldown();
      cooldowns.clear();
      if (!s.cooldowns().isEmpty()) {
         for (String part : s.cooldowns().split(";")) {
            int eq = part.lastIndexOf(61);
            if (eq > 0) {
               try {
                  int ticks = Integer.parseInt(part.substring(eq + 1));
                  ContentId.tryParse(part.substring(0, eq)).ifPresent(id -> cooldowns.put(id, ticks));
               } catch (NumberFormatException var7) {
               }
            }
         }
      }
   }

   static void tick() {
      cooldowns.replaceAll((k, v) -> Math.max(0, v - 1));
      if (modeLockout > 0) {
         modeLockout--;
      }

      if (dashCooldown > 0) {
         dashCooldown--;
      }
   }

   static void reset() {
      engine = newEngine(ContentRegistry.EMPTY);
      profile = null;
      state = NO_STATE;
      cooldowns.clear();
      modeLockout = 0;
      dashCooldown = 0;
      ModeAuras.clear();
   }

   private static void refreshScreen() {
      if (Minecraft.getInstance().gui.screen() instanceof PlayerMenuScreen screen) {
         screen.refresh();
      }
   }

   public record ActiveMode(ContentId power, int stage) {
   }
}
