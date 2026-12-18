package dev.animecombat.core.gate;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.ContentTags;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public final class LoadoutService {
   private final ContentRegistry registry;
   private final RequirementGate gate;

   public LoadoutService(ContentRegistry registry, RequirementGate gate) {
      this.registry = registry;
      this.gate = gate;
   }

   public Outcome equipPower(CharacterSlot slot, ContentId powerId) {
      GateResult g = this.gate.checkPowerEquip(slot, powerId);
      if (!g.allowed()) {
         return Outcome.fail(g.feedback());
      } else {
         PowerDef power = this.registry.power(powerId).orElseThrow();
         slot.equipPower(powerId);

         for (int i = 0; i < 4; i++) {
            Optional<ContentId> bound = slot.loadout().abilityAt(i);
            if (bound.isPresent() && power.ability(bound.get()).isEmpty() && !this.universal(bound.get())) {
               slot.bindAbility(i, null);
            }
         }

         for (AbilityDef a : power.abilities()) {
            if (slot.isUnlocked(a.target()) && !slot.loadout().abilityBar().contains(a.id()) && !ContentTags.skipAutoBind(a)) {
               int free = slot.loadout().abilityBar().indexOf(null);
               if (free < 0) {
                  break;
               }

               slot.bindAbility(free, a.id());
            }
         }

         return Outcome.ok(Feedback.success("animecombat.feedback.loadout.equipped", ContentType.POWER, powerId));
      }
   }

   public Outcome unequipPower(CharacterSlot slot) {
      Optional<ContentId> old = slot.loadout().power();
      slot.equipPower(null);

      for (int i = 0; i < 4; i++) {
         slot.bindAbility(i, null);
      }

      return old.<Outcome>map(id -> Outcome.ok(Feedback.info("animecombat.feedback.loadout.unequipped", ContentType.POWER, id))).orElseGet(() -> Outcome.ok());
   }

   public Outcome equipStyle(CharacterSlot slot, ContentId styleId) {
      GateResult g = this.gate.checkStyleEquip(slot, styleId);
      if (!g.allowed()) {
         return Outcome.fail(g.feedback());
      } else {
         slot.equipStyle(styleId);
         return Outcome.ok(Feedback.success("animecombat.feedback.loadout.equipped", ContentType.FIGHTING_STYLE, styleId));
      }
   }

   public Outcome unequipStyle(CharacterSlot slot) {
      Optional<ContentId> old = slot.loadout().style();
      slot.equipStyle(null);
      return old.<Outcome>map(id -> Outcome.ok(Feedback.info("animecombat.feedback.loadout.unequipped", ContentType.FIGHTING_STYLE, id)))
         .orElseGet(() -> Outcome.ok());
   }

   public Outcome bindAbility(CharacterSlot slot, int index, ContentId abilityId) {
      if (index < 0 || index >= 4) {
         return Outcome.fail(Feedback.error("animecombat.feedback.loadout.invalid_bar_index", index + 1, 4));
      } else if (abilityId == null) {
         slot.bindAbility(index, null);
         return Outcome.ok();
      } else {
         AbilityDef a = this.registry.ability(abilityId).orElse(null);
         if (a == null) {
            return Outcome.fail(new Denial.Unknown(ContentType.ABILITY, abilityId).feedback());
         } else if (!slot.isUnlocked(a.target())) {
            return Outcome.fail(new Denial.Locked(a.target(), List.of()).feedback());
         } else if (ContentTags.unbindable(a)) {
            return Outcome.fail(new Denial.Unknown(ContentType.ABILITY, abilityId).feedback());
         } else if (!slot.loadout().power().map(a.powerId()::equals).orElse(false) && !this.universal(abilityId)) {
            return Outcome.fail(Feedback.warning("animecombat.feedback.not_equipped", ContentType.POWER, a.powerId()));
         } else {
            slot.unbindAbility(abilityId);
            slot.bindAbility(index, abilityId);
            return Outcome.ok(Feedback.success("animecombat.feedback.loadout.ability_bound", abilityId, index + 1));
         }
      }
   }

   public List<Feedback> revalidate(CharacterSlot slot) {
      List<Feedback> out = new ArrayList<>();
      slot.loadout().power().ifPresent(p -> {
         GateResult g = this.gate.checkPowerEquip(slot, p);
         if (!g.allowed()) {
            this.unequipPower(slot);
            out.add(Feedback.warning("animecombat.feedback.loadout_revoked", ContentType.POWER, p));
            out.addAll(g.feedback());
         }
      });
      slot.loadout().style().ifPresent(s -> {
         GateResult g = this.gate.checkStyleEquip(slot, s);
         if (!g.allowed()) {
            slot.equipStyle(null);
            out.add(Feedback.warning("animecombat.feedback.loadout_revoked", ContentType.FIGHTING_STYLE, s));
            out.addAll(g.feedback());
         }
      });

      for (ContentId a : slot.loadout().abilityBar()) {
         if (a != null && (this.registry.ability(a).isEmpty() || !slot.isUnlocked(UnlockTarget.ability(a)))) {
            slot.unbindAbility(a);
         }
      }

      return out;
   }

   private boolean universal(ContentId abilityId) {
      return this.registry.ability(abilityId).flatMap(a -> this.registry.power(a.powerId())).map(p -> p.tags().contains("animecombat:universal")).orElse(false);
   }
}
