package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public record StatRequirements(Map<ContentId, Integer> minimums) {
   public static final StatRequirements NONE = new StatRequirements(Map.of());

   public StatRequirements(Map<ContentId, Integer> minimums) {
      TreeMap<ContentId, Integer> copy = new TreeMap<>();
      minimums.forEach((stat, min) -> {
         if (min < 0) {
            throw new IllegalArgumentException("Negative requirement for " + stat);
         } else {
            if (min > 0) {
               copy.put(stat, min);
            }
         }
      });
      minimums = Collections.unmodifiableMap(copy);
      this.minimums = minimums;
   }

   public static StatRequirements of(Object... statThenValue) {
      TreeMap<ContentId, Integer> m = new TreeMap<>();

      for (int i = 0; i < statThenValue.length; i += 2) {
         m.put((ContentId)statThenValue[i], (Integer)statThenValue[i + 1]);
      }

      return new StatRequirements(m);
   }

   public boolean isEmpty() {
      return this.minimums.isEmpty();
   }

   public List<StatShortfall> check(StatBlock stats) {
      List<StatShortfall> out = new ArrayList<>();
      this.minimums.forEach((stat, min) -> {
         int actual = stats.get(stat);
         if (actual < min) {
            out.add(new StatShortfall(stat, min, actual));
         }
      });
      return out;
   }

   public boolean isMetBy(StatBlock stats) {
      return this.check(stats).isEmpty();
   }

   public StatRequirements and(StatRequirements other) {
      if (other.isEmpty()) {
         return this;
      } else if (this.isEmpty()) {
         return other;
      } else {
         TreeMap<ContentId, Integer> m = new TreeMap<>(this.minimums);
         other.minimums.forEach((k, v) -> m.merge(k, v, Math::max));
         return new StatRequirements(m);
      }
   }
}
