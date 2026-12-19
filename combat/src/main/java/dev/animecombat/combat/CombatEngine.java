package dev.animecombat.combat;

import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.balance.DerivedStats.Mitigation;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.FightingStyleDef.ComboDef;
import dev.animecombat.core.content.FightingStyleDef.Input;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.gate.Denial.Unknown;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.quest.RewardSink;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.resource.ResourceDef;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Set;

public final class CombatEngine {
   private final ProgressionEngine progression;
   private final ContentRegistry registry;
   private final CombatGate gate;
   private final ModeService modes;
   private final ResourceRuntime resources;
   private final MovementRules movement;

   public CombatEngine(ProgressionEngine progression) {
      this.progression = progression;
      this.registry = progression.registry();
      this.gate = new CombatGate(progression);
      this.modes = new ModeService(progression, this.gate);
      this.resources = new ResourceRuntime(progression);
      this.movement = new MovementRules(progression, this.gate);
   }

   public ProgressionEngine progression() {
      return this.progression;
   }

   public ContentRegistry registry() {
      return this.registry;
   }

   public CombatGate gate() {
      return this.gate;
   }

   public ModeService modes() {
      return this.modes;
   }

   public ResourceRuntime resourceRuntime() {
      return this.resources;
   }

   public MovementRules movement() {
      return this.movement;
   }

   public StatBlock effective(CharacterSlot slot, CombatSession session) {
      return this.gate.effective(slot, session);
   }

   public CombatEngine.Activation activateAbility(CharacterSlot slot, CombatSession session, ContentId abilityId, long now, RewardSink sink) {
      GateResult g = this.gate.checkAbility(slot, session, abilityId, now);
      if (!g.allowed()) {
         return new CombatEngine.Activation(g, Optional.empty(), List.of());
      } else {
         AbilityDef a = (AbilityDef)this.registry.ability(abilityId).orElseThrow();
         if (!CostWaiver.waived(a)) {
            this.progression.resources().spend(slot, a.costs(), this.effective(slot, session));
            this.resources.markSpent(session, a.costs().amounts().keySet(), now);
         }

         session.startCooldown(abilityId, now, a.cooldownTicks());
         List<Feedback> fb = this.progression.postQuestEvent(slot, new QuestEvent(ObjectiveTypes.USE_ABILITY, abilityId.toString(), abilityAliases(a), 1), sink);
         return new CombatEngine.Activation(g, Optional.of(a), fb);
      }
   }

   private static Set<String> abilityAliases(AbilityDef a) {
      Set<String> aliases = new java.util.HashSet<>();
      aliases.add(a.powerId().toString());
      for (String tag : a.tags()) {
         aliases.add("#" + tag);
      }

      return aliases;
   }

   public CombatEngine.Activation activateBar(CharacterSlot slot, CombatSession session, int barIndex, long now, RewardSink sink) {
      Optional<ContentId> id = slot.loadout().abilityAt(barIndex);
      return id.isEmpty()
         ? new CombatEngine.Activation(
            new GateResult(List.of(new Unknown(ContentType.ABILITY, ContentId.of("animecombat", "empty_slot_" + (barIndex + 1))))), Optional.empty(), List.of()
         )
         : this.activateAbility(slot, session, id.get(), now, sink);
   }

   public ComboTracker.Step comboInput(CharacterSlot slot, CombatSession session, Input input, long now, RewardSink sink) {
      return this.comboInput(slot, session, input, now, sink, null);
   }

