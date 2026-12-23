package dev.animecombat.server;

import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.Texts;
import dev.animecombat.combat.CombatEngine;
import dev.animecombat.combat.CombatSession;
import dev.animecombat.combat.ModeState;
import dev.animecombat.combat.CombatEngine.ResourceView;
import dev.animecombat.combat.CombatEngine.TickReport;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.save.ProfileCodec;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.PlayerProfile;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.network.Payloads;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.StringJoiner;
import java.util.UUID;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;

public final class PlayerDataManager {
   private static final int AUTOSAVE_TICKS = 6000;
   private static final int STATE_SYNC_TICKS = 2;
   private static final int HEALTH_CHECK_TICKS = 10;
   private static final int STRUCTURE_CHECK_TICKS = 40;
   private static final Identifier HEALTH_MODIFIER = AnimeCombat.id("hp_stat");
   private final MinecraftServer server;
   private final ProfileStore store;
   private final Map<UUID, PlayerDataManager.PlayerData> online = new HashMap<>();

   PlayerDataManager(MinecraftServer server, ProfileStore store) {
      this.server = server;
      this.store = store;
   }

   public PlayerDataManager.PlayerData get(ServerPlayer player) {
      return this.online.computeIfAbsent(player.getUUID(), this::load);
   }

   private PlayerDataManager.PlayerData load(UUID id) {
      ProgressionEngine engine = CombatServer.progression();
      PlayerProfile profile = this.store.load(id).orElseGet(() -> new PlayerProfile(id));
      engine.slots().ensureInitialized(profile);
      engine.loadout().revalidate(profile.active());
      return new PlayerDataManager.PlayerData(profile);
   }

   void onJoin(ServerPlayer player) {
      PlayerDataManager.PlayerData data = this.get(player);
      List<Feedback> questFb = CombatServer.engine().progression().quests().refreshStatObjectives(data.slot(), new ServerRewardSink(player));
      if (!questFb.isEmpty()) {
         tell(player, questFb);
         this.markDirty(player);
      }

      this.sendContent(player);
      this.sync(player);
      this.applyHealth(player, this.get(player));
      Races.joinHint(player, data.slot());
   }

   void onLeave(UUID id) {
      PlayerDataManager.PlayerData data = this.online.remove(id);
      if (data != null) {
         this.store.save(data.profile);
      }
   }

   public void resetSession(ServerPlayer player) {
      PlayerDataManager.PlayerData d = this.get(player);
      boolean hadMode = d.session.mode().isPresent();
      d.session.clear();
      if (hadMode) {
         VfxSender.sendAura(player, null);
      }

      d.appliedBonusHealth = Double.NaN;
      d.stateDirty = true;
   }

   public void restoreResource(ServerPlayer player, ContentId resource, double amount) {
      PlayerDataManager.PlayerData d = this.get(player);
      CombatEngine engine = CombatServer.engine();
      if (!engine.registry().resource(resource).isEmpty()) {
         engine.progression().resources().add(d.slot(), resource, amount, engine.effective(d.slot(), d.session));
         d.dirty = true;
         d.stateDirty = true;
      }
   }

   public void resetHealthCheck(ServerPlayer player) {
      this.get(player).appliedBonusHealth = Double.NaN;
   }

   void onRespawn(ServerPlayer player) {
      PlayerDataManager.PlayerData d = this.get(player);
      d.appliedBonusHealth = Double.NaN;
      this.applyHealth(player, d);
      this.sync(player);
   }

   void tick() {
      CombatEngine engine = CombatServer.engine();
      long now = this.server.getTickCount();

      for (ServerPlayer player : this.server.getPlayerList().getPlayers()) {
         PlayerDataManager.PlayerData data = this.online.get(player.getUUID());
         if (data != null) {
            if (player.onGround()) {
               data.session.landed();
            }

            Races.tick(player, data.slot(), data.session, now);
            TickReport report = engine.tick(data.slot(), data.session, now, 1);
            if (!report.feedback().isEmpty()) {
               data.dirty = true;
               tell(player, report.feedback());
               this.syncProfile(player);
            }

            if (report.modeEnded().isPresent()) {
               VfxSender.sendAura(player, null);
               data.appliedBonusHealth = Double.NaN;
            }

            if (report.resourcesChanged()) {
               data.dirty = true;
               data.stateDirty = true;
            }

            if (data.stateDirty && now % 2L == 0L) {
               this.sendState(player);
            }

            if (now % 10L == 0L || Double.isNaN(data.appliedBonusHealth)) {
               this.applyHealth(player, data);
            }

            if ((now + (player.getUUID().hashCode() & 65535)) % 40L == 0L) {
               ProgressionHooks.checkStructures(player);
            }
         }
      }

      if (now % 6000L == 0L) {
         this.saveDirty();
      }
   }

