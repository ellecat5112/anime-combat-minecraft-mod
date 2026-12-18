package dev.animecombat.jjk;

import net.minecraft.world.entity.Mob;

public interface JjkMob {
   CharacterDef def();

   CharacterBrain brain();

   default Mob self() {
      return (Mob)this;
   }
}