   public ComboTracker.Step comboInput(CharacterSlot slot, CombatSession session, Input input, long now, RewardSink sink, List<Feedback> questFeedback) {
      if (!session.combatMode()) {
         return ComboTracker.Step.NONE;
      } else {
         Optional<FightingStyleDef> style = slot.loadout().style().flatMap(this.registry::style);
         if (style.isEmpty()) {
            return ComboTracker.Step.NONE;
         } else {
            ContentId styleId = style.get().id();
            ComboTracker.Step step = session.combo().input(style.get(), input, now, c -> this.gate.checkCombo(slot, session, styleId, c.key()).allowed());
            if (step.finished()) {
               String comboKey = styleId + "/" + step.combo().<String>map(ComboDef::key).orElse("");
               List<Feedback> fb = this.progression.postQuestEvent(slot, new QuestEvent(ObjectiveTypes.COMPLETE_COMBO, styleId.toString(), Set.of(comboKey), 1), sink);
               if (questFeedback != null) {
                  questFeedback.addAll(fb);
               }
            }

            return step;
         }
      }
   }

   public ModeService.Change advanceMode(CharacterSlot slot, CombatSession session, long now, RewardSink sink) {
      return this.modes.advance(slot, session, now, sink);
   }

   public ModeService.Change transform(CharacterSlot slot, CombatSession session, long now, RewardSink sink) {
      return this.modes.advance(slot, session, now, sink, true);
   }

   public Optional<ModeService.Ended> exitMode(CombatSession session, long now) {
      return this.modes.end(session, now, ModeService.EndReason.MANUAL);
   }

   public MovementRules.Move dash(CharacterSlot slot, CombatSession session, long now, boolean airborne, RewardSink sink) {
      return this.dash(slot, session, now, airborne, sink, null);
   }

   public MovementRules.Move dash(CharacterSlot slot, CombatSession session, long now, boolean airborne, RewardSink sink, List<Feedback> questFeedback) {
      MovementRules.Move m = this.movement.dash(slot, session, now, airborne);
      if (m.allowed()) {
         this.comboInput(slot, session, Input.DASH, now, sink, questFeedback);
      }

      return m;
   }

   public MovementRules.Move doubleJump(CharacterSlot slot, CombatSession session, long now) {
      return this.movement.doubleJump(slot, session, now);
   }

   public Mitigation onHurt(CharacterSlot slot, CombatSession session, double damage, boolean isHit) {
      StatBlock eff = this.effective(slot, session);
      if (!isHit) {
         return new Mitigation(damage, damage, 0.0, 0.0);
      } else {
         this.resources.onHurt(slot, session, eff);
         return this.progression.derived().mitigate(damage, eff);
      }
   }

   public void onHitDealt(CharacterSlot slot, CombatSession session) {
      this.resources.onHitDealt(slot, session, this.effective(slot, session));
   }

   public double bonusHealth(CharacterSlot slot, CombatSession session) {
      return this.progression.derived().bonusHealth(this.effective(slot, session));
   }

   public CombatEngine.TickReport tick(CharacterSlot slot, CombatSession session, long now, int ticks) {
      List<Feedback> fb = new ArrayList<>(this.progression.tickBuffs(slot, ticks));
      Optional<ModeService.Ended> ended = this.modes.tick(slot, session, now, ticks);
      ended.ifPresent(e -> fb.addAll(e.feedback()));
      StatBlock eff = this.effective(slot, session);
      boolean changed = this.resources.regen(slot, session, now, ticks, eff) || ended.isPresent() || session.mode().isPresent();
      this.progression.resources().clampAll(slot, eff);
      return new CombatEngine.TickReport(fb, ended, changed);
   }

   public List<CombatEngine.ResourceView> resourceViews(CharacterSlot slot, CombatSession session) {
      StatBlock eff = this.effective(slot, session);
      List<CombatEngine.ResourceView> out = new ArrayList<>();

      for (ResourceDef r : this.registry.resources()) {
         out.add(new CombatEngine.ResourceView(r.id(), this.progression.resources().current(slot, r.id(), eff), r.max(eff), r.color()));
      }

      return out;
   }

   public record Activation(GateResult gate, Optional<AbilityDef> ability, List<Feedback> extraFeedback) {
      public boolean allowed() {
         return this.gate.allowed();
      }
   }

   public record ResourceView(ContentId id, double current, double max, int color) {
   }

   public record TickReport(List<Feedback> feedback, Optional<ModeService.Ended> modeEnded, boolean resourcesChanged) {
   }
}
