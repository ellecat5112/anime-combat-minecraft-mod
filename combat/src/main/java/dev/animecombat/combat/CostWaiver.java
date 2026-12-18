package dev.animecombat.combat;

import dev.animecombat.core.content.AbilityDef;
import java.util.function.Predicate;
import java.util.function.Supplier;

public final class CostWaiver {
   private static final ThreadLocal<Predicate<AbilityDef>> ACTIVE = new ThreadLocal<>();

   private CostWaiver() {
   }

   public static <T> T with(Predicate<AbilityDef> waive, Supplier<T> body) {
      Predicate<AbilityDef> prev = ACTIVE.get();
      ACTIVE.set(waive);

      Object var3;
      try {
         var3 = body.get();
      } finally {
         if (prev == null) {
            ACTIVE.remove();
         } else {
            ACTIVE.set(prev);
         }
      }

      return (T)var3;
   }

   public static boolean waived(AbilityDef ability) {
      Predicate<AbilityDef> p = ACTIVE.get();
      return p != null && !ability.costs().amounts().isEmpty() && p.test(ability);
   }
}
