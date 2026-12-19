package dev.animecombat.client;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import dev.animecombat.AnimeCombat;
import dev.animecombat.client.fx.FxParticle;
import dev.animecombat.client.hud.CombatHud;
import dev.animecombat.client.jjk.JjkRenderers;
import dev.animecombat.client.jjk.SkinFolder;
import dev.animecombat.client.look.LookLayer;
import dev.animecombat.client.screen.SkinsScreen;
import dev.animecombat.client.vfx.ScreenFx;
import dev.animecombat.client.vfx.VfxCommand;
import dev.animecombat.client.vfx.VfxDispatcher;
import dev.animecombat.client.vfx.VfxRegistry;
import dev.animecombat.naruto.NinjaTools;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.command.v2.ClientCommands;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.EndTick;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents.Disconnect;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityRenderLayerRegistrationCallback;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.fabricmc.fabric.api.resource.v1.ResourceLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.core.registries.BuiltInClientRegistries;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.server.packs.PackType;

public final class AnimeCombatClient implements ClientModInitializer {
   private static void registerLooks() {
      LivingEntityRenderLayerRegistrationCallback.EVENT.register((LivingEntityRenderLayerRegistrationCallback)(type, renderer, helper, ctx) -> {
         if (renderer.getModel() instanceof HumanoidModel && renderer.createRenderState() instanceof HumanoidRenderState) {
            helper.register(new LookLayer(renderer));
         }
      });
   }

   public void onInitializeClient() {
      KeyBindings.register();
      FxParticle.register();
      EntityRenderers.register(BuiltInClientRegistries.ENTITY_RENDERER, NinjaTools.THROWN_TOOL, ThrownItemRenderer::new);
      JjkRenderers.register();
      SkinFolder.init();
      registerLooks();
      ClientCommandRegistrationCallback.EVENT
         .register(
            (ClientCommandRegistrationCallback)(dispatcher, ctx) -> dispatcher.register(
               (LiteralArgumentBuilder)ClientCommands.literal("jjkskins").executes(c -> {
                  Minecraft mc = Minecraft.getInstance();
                  mc.execute(() -> mc.gui.setScreen(new SkinsScreen(null)));
                  return 1;
               })
            )
         );
      ClientCommandRegistrationCallback.EVENT.register((ClientCommandRegistrationCallback)(dispatcher, ctx) -> VfxCommand.register(dispatcher));
      ClientNetworking.register();
      ResourceLoader.get(PackType.CLIENT_RESOURCES).registerReloadListener(AnimeCombat.id("vfx"), new VfxRegistry());
      HudElementRegistry.addFirst(AnimeCombat.id("screen_fx"), new ScreenFx());
      HudElementRegistry.attachElementAfter(VanillaHudElements.HOTBAR, AnimeCombat.id("combat_hud"), new CombatHud());
      ClientTickEvents.END_CLIENT_TICK.register((EndTick)client -> {
         KeyBindings.tick(client);
         ClientState.tick();
         VfxDispatcher.tick(client);
         SkinFolder.tick(client);
      });
      ClientPlayConnectionEvents.DISCONNECT.register((Disconnect)(handler, client) -> {
         ClientState.reset();
         VfxDispatcher.clear();
      });
   }
}
