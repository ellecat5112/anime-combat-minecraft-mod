package dev.animecombat.client.mixin;

import dev.animecombat.mecha.MechEntity;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** A pilot sits inside the cockpit: hide them while they ride a closed frame. */
@Mixin(EntityRenderDispatcher.class)
abstract class MechPilotRenderMixin {
   @Inject(method = "shouldRender", at = @At("HEAD"), cancellable = true)
   private <E extends Entity> void animecombat$hidePilot(E entity, Frustum frustum, double x, double y, double z, float partial,
      CallbackInfoReturnable<Boolean> cir) {
      if (entity.getVehicle() instanceof MechEntity m && m.def().hidePilot()) {
         cir.setReturnValue(false);
      }
   }
}
