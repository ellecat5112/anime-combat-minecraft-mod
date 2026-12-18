package dev.animecombat.core.progression;

import java.util.Collections;
import java.util.Map;
import java.util.TreeMap;

public final class MilestoneLog {
   private final TreeMap<Milestone, Integer> counts = new TreeMap<>();

   public int count(Milestone m) {
      return this.counts.getOrDefault(m, 0);
   }

   public boolean has(Milestone m) {
      return this.count(m) > 0;
   }

   public int increment(Milestone m, int amount) {
      return this.counts.merge(m, Math.max(0, amount), Integer::sum);
   }

   public void set(Milestone m, int count) {
      if (count <= 0) {
         this.counts.remove(m);
      } else {
         this.counts.put(m, count);
      }
   }

   public Map<Milestone, Integer> view() {
      return Collections.unmodifiableMap(this.counts);
   }

   public void clear() {
      this.counts.clear();
   }

   public void copyFrom(MilestoneLog other) {
      this.counts.clear();
      this.counts.putAll(other.counts);
   }
}
