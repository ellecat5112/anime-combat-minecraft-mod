package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public record AbilityDef(
   ContentId id,
   ContentId powerId,
   Display display,
   StatRequirements requirements,
   ResourceCosts costs,
   int modeStage,
   int cooldownTicks,
   ContentId behavior,
   Map<String, Double> params,
   Map<String, String> options,
   ContentId vfx,
   UnlockPath unlockPath,
   List<String> tags
) implements Lockable {
   public AbilityDef(
      ContentId id,
      ContentId powerId,
      Display display,
      StatRequirements requirements,
      ResourceCosts costs,
      int modeStage,
      int cooldownTicks,
      ContentId behavior,
      Map<String, Double> params,
      Map<String, String> options,
      ContentId vfx,
      UnlockPath unlockPath,
      List<String> tags
   ) {
      params = Collections.unmodifiableMap(new TreeMap<>(params));
      options = Collections.unmodifiableMap(new TreeMap<>(options));
      tags = List.copyOf(tags);
      if (cooldownTicks < 0) {
         throw new IllegalArgumentException("cooldownTicks < 0");
      } else if (modeStage < 0) {
         throw new IllegalArgumentException("mode_stage < 0");
      } else {
         this.id = id;
         this.powerId = powerId;
         this.display = display;
         this.requirements = requirements;
         this.costs = costs;
         this.modeStage = modeStage;
         this.cooldownTicks = cooldownTicks;
         this.behavior = behavior;
         this.params = params;
         this.options = options;
         this.vfx = vfx;
         this.unlockPath = unlockPath;
         this.tags = tags;
      }
   }

   @Override
   public ContentType type() {
      return ContentType.ABILITY;
   }

   public boolean isModeSkill() {
      return this.modeStage > 0;
   }

   public double param(String key, double fallback) {
      return this.params.getOrDefault(key, fallback);
   }

   public String option(String key, String fallback) {
      return this.options.getOrDefault(key, fallback);
   }
}
