package dev.animecombat.core.balance;

import dev.animecombat.core.id.ContentId;

public record BalanceDef(
   ContentId id,
   int priority,
   double healthPerPoint,
   double defenseFlatPerPoint,
   double defenseScale,
   double maxDefenseReduction,
   double dashCost,
   int dashCooldownTicks,
   double doubleJumpCost,
   int baseDoubleJumps,
   int modeLockoutTicks
) {
   public static final BalanceDef DEFAULT = new BalanceDef(
      ContentId.of("animecombat", "default"), Integer.MIN_VALUE, 1.0, 0.02, 60.0, 0.75, 20.0, 16, 15.0, 1, 200
   );

   public BalanceDef(
      ContentId id,
      int priority,
      double healthPerPoint,
      double defenseFlatPerPoint,
      double defenseScale,
      double maxDefenseReduction,
      double dashCost,
      int dashCooldownTicks,
      double doubleJumpCost,
      int baseDoubleJumps,
      int modeLockoutTicks
   ) {
      if (defenseScale <= 0.0) {
         throw new IllegalArgumentException("defense_scale must be > 0");
      } else if (maxDefenseReduction < 0.0 || maxDefenseReduction > 0.95) {
         throw new IllegalArgumentException("max_defense_reduction must be within [0, 0.95]");
      } else if (!(healthPerPoint < 0.0)
         && !(defenseFlatPerPoint < 0.0)
         && !(dashCost < 0.0)
         && !(doubleJumpCost < 0.0)
         && dashCooldownTicks >= 0
         && baseDoubleJumps >= 0
         && modeLockoutTicks >= 0) {
         this.id = id;
         this.priority = priority;
         this.healthPerPoint = healthPerPoint;
         this.defenseFlatPerPoint = defenseFlatPerPoint;
         this.defenseScale = defenseScale;
         this.maxDefenseReduction = maxDefenseReduction;
         this.dashCost = dashCost;
         this.dashCooldownTicks = dashCooldownTicks;
         this.doubleJumpCost = doubleJumpCost;
         this.baseDoubleJumps = baseDoubleJumps;
         this.modeLockoutTicks = modeLockoutTicks;
      } else {
         throw new IllegalArgumentException("balance values must be >= 0");
      }
   }
}
