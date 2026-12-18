package dev.animecombat.combat;

import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.resource.ResourceDef;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;

public final class ResourceRuntime {
   private final ProgressionEngine progression;

   public ResourceRuntime(ProgressionEngine progression) {
      this.progression = progression;
   }

   public boolean regen(CharacterSlot slot, CombatSession session, long now, int ticks, StatBlock eff) {
      boolean changed = false;
      boolean inMode = session.mode().isPresent();

      for (ResourceDef r : this.progression.registry().resources()) {
         if (!(r.regenPerSecond() <= 0.0) && (!inMode || r.regenInMode()) && now - session.lastSpent(r.id()) >= r.regenDelayTicks()) {
            double before = this.progression.resources().current(slot, r.id(), eff);
            double after = this.progression.resources().add(slot, r.id(), r.regenPerSecond() * ticks / 20.0, eff);
            changed |= after != before;
         }
      }

      return changed;
   }

   public void onHitDealt(CharacterSlot slot, CombatSession session, StatBlock eff) {
      this.gain(slot, session, eff, true);
   }

   public void onHurt(CharacterSlot slot, CombatSession session, StatBlock eff) {
      this.gain(slot, session, eff, false);
   }

   public void markSpent(CombatSession session, Iterable<ContentId> resources, long now) {
      resources.forEach(r -> session.markSpent(r, now));
   }

   private void gain(CharacterSlot slot, CombatSession session, StatBlock eff, boolean hit) {
      if (session.combatMode()) {
         boolean inMode = session.mode().isPresent();

         for (ResourceDef r : this.progression.registry().resources()) {
            double amount = hit ? r.gainOnHit() : r.gainOnHurt();
            if (!(amount <= 0.0) && (!inMode || r.regenInMode())) {
               this.progression.resources().add(slot, r.id(), amount, eff);
            }
         }
      }
   }
}
