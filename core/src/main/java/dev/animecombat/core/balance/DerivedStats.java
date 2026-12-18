package dev.animecombat.core.balance;

import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.stat.CoreStats;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.stat.StatDef;

public final class DerivedStats {
   public static final double MIN_BONUS_HEALTH = -18.0;
   private final ContentRegistry registry;

   public DerivedStats(ContentRegistry registry) {
      this.registry = registry;
   }

   public BalanceDef balance() {
      return this.registry.balance();
   }

   public double bonusHealth(StatBlock effective) {
      int base = this.registry.stat(CoreStats.HP).map(StatDef::defaultBase).orElse(10);
      return Math.max(-18.0, (effective.get(CoreStats.HP) - base) * this.balance().healthPerPoint());
   }

   public double defenseReductionFraction(int defense) {
      if (defense <= 0) {
         return 0.0;
      } else {
         BalanceDef b = this.balance();
         return Math.min(b.maxDefenseReduction(), defense / (defense + b.defenseScale()));
      }
   }

   public DerivedStats.Mitigation mitigate(double damage, StatBlock effective) {
      int defense = effective.get(CoreStats.DEFENSE);
      if (!(damage <= 0.0) && defense > 0) {
         double absorbed = Math.min(damage, defense * this.balance().defenseFlatPerPoint());
         double afterFlat = damage - absorbed;
         double reduced = afterFlat * this.defenseReductionFraction(defense);
         return new DerivedStats.Mitigation(damage, afterFlat - reduced, absorbed, reduced);
      } else {
         return new DerivedStats.Mitigation(damage, damage, 0.0, 0.0);
      }
   }

   public record Mitigation(double incoming, double result, double absorbed, double reduced) {
   }
}
