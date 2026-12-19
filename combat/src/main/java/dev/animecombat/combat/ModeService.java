package dev.animecombat.combat;

import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.quest.RewardSink;
import dev.animecombat.core.resource.CoreResources;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Optional;

public final class ModeService {
   private final ProgressionEngine progression;
   private final CombatGate gate;

   public ModeService(ProgressionEngine progression, CombatGate gate) {
      this.progression = progression;
      this.gate = gate;
   }

   public ModeService.Change advance(CharacterSlot slot, CombatSession session, long now, RewardSink sink) {
      return this.advance(slot, session, now, sink, false);
   }

   /** Enters the next stage of the equipped power's modes, or (race = true) of the slot's race transformation line. */
   public ModeService.Change advance(CharacterSlot slot, CombatSession session, long now, RewardSink sink, boolean race) {
      GateResult g = this.gate.checkModeAdvance(slot, session, now, race);
      if (!g.allowed()) {
         return new ModeService.Change(g, Optional.empty(), g.feedback());
      } else {
         ModeStageDef next = this.gate.nextModeStage(slot, session, race).orElseThrow();
         StatBlock eff = this.gate.effective(slot, session);
         this.progression.resources().spend(slot, ResourceCosts.of(CoreResources.MODE, next.entryCost()), eff);
         session.markSpent(CoreResources.MODE, now);
         session.setMode(new ModeState(next.powerId(), next.stage(), now));
         List<Feedback> fb = new ArrayList<>();
         fb.add(Feedback.success("animecombat.feedback.mode.entered", new Object[]{next.type(), next.id(), next.stage()}));
         fb.addAll(this.progression.postQuestEvent(slot, QuestEvent.of(ObjectiveTypes.ENTER_MODE, next.id().toString()), sink));
         return new ModeService.Change(g, Optional.of(next), fb);
      }
   }

   public Optional<ModeService.Ended> end(CombatSession session, long now, ModeService.EndReason reason) {
      Optional<ModeState> state = session.mode();
      if (state.isEmpty()) {
         return Optional.empty();
      } else {
         session.setMode(null);
         session.markSpent(CoreResources.MODE, now);
         List<Feedback> fb = new ArrayList<>();
         if (reason == ModeService.EndReason.EXHAUSTED) {
            long lockout = this.progression.registry().balance().modeLockoutTicks();
            session.setModeLockoutUntil(now + lockout);
            fb.add(
               Feedback.warning("animecombat.feedback.mode.exhausted", new Object[]{state.get().power(), String.format(Locale.ROOT, "%.1f", lockout / 20.0)})
            );
         } else {
            fb.add(Feedback.info("animecombat.feedback.mode.ended", new Object[]{state.get().power()}));
         }

         return Optional.of(new ModeService.Ended(state.get(), reason, fb));
      }
   }

   public Optional<ModeService.Ended> tick(CharacterSlot slot, CombatSession session, long now, int ticks) {
      ModeState state = session.mode().orElse(null);
      if (state == null) {
         return Optional.empty();
      } else {
         PowerDef power = (PowerDef)this.progression.registry().power(state.power()).orElse(null);
         ModeStageDef stage = power == null ? null : (ModeStageDef)power.modeStage(state.stage()).orElse(null);
         boolean stillValid = stage != null && this.gate.modePowerValid(slot, power.id()) && slot.isUnlocked(stage.target());
         if (!stillValid) {
            return this.end(session, now, ModeService.EndReason.INVALID);
         } else {
            StatBlock eff = this.gate.effective(slot, session);
            double left = this.progression.resources().add(slot, CoreResources.MODE, -stage.drainPerSecond() * ticks / 20.0, eff);
            return left <= 1.0E-9 ? this.end(session, now, ModeService.EndReason.EXHAUSTED) : Optional.empty();
         }
      }
   }

   public record Change(GateResult gate, Optional<ModeStageDef> entered, List<Feedback> feedback) {
      public boolean allowed() {
         return this.gate.allowed();
      }
   }

   public static enum EndReason {
      MANUAL,
      EXHAUSTED,
      INVALID;
   }

   public record Ended(ModeState state, ModeService.EndReason reason, List<Feedback> feedback) {
   }
}
