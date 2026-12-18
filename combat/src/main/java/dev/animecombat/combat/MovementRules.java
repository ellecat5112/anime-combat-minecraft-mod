package dev.animecombat.combat;

import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.balance.BalanceDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.FightingStyleDef.Mobility;
import dev.animecombat.core.gate.Denial;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.resource.CoreResources;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import java.util.ArrayList;
import java.util.List;

public final class MovementRules {
   private final ProgressionEngine progression;
   private final CombatGate gate;

   public MovementRules(ProgressionEngine progression, CombatGate gate) {
      this.progression = progression;
      this.gate = gate;
   }

   public Mobility mobility(CharacterSlot slot) {
      return slot.loadout()
         .style()
         .<FightingStyleDef>flatMap(this.progression.registry()::style)
         .filter(s -> slot.isUnlocked(s.target()))
         .<Mobility>map(FightingStyleDef::mobility)
         .orElse(Mobility.DEFAULT);
   }

   public ResourceCosts dashCost(CharacterSlot slot) {
      return ResourceCosts.of(CoreResources.STAMINA, this.progression.registry().balance().dashCost() * this.mobility(slot).dashCostMultiplier());
   }

   public int maxAirJumps(CharacterSlot slot) {
      return this.progression.registry().balance().baseDoubleJumps() + this.mobility(slot).extraJumps();
   }

   public MovementRules.Move dash(CharacterSlot slot, CombatSession session, long now, boolean airborne) {
      Mobility m = this.mobility(slot);
      BalanceDef b = this.progression.registry().balance();
      List<Denial> d = new ArrayList<>();
      if (!session.combatMode()) {
         d.add(new CombatDenials.CombatModeOff());
      }

      long cd = session.dashCooldownRemaining(now);
      if (cd > 0L) {
         d.add(new CombatDenials.DashCooldown(cd));
      }

      if (airborne && session.airDashesUsed() >= m.airDashes()) {
         d.add(new CombatDenials.NoAirMoves());
      }

      ResourceCosts cost = this.dashCost(slot);
      StatBlock eff = this.gate.effective(slot, session);
      this.gate.costCheck(slot, cost, eff, d);
      GateResult g = new GateResult(d);
      if (!g.allowed()) {
         return new MovementRules.Move(g, 0.0);
      } else {
         this.progression.resources().spend(slot, cost, eff);
         session.markSpent(CoreResources.STAMINA, now);
         session.setDashReadyAt(now + Math.round(b.dashCooldownTicks() * m.dashCooldownMultiplier()));
         if (airborne) {
            session.useAirDash();
         }

         return new MovementRules.Move(g, m.dashDistanceMultiplier());
      }
   }

   public MovementRules.Move doubleJump(CharacterSlot slot, CombatSession session, long now) {
      List<Denial> d = new ArrayList<>();
      if (!session.combatMode()) {
         d.add(new CombatDenials.CombatModeOff());
      }

      if (session.airJumpsUsed() >= this.maxAirJumps(slot)) {
         d.add(new CombatDenials.NoAirMoves());
      }

      ResourceCosts cost = ResourceCosts.of(CoreResources.STAMINA, this.progression.registry().balance().doubleJumpCost());
      StatBlock eff = this.gate.effective(slot, session);
      this.gate.costCheck(slot, cost, eff, d);
      GateResult g = new GateResult(d);
      if (!g.allowed()) {
         return new MovementRules.Move(g, 0.0);
      } else {
         this.progression.resources().spend(slot, cost, eff);
         session.markSpent(CoreResources.STAMINA, now);
         session.useAirJump();
         return new MovementRules.Move(g, 1.0);
      }
   }

   public record Move(GateResult gate, double distanceMultiplier) {
      public boolean allowed() {
         return this.gate.allowed();
      }
   }
}
