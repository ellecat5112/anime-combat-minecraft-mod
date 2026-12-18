package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;

public sealed interface Lockable permits PowerDef, AbilityDef, ModeStageDef, FightingStyleDef, WeaponDef {
   ContentId id();

   ContentType type();

   Display display();

   StatRequirements requirements();

   UnlockPath unlockPath();

   default UnlockTarget target() {
      return new UnlockTarget(this.type(), this.id());
   }
}
