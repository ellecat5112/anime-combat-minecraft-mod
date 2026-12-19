package dev.animecombat;

import dev.animecombat.fx.FxParticles;
import dev.animecombat.item.ModItems;
import dev.animecombat.jjk.ArmorSets;
import dev.animecombat.jjk.JjkContent;
import dev.animecombat.naruto.NinjaTools;
import dev.animecombat.network.ModNetworking;
import dev.animecombat.server.AnimeCombatCommands;
import dev.animecombat.server.ContentReloadListener;
import dev.animecombat.server.ServerEvents;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.resource.v1.ResourceLoader;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackType;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class AnimeCombat implements ModInitializer {
   public static final String MOD_ID = "animecombat";
   public static final Logger LOGGER = LoggerFactory.getLogger("animecombat");

   public void onInitialize() {
      FxParticles.init();
      ModItems.init();
      NinjaTools.init();
      JjkContent.init();
      ArmorSets.init();
      ModNetworking.registerPayloads();
      ModNetworking.registerServerReceivers();
      ResourceLoader.get(PackType.SERVER_DATA).registerReloadListener(id("content"), new ContentReloadListener());
      ServerEvents.register();
      CommandRegistrationCallback.EVENT.register((CommandRegistrationCallback)(dispatcher, ctx, selection) -> AnimeCombatCommands.register(dispatcher));
      LOGGER.info("Anime Combat Framework initialized");
   }

   public static Identifier id(String path) {
      return Identifier.fromNamespaceAndPath("animecombat", path);
   }
}
