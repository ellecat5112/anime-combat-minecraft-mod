package dev.animecombat.server;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

public final class PassiveAbilities {
   private PassiveAbilities() {
   }

   static void tick(MinecraftServer server) {
      ContentRegistry reg = CombatServer.engine().registry();

      for (ServerPlayer p : server.getPlayerList().getPlayers()) {
         if (p.isAlive() && !p.isSpectator()) {
            CharacterSlot slot = CombatServer.get().actions().activeSlot(p);

            for (ContentId id : slot.unlocked(ContentType.ABILITY)) {
               AbilityDef a = reg.ability(id).orElse(null);
               if (a != null && a.tags().contains("animecombat:passive")) {
                  HitEffects.onSelf(p, a);
               }
            }
         }
      }
   }
}
