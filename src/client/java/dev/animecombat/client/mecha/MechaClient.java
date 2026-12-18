package dev.animecombat.client.mecha;

import dev.animecombat.AnimeCombat;
import dev.animecombat.mecha.MechContent;
import dev.animecombat.mecha.MechDef;
import dev.animecombat.mecha.MechEntity;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.Minecraft;
import net.minecraft.client.core.registries.BuiltInClientRegistries;
import net.minecraft.client.renderer.entity.EntityRenderers;

public final class MechaClient implements ClientModInitializer {
   @Override
   public void onInitializeClient() {
      MechContent.types().forEach((id, type) -> {
         MechDef def = MechContent.def(type);
         EntityRenderers.register(BuiltInClientRegistries.ENTITY_RENDERER, type, ctx -> new MechRenderer(ctx, def));
      });
      var serverAscend = MechEntity.ASCEND;
      var serverDescend = MechEntity.DESCEND;
      MechEntity.ASCEND = p -> p.level().isClientSide() ? p == Minecraft.getInstance().player && Minecraft.getInstance().options.keyJump.isDown()
         : serverAscend.test(p);
      MechEntity.DESCEND = p -> p.level().isClientSide() ? p == Minecraft.getInstance().player && Minecraft.getInstance().options.keySprint.isDown()
         : serverDescend.test(p);
      HudElementRegistry.attachElementAfter(VanillaHudElements.HOTBAR, AnimeCombat.id("mech_hud"), new MechHud());
   }
}
