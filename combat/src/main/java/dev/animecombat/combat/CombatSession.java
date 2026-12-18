package dev.animecombat.combat;

import dev.animecombat.core.id.ContentId;
import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

public final class CombatSession {
   private boolean combatMode;
   private final Map<ContentId, Long> readyAt = new HashMap<>();
   private final ComboTracker combo = new ComboTracker();
   private ModeState mode;
   private long modeLockoutUntil;
   private final Map<ContentId, Long> lastSpent = new HashMap<>();
   private long dashReadyAt;
   private int airJumpsUsed;
   private int airDashesUsed;

   public boolean combatMode() {
      return this.combatMode;
   }

   public void setCombatMode(boolean on) {
      this.combatMode = on;
      if (!on) {
         this.combo.reset();
         this.mode = null;
      }
   }

   public boolean toggleCombatMode() {
      this.setCombatMode(!this.combatMode);
      return this.combatMode;
   }

   public long cooldownRemaining(ContentId ability, long now) {
      Long t = this.readyAt.get(ability);
      return t == null ? 0L : Math.max(0L, t - now);
   }

   public void startCooldown(ContentId ability, long now, int ticks) {
      if (ticks > 0) {
         this.readyAt.put(ability, now + ticks);
      }
   }

   public Map<ContentId, Long> cooldownsView() {
      return Collections.unmodifiableMap(this.readyAt);
   }

   public ComboTracker combo() {
      return this.combo;
   }

   public Optional<ModeState> mode() {
      return Optional.ofNullable(this.mode);
   }

   void setMode(ModeState mode) {
      this.mode = mode;
   }

   public long modeLockoutRemaining(long now) {
      return Math.max(0L, this.modeLockoutUntil - now);
   }

   void setModeLockoutUntil(long tick) {
      this.modeLockoutUntil = tick;
   }

   public int modeStage(ContentId power) {
      return this.mode != null && this.mode.power().equals(power) ? this.mode.stage() : 0;
   }

   public long lastSpent(ContentId resource) {
      return this.lastSpent.getOrDefault(resource, -4611686018427387904L);
   }

   void markSpent(ContentId resource, long now) {
      this.lastSpent.put(resource, now);
   }

   public long dashCooldownRemaining(long now) {
      return Math.max(0L, this.dashReadyAt - now);
   }

   void setDashReadyAt(long tick) {
      this.dashReadyAt = tick;
   }

   public int airJumpsUsed() {
      return this.airJumpsUsed;
   }

   public int airDashesUsed() {
      return this.airDashesUsed;
   }

   void useAirJump() {
      this.airJumpsUsed++;
   }

   void useAirDash() {
      this.airDashesUsed++;
   }

   public void landed() {
      this.airJumpsUsed = 0;
      this.airDashesUsed = 0;
   }

   public void clear() {
      this.combatMode = false;
      this.readyAt.clear();
      this.combo.reset();
      this.mode = null;
      this.modeLockoutUntil = 0L;
      this.lastSpent.clear();
      this.dashReadyAt = 0L;
      this.landed();
   }
}
