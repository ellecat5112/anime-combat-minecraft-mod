package dev.animecombat.server;

import dev.animecombat.combat.CombatEngine;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.gate.GateResult;
import java.util.Optional;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

public final class WeaponGate {
   private WeaponGate() {
   }

   public static boolean allows(ServerPlayer player, ItemStack stack) {
      if (!CombatServer.running()) {
         return true;
      } else {
         CombatEngine engine = CombatServer.engine();
         Optional<WeaponDef> weapon = WeaponMatcher.match(engine.registry(), stack);
         if (weapon.isEmpty()) {
            return true;
         } else {
            PlayerDataManager.PlayerData data = CombatServer.get().players().get(player);
            GateResult g = engine.gate().checkWeapon(data.slot(), data.session(), weapon.get().id());
            if (!g.allowed()) {
               PlayerDataManager.hint(player, g.feedback());
            }

            return g.allowed();
         }
      }
   }
}
