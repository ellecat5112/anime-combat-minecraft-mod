package dev.animecombat.core.resource;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

public final class ResourceService {
   private final ContentRegistry registry;

   public ResourceService(ContentRegistry registry) {
      this.registry = registry;
   }

   public double max(ContentId resource, StatBlock effective) {
      return this.registry.resource(resource).map(r -> r.max(effective)).orElse(0.0);
   }

   public double current(CharacterSlot slot, ContentId resource, StatBlock effective) {
      ResourceDef def = this.registry.resource(resource).orElse(null);
      if (def == null) {
         return 0.0;
      } else {
         Double stored = slot.resources().get(resource);
         double max = def.max(effective);
         return stored == null ? def.initial(effective) : Math.min(max, Math.max(0.0, stored));
      }
   }

   public Map<ContentId, Double> snapshot(CharacterSlot slot, StatBlock effective) {
      Map<ContentId, Double> out = new TreeMap<>();
      this.registry.resources().forEach(r -> out.put(r.id(), this.current(slot, r.id(), effective)));
      return out;
   }

   public List<ResourceShortfall> check(CharacterSlot slot, ResourceCosts costs, StatBlock effective) {
      return costs.check(id -> this.registry.resource(id).isPresent() ? this.current(slot, id, effective) : 0.0);
   }

   public List<ResourceShortfall> spend(CharacterSlot slot, ResourceCosts costs, StatBlock effective) {
      List<ResourceShortfall> missing = this.check(slot, costs, effective);
      if (!missing.isEmpty()) {
         return missing;
      } else {
         costs.amounts().forEach((id, amount) -> slot.setResource(id, this.current(slot, id, effective) - amount));
         return List.of();
      }
   }

   public double add(CharacterSlot slot, ContentId resource, double amount, StatBlock effective) {
      Optional<ResourceDef> def = this.registry.resource(resource);
      if (def.isEmpty()) {
         return 0.0;
      } else {
         double next = Math.max(0.0, Math.min(def.get().max(effective), this.current(slot, resource, effective) + amount));
         slot.setResource(resource, next);
         return next;
      }
   }

   public void set(CharacterSlot slot, ContentId resource, double value, StatBlock effective) {
      this.registry.resource(resource).ifPresent(def -> slot.setResource(resource, Math.max(0.0, Math.min(def.max(effective), value))));
   }

   public void clampAll(CharacterSlot slot, StatBlock effective) {
      this.registry.resources().forEach(r -> slot.setResource(r.id(), this.current(slot, r.id(), effective)));
   }

   public void fillAll(CharacterSlot slot, StatBlock effective) {
      this.registry.resources().forEach(r -> slot.setResource(r.id(), r.max(effective)));
   }
}
