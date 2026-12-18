package dev.animecombat.core.resource;

import dev.animecombat.core.id.ContentId;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.function.ToDoubleFunction;

public record ResourceCosts(Map<ContentId, Double> amounts) {
   public static final ResourceCosts NONE = new ResourceCosts(Map.of());

   public ResourceCosts(Map<ContentId, Double> amounts) {
      TreeMap<ContentId, Double> copy = new TreeMap<>();
      amounts.forEach((id, v) -> {
         if (!(v < 0.0) && !Double.isNaN(v)) {
            if (v > 0.0) {
               copy.put(id, v);
            }
         } else {
            throw new IllegalArgumentException("Negative cost for " + id);
         }
      });
      amounts = Collections.unmodifiableMap(copy);
      this.amounts = amounts;
   }

   public static ResourceCosts of(ContentId resource, double amount) {
      return new ResourceCosts(Map.of(resource, amount));
   }

   public boolean isEmpty() {
      return this.amounts.isEmpty();
   }

   public double get(ContentId resource) {
      return this.amounts.getOrDefault(resource, 0.0);
   }

   public List<ResourceShortfall> check(ToDoubleFunction<ContentId> current) {
      List<ResourceShortfall> out = new ArrayList<>();
      this.amounts.forEach((id, need) -> {
         double have = current.applyAsDouble(id);
         if (have + 1.0E-9 < need) {
            out.add(new ResourceShortfall(id, need, have));
         }
      });
      return out;
   }

   public ResourceCosts plus(ResourceCosts other) {
      if (other.isEmpty()) {
         return this;
      } else {
         TreeMap<ContentId, Double> m = new TreeMap<>(this.amounts);
         other.amounts.forEach((k, v) -> m.merge(k, v, Double::sum));
         return new ResourceCosts(m);
      }
   }

   public ResourceCosts scaled(double factor) {
      TreeMap<ContentId, Double> m = new TreeMap<>();
      this.amounts.forEach((k, v) -> m.put(k, v * Math.max(0.0, factor)));
      return new ResourceCosts(m);
   }
}
