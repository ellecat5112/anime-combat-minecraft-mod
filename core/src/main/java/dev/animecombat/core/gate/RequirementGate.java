package dev.animecombat.core.gate;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.stat.StatCalculator;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.unlock.UnlockService;
import java.util.ArrayList;
import java.util.List;

public final class RequirementGate {
   private final ContentRegistry registry;
   private final StatCalculator stats;
   private final UnlockService unlocks;

   public RequirementGate(ContentRegistry registry, StatCalculator stats, UnlockService unlocks) {
      this.registry = registry;
      this.stats = stats;
      this.unlocks = unlocks;
   }

   public GateResult checkPowerEquip(CharacterSlot slot, ContentId powerId) {
      PowerDef power = this.registry.power(powerId).orElse(null);
      return power == null
         ? deny(new Denial.Unknown(ContentType.POWER, powerId))
         : this.lockAndStats(slot, power, power.requirements(), this.stats.effective(slot));
   }

   public GateResult checkStyleEquip(CharacterSlot slot, ContentId styleId) {
      FightingStyleDef style = this.registry.style(styleId).orElse(null);
      return style == null
         ? deny(new Denial.Unknown(ContentType.FIGHTING_STYLE, styleId))
         : this.lockAndStats(slot, style, style.requirements(), this.stats.effectiveWithoutStyle(slot));
   }

   public GateResult checkWeapon(CharacterSlot slot, ContentId weaponId, StatBlock effective) {
      WeaponDef weapon = this.registry.weapon(weaponId).orElse(null);
      return weapon == null ? deny(new Denial.Unknown(ContentType.WEAPON, weaponId)) : this.lockAndStats(slot, weapon, weapon.requirements(), effective);
   }

   public GateResult checkAbility(CharacterSlot slot, AbilityDef ability, StatBlock effective) {
      PowerDef power = this.registry.power(ability.powerId()).orElseThrow();
      List<Denial> d = new ArrayList<>();
      this.lockedCheck(slot, power, d);
      this.lockedCheck(slot, ability, d);
      statCheck(power.requirements().and(ability.requirements()), effective, d);
      return new GateResult(d);
   }

   public GateResult checkModeStage(CharacterSlot slot, ModeStageDef stage, StatBlock effective) {
      PowerDef power = this.registry.power(stage.powerId()).orElseThrow();
      List<Denial> d = new ArrayList<>();
      this.lockedCheck(slot, power, d);
      this.lockedCheck(slot, stage, d);
      statCheck(power.requirements().and(stage.requirements()), effective, d);
      return new GateResult(d);
   }

   public GateResult status(CharacterSlot slot, UnlockTarget target) {
      StatBlock eff = this.stats.effective(slot);

      return switch (target.type()) {
         case POWER -> this.checkPowerEquip(slot, target.id());
         case FIGHTING_STYLE -> this.checkStyleEquip(slot, target.id());
         case WEAPON -> this.checkWeapon(slot, target.id(), eff);
         case ABILITY -> (GateResult)this.registry
            .ability(target.id())
            .map(a -> this.checkAbility(slot, a, eff))
            .orElseGet(() -> deny(new Denial.Unknown(ContentType.ABILITY, target.id())));
         case MODE -> (GateResult)this.registry
            .mode(target.id())
            .map(m -> this.checkModeStage(slot, m, eff))
            .orElseGet(() -> deny(new Denial.Unknown(ContentType.MODE, target.id())));
         default -> deny(new Denial.Unknown(target.type(), target.id()));
      };
   }

   private GateResult lockAndStats(CharacterSlot slot, Lockable entry, StatRequirements req, StatBlock effective) {
      List<Denial> d = new ArrayList<>();
      this.lockedCheck(slot, entry, d);
      statCheck(req, effective, d);
      return new GateResult(d);
   }

   public void lockedCheck(CharacterSlot slot, Lockable entry, List<Denial> out) {
      if (!slot.isUnlocked(entry.target())) {
         out.add(new Denial.Locked(entry.target(), this.unlocks.lockStatus(slot, entry.target()).hints()));
      }
   }

   public static void statCheck(StatRequirements req, StatBlock effective, List<Denial> out) {
      req.check(effective).forEach(s -> out.add(new Denial.Stats(s)));
   }

   private static GateResult deny(Denial d) {
      return new GateResult(List.of(d));
   }
}