   void onContentReloaded() {
      ProgressionEngine engine = CombatServer.progression();

      for (ServerPlayer player : this.server.getPlayerList().getPlayers()) {
         PlayerDataManager.PlayerData data = this.get(player);
         this.resetSession(player);
         tell(player, engine.loadout().revalidate(data.slot()));
         this.sendContent(player);
         this.sync(player);
      }
   }

   public void markDirty(ServerPlayer player) {
      this.get(player).dirty = true;
   }

   public void saveAll() {
      this.online.values().forEach(d -> this.store.save(d.profile));
   }

   private void saveDirty() {
      this.online.values().stream().filter(d -> d.dirty).forEach(d -> {
         this.store.save(d.profile);
         d.dirty = false;
      });
   }

   void applyHealth(ServerPlayer player, PlayerDataManager.PlayerData data) {
      double bonus = CombatServer.engine().bonusHealth(data.slot(), data.session);
      if (bonus != data.appliedBonusHealth) {
         AttributeInstance maxHealth = player.getAttribute(Attributes.MAX_HEALTH);
         if (maxHealth != null) {
            if (bonus == 0.0) {
               maxHealth.removeModifier(HEALTH_MODIFIER);
            } else {
               maxHealth.addOrUpdateTransientModifier(new AttributeModifier(HEALTH_MODIFIER, bonus, Operation.ADD_VALUE));
            }

            data.appliedBonusHealth = bonus;
            if (player.getHealth() > player.getMaxHealth()) {
               player.setHealth(player.getMaxHealth());
            }
         }
      }
   }

   public void sendContent(ServerPlayer player) {
      if (ServerPlayNetworking.canSend(player, Payloads.ContentSync.TYPE)) {
         ServerPlayNetworking.send(player, new Payloads.ContentSync(CombatServer.content().clientSync()));
      }
   }

   public void sync(ServerPlayer player) {
      this.syncProfile(player);
      this.sendState(player);
   }

   public void syncProfile(ServerPlayer player) {
      if (ServerPlayNetworking.canSend(player, Payloads.ProfileSync.TYPE)) {
         ServerPlayNetworking.send(player, new Payloads.ProfileSync(ProfileCodec.encode(this.get(player).profile).toString()));
      }
   }

   public void sendState(ServerPlayer player) {
      PlayerDataManager.PlayerData data = this.get(player);
      data.stateDirty = false;
      if (ServerPlayNetworking.canSend(player, Payloads.CombatState.TYPE)) {
         CombatEngine engine = CombatServer.engine();
         long now = this.server.getTickCount();
         CombatSession s = data.session;
         List<Payloads.Bar> bars = new ArrayList<>();

         for (ResourceView v : engine.resourceViews(data.slot(), s)) {
            bars.add(new Payloads.Bar(v.id().toString(), (float)v.current(), (float)v.max(), v.color()));
         }

         StringJoiner cds = new StringJoiner(";");
         s.cooldownsView().forEach((id, readyAt) -> {
            long left = readyAt - now;
            if (left > 0L) {
               cds.add(id + "=" + left);
            }
         });
         ModeState mode = s.mode().orElse(null);
         int airJumpsLeft = Math.max(0, engine.movement().maxAirJumps(data.slot()) - s.airJumpsUsed());
         ServerPlayNetworking.send(
            player,
            new Payloads.CombatState(
               s.combatMode(),
               bars,
               mode == null ? "" : mode.power().toString(),
               mode == null ? 0 : mode.stage(),
               (int)Math.min(2147483647L, s.modeLockoutRemaining(now)),
               (int)Math.min(2147483647L, s.dashCooldownRemaining(now)),
               airJumpsLeft,
               cds.toString()
            )
         );
      }
   }

   public static void tell(ServerPlayer player, List<Feedback> feedback) {
      if (!feedback.isEmpty()) {
         ContentRegistry reg = CombatServer.engine().registry();
         player.sendOverlayMessage(Texts.feedback(feedback.getFirst(), reg));

         for (Feedback f : feedback) {
            player.sendSystemMessage(Texts.feedback(f, reg));
         }
      }
   }

   public static void hint(ServerPlayer player, List<Feedback> feedback) {
      if (!feedback.isEmpty()) {
         player.sendOverlayMessage(Texts.feedback(feedback.getFirst(), CombatServer.engine().registry()));
      }
   }

   static void logUnknown(String what, String value) {
      AnimeCombat.LOGGER.debug("Ignoring client request with unknown {} '{}'", what, value);
   }

   public static final class PlayerData {
      final PlayerProfile profile;
      final CombatSession session = new CombatSession();
      boolean dirty;
      boolean stateDirty = true;
      long guardUntil;
      double appliedBonusHealth = Double.NaN;

      PlayerData(PlayerProfile profile) {
         this.profile = profile;
      }

      public PlayerProfile profile() {
         return this.profile;
      }

      public CharacterSlot slot() {
         return this.profile.active();
      }

      public CombatSession session() {
         return this.session;
      }

      public boolean guarding(long now) {
         return now < this.guardUntil;
      }

      public void stateChanged() {
         this.stateDirty = true;
      }
   }
}
