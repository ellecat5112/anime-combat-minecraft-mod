package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import java.util.List;

public record WeaponDef(
   ContentId id,
   Display display,
   StatRequirements requirements,
   List<String> items,
   double damageBonus,
   List<WeaponDef.Synergy> synergies,
   UnlockPath unlockPath,
   List<String> tags
) implements Lockable {
   public WeaponDef(
      ContentId id,
      Display display,
      StatRequirements requirements,
      List<String> items,
      double damageBonus,
      List<WeaponDef.Synergy> synergies,
      UnlockPath unlockPath,
      List<String> tags
   ) {
      items = List.copyOf(items);
      synergies = List.copyOf(synergies);
      tags = List.copyOf(tags);
      this.id = id;
      this.display = display;
      this.requirements = requirements;
      this.items = items;
      this.damageBonus = damageBonus;
      this.synergies = synergies;
      this.unlockPath = unlockPath;
      this.tags = tags;
   }

   @Override
   public ContentType type() {
      return ContentType.WEAPON;
   }

   public record Synergy(UnlockTarget with, List<StatModifier> statBonus, double damageMultiplier, ContentId vfx) {
      public Synergy(UnlockTarget with, List<StatModifier> statBonus, double damageMultiplier, ContentId vfx) {
         statBonus = List.copyOf(statBonus);
         if (with.type() != ContentType.POWER && with.type() != ContentType.FIGHTING_STYLE) {
            throw new IllegalArgumentException("Synergy must reference a power or fighting style");
         } else {
            this.with = with;
            this.statBonus = statBonus;
            this.damageMultiplier = damageMultiplier;
            this.vfx = vfx;
         }
      }
   }
}
