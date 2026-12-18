package dev.animecombat.mecha;

import dev.animecombat.AnimeCombat;
import net.fabricmc.api.ModInitializer;

/**
 * The mecha / vehicle framework: rideable machines with their own health, energy and weapons.
 * Content comes from /animecombat/<pack>_mechs.json (see MechContent).
 */
public final class Mecha implements ModInitializer {
   @Override
   public void onInitialize() {
      MechContent.init();
      MechControl.register();
      AnimeCombat.LOGGER.info("Mecha framework ready: {} machines", MechContent.mechs().size());
   }
}
