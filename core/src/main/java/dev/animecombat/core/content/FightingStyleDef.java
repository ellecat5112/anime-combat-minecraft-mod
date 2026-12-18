package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import java.util.List;
import java.util.Optional;

public record FightingStyleDef(
   ContentId id,
   Display display,
   StatRequirements requirements,
   List<FightingStyleDef.ComboDef> combos,
   FightingStyleDef.Mobility mobility,
   List<StatModifier> passives,
   UnlockPath unlockPath,
   List<String> tags
) implements Lockable {
   public FightingStyleDef(
      ContentId id,
      Display display,
      StatRequirements requirements,
      List<FightingStyleDef.ComboDef> combos,
      FightingStyleDef.Mobility mobility,
      List<StatModifier> passives,
      UnlockPath unlockPath,
      List<String> tags
   ) {
      combos = List.copyOf(combos);
      passives = List.copyOf(passives);
      tags = List.copyOf(tags);
      this.id = id;
      this.display = display;
      this.requirements = requirements;
      this.combos = combos;
      this.mobility = mobility;
      this.passives = passives;
      this.unlockPath = unlockPath;
      this.tags = tags;
   }

   @Override
   public ContentType type() {
      return ContentType.FIGHTING_STYLE;
   }

   public Optional<FightingStyleDef.ComboDef> combo(String key) {
      return this.combos.stream().filter(c -> c.key().equals(key)).findFirst();
   }

   public record ComboDef(String key, StatRequirements requirements, List<FightingStyleDef.ComboStep> steps, ContentId finisherVfx) {
      public ComboDef(String key, StatRequirements requirements, List<FightingStyleDef.ComboStep> steps, ContentId finisherVfx) {
         steps = List.copyOf(steps);
         if (steps.isEmpty()) {
            throw new IllegalArgumentException("Combo " + key + " has no steps");
         } else {
            this.key = key;
            this.requirements = requirements;
            this.steps = steps;
            this.finisherVfx = finisherVfx;
         }
      }
   }

   public record ComboStep(FightingStyleDef.Input input, double damageMultiplier, int windowTicks, ContentId vfx) {
      public ComboStep(FightingStyleDef.Input input, double damageMultiplier, int windowTicks, ContentId vfx) {
         if (windowTicks <= 0) {
            throw new IllegalArgumentException("windowTicks must be > 0");
         } else {
            this.input = input;
            this.damageMultiplier = damageMultiplier;
            this.windowTicks = windowTicks;
            this.vfx = vfx;
         }
      }
   }

   public static enum Input {
      LIGHT,
      HEAVY,
      DASH,
      GUARD;
   }

   public record Mobility(
      double dashDistanceMultiplier,
      double dashCooldownMultiplier,
      double dashCostMultiplier,
      int airDashes,
      int extraJumps,
      double guardDamageReduction,
      double guardMoveSpeedMultiplier
   ) {
      public static final FightingStyleDef.Mobility DEFAULT = new FightingStyleDef.Mobility(1.0, 1.0, 1.0, 0, 0, 0.5, 0.5);

      public Mobility(
         double dashDistanceMultiplier,
         double dashCooldownMultiplier,
         double dashCostMultiplier,
         int airDashes,
         int extraJumps,
         double guardDamageReduction,
         double guardMoveSpeedMultiplier
      ) {
         if (guardDamageReduction < 0.0 || guardDamageReduction > 1.0) {
            throw new IllegalArgumentException("guardDamageReduction must be within [0,1]");
         } else if (!(dashDistanceMultiplier < 0.0) && !(dashCooldownMultiplier < 0.0) && !(dashCostMultiplier < 0.0) && airDashes >= 0 && extraJumps >= 0) {
            this.dashDistanceMultiplier = dashDistanceMultiplier;
            this.dashCooldownMultiplier = dashCooldownMultiplier;
            this.dashCostMultiplier = dashCostMultiplier;
            this.airDashes = airDashes;
            this.extraJumps = extraJumps;
            this.guardDamageReduction = guardDamageReduction;
            this.guardMoveSpeedMultiplier = guardMoveSpeedMultiplier;
         } else {
            throw new IllegalArgumentException("mobility values must be >= 0");
         }
      }
   }
}
