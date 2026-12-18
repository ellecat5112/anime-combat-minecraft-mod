package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;
import java.util.Collections;
import java.util.Map;
import java.util.TreeMap;

public final class StatBlock {
   public static final StatBlock EMPTY = new StatBlock(new TreeMap<>());
   private final Map<ContentId, Integer> values;

   private StatBlock(TreeMap<ContentId, Integer> values) {
      this.values = Collections.unmodifiableMap(values);
   }

   public static StatBlock of(Map<ContentId, Integer> values) {
      return new StatBlock(new TreeMap<>(values));
   }

   public int get(ContentId stat) {
      return this.values.getOrDefault(stat, 0);
   }

   public StatBlock with(ContentId stat, int value) {
      TreeMap<ContentId, Integer> copy = new TreeMap<>(this.values);
      copy.put(stat, value);
      return new StatBlock(copy);
   }

   public Map<ContentId, Integer> asMap() {
      return this.values;
   }

   @Override
   public boolean equals(Object o) {
      return o instanceof StatBlock other && this.values.equals(other.values);
   }

   @Override
   public int hashCode() {
      return this.values.hashCode();
   }

   @Override
   public String toString() {
      return "StatBlock" + this.values;
   }
}
