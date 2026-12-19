package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import java.util.List;

/**
 * One stage of a power's Mode (a transformation). {@code scale} resizes the player while in it (Great Ape: 4) and
 * {@code effects} ("effect[:amplifier]") are potion effects kept on the player for as long as the stage lasts.
 */
public record ModeStageDef(
   ContentId id,
   ContentId powerId,
   int stage,
   Display display,
   StatRequirements requirements,
   double entryCost,
   double drainPerSecond,
   List<StatModifier> modifiers,
   ContentId auraVfx,
   ContentId enterVfx,
   UnlockPath unlockPath,
   double scale,
   List<String> effects
) implements Lockable {
   public ModeStageDef(
      ContentId id,
      ContentId powerId,
      int stage,
      Display display,
      StatRequirements requirements,
      double entryCost,
      double drainPerSecond,
      List<StatModifier> modifiers,
      ContentId auraVfx,
      ContentId enterVfx,
      UnlockPath unlockPath,
      double scale,
      List<String> effects
   ) {
      modifiers = List.copyOf(modifiers);
      effects = List.copyOf(effects);
      if (!(scale > 0.0) || scale > 16.0) {
         throw new IllegalArgumentException("scale must be in (0, 16]");
      }
      if (stage < 1) {
         throw new IllegalArgumentException("stage must be >= 1");
      } else if (!(entryCost < 0.0) && !(drainPerSecond < 0.0)) {
         this.id = id;
         this.powerId = powerId;
         this.stage = stage;
         this.display = display;
         this.requirements = requirements;
         this.entryCost = entryCost;
         this.drainPerSecond = drainPerSecond;
         this.modifiers = modifiers;
         this.auraVfx = auraVfx;
         this.enterVfx = enterVfx;
         this.unlockPath = unlockPath;
         this.scale = scale;
         this.effects = effects;
      } else {
         throw new IllegalArgumentException("entry_cost/drain must be >= 0");
      }
   }

   @Override
   public ContentType type() {
      return ContentType.MODE;
   }
}
