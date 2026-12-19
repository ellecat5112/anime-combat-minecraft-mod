package dev.animecombat.combat;

import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.ContentTags;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.content.FightingStyleDef.ComboDef;
import dev.animecombat.core.content.WeaponDef.Synergy;
import dev.animecombat.core.gate.Denial;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.gate.RequirementGate;
import dev.animecombat.core.gate.Denial.Unknown;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.resource.CoreResources;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.resource.ResourceShortfall;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.stat.StatModifier;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public final class CombatGate {
   private final ContentRegistry registry;
   private final ProgressionEngine progression;
   private final RequirementGate requirements;

   public CombatGate(ProgressionEngine progression) {
      this.progression = progression;
      this.registry = progression.registry();
      this.requirements = progression.gate();
   }

   public List<StatModifier> modeModifiers(CombatSession session) {
      return session.mode()
         .flatMap(m -> this.registry.power(m.power()).flatMap(p -> p.modeStage(m.stage())))
         .<List<StatModifier>>map(ModeStageDef::modifiers)
         .orElse(List.of());
   }

   public StatBlock effective(CharacterSlot slot, CombatSession session) {
      return this.progression.stats().effective(slot, this.modeModifiers(session));
   }

   /** The transformation line the slot's race lets it enter with the Transform key, if one is selected. */
   public Optional<PowerDef> transformationLine(CharacterSlot slot) {
      return slot.transformation()
         .filter(t -> slot.race().flatMap(this.registry::race).map(r -> r.allows(t)).orElse(false))
         .flatMap(this.registry::power)
         .filter(p -> !p.modes().isEmpty());
   }

   /** Whether a mode of this power may stay active: it is the equipped power's, or the race transformation line's. */
   public boolean modePowerValid(CharacterSlot slot, ContentId power) {
      return slot.loadout().power().map(power::equals).orElse(false)
         || this.transformationLine(slot).map(p -> p.id().equals(power)).orElse(false);
   }

   public GateResult checkAbility(CharacterSlot slot, CombatSession session, ContentId abilityId, long now) {
      AbilityDef ability = (AbilityDef)this.registry.ability(abilityId).orElse(null);
      if (ability == null) {
         return deny(new Unknown(ContentType.ABILITY, abilityId));
      } else {
         PowerDef power = (PowerDef)this.registry.power(ability.powerId()).orElseThrow();
         StatBlock eff = this.effective(slot, session);
         List<Denial> d = new ArrayList<>();
         if (!session.combatMode()) {
            d.add(new CombatDenials.CombatModeOff());
         }

         d.addAll(this.requirements.checkAbility(slot, ability, eff).denials());
         if (ContentTags.unbindable(ability)) {
            return deny(new Unknown(ContentType.ABILITY, abilityId));
         } else {
            boolean universal = power.tags().contains("animecombat:universal");
            if (!universal && !slot.loadout().power().<Boolean>map(power.id()::equals).orElse(false)) {
               d.add(new CombatDenials.NotEquipped(power.target()));
            }

            if (ability.isModeSkill() && session.modeStage(power.id()) < ability.modeStage()) {
               d.add(new CombatDenials.ModeRequired(power.id(), ability.modeStage()));
            }

            if (!CostWaiver.waived(ability)) {
               this.costCheck(slot, ability.costs(), eff, d);
            }

            long cd = session.cooldownRemaining(abilityId, now);
            if (cd > 0L) {
               d.add(new CombatDenials.Cooldown(abilityId, cd));
            }

            return new GateResult(d);
         }
      }
   }

   public Optional<ModeStageDef> nextModeStage(CharacterSlot slot, CombatSession session) {
      return slot.loadout().power().<PowerDef>flatMap(this.registry::power).flatMap(p -> p.modeStage(session.modeStage(p.id()) + 1));
   }

   public Optional<ModeStageDef> nextModeStage(CharacterSlot slot, CombatSession session, boolean race) {
      if (!race) {
         return this.nextModeStage(slot, session);
      } else {
         return this.transformationLine(slot).flatMap(p -> p.modeStage(session.modeStage(p.id()) + 1));
      }
   }

   public GateResult checkModeAdvance(CharacterSlot slot, CombatSession session, long now) {
      return this.checkModeAdvance(slot, session, now, false);
   }

   public GateResult checkModeAdvance(CharacterSlot slot, CombatSession session, long now, boolean race) {
      List<Denial> d = new ArrayList<>();
      if (!session.combatMode()) {
         d.add(new CombatDenials.CombatModeOff());
      }

      PowerDef power = race ? this.transformationLine(slot).orElse(null) : slot.loadout().power().<PowerDef>flatMap(this.registry::power).orElse(null);
      if (race && power == null) {
         d.add(new CombatDenials.NoTransformation());
         return new GateResult(d);
      }
      if (power == null) {
         d.add(new CombatDenials.NotEquipped(UnlockTarget.power(ContentId.of("animecombat", "none"))));
         return new GateResult(d);
      } else if (power.modes().isEmpty()) {
         return deny(new CombatDenials.NoModes(power.id()));
      } else {
         int current = session.modeStage(power.id());
         ModeStageDef next = (ModeStageDef)power.modeStage(current + 1).orElse(null);
         if (next == null) {
            return deny(new CombatDenials.ModeMaxStage(power.id(), current));
         } else {
            if (current == 0 && session.modeLockoutRemaining(now) > 0L) {
               d.add(new CombatDenials.ModeLockout(session.modeLockoutRemaining(now)));
            }

            StatBlock eff = this.effective(slot, session);
            d.addAll(this.requirements.checkModeStage(slot, next, eff).denials());
            this.costCheck(slot, ResourceCosts.of(CoreResources.MODE, next.entryCost()), eff, d);
            return new GateResult(d);
         }
      }
   }

   public GateResult checkCombo(CharacterSlot slot, CombatSession session, ContentId styleId, String comboKey) {
      FightingStyleDef style = (FightingStyleDef)this.registry.style(styleId).orElse(null);
      if (style == null) {
         return deny(new Unknown(ContentType.FIGHTING_STYLE, styleId));
      } else {
         ComboDef combo = (ComboDef)style.combo(comboKey).orElse(null);
         if (combo == null) {
            return deny(new Unknown(ContentType.FIGHTING_STYLE, styleId.child(comboKey)));
         } else {
            List<Denial> d = new ArrayList<>();
            this.requirements.lockedCheck(slot, style, d);
            if (!slot.loadout().style().<Boolean>map(styleId::equals).orElse(false)) {
               d.add(new CombatDenials.NotEquipped(style.target()));
            }

            RequirementGate.statCheck(style.requirements().and(combo.requirements()), this.effective(slot, session), d);
            return new GateResult(d);
         }
      }
   }

   public GateResult checkWeapon(CharacterSlot slot, CombatSession session, ContentId weaponId) {
      return this.requirements.checkWeapon(slot, weaponId, this.effective(slot, session));
   }

   public List<Synergy> activeSynergies(CharacterSlot slot, ContentId weaponId) {
      WeaponDef weapon = (WeaponDef)this.registry.weapon(weaponId).orElse(null);
      return weapon == null ? List.of() : weapon.synergies().stream().filter(s -> {
         return switch (s.with().type()) {
            case POWER -> slot.loadout().power().<Boolean>map(s.with().id()::equals).orElse(false);
            case FIGHTING_STYLE -> slot.loadout().style().<Boolean>map(s.with().id()::equals).orElse(false);
            default -> false;
         };
      }).toList();
   }

   void costCheck(CharacterSlot slot, ResourceCosts costs, StatBlock eff, List<Denial> out) {
      List<ResourceShortfall> missing = this.progression.resources().check(slot, costs, eff);
      if (!missing.isEmpty()) {
         out.add(new CombatDenials.Resources(missing));
      }
   }

   private static GateResult deny(Denial d) {
      return new GateResult(List.of(d));
   }
}
