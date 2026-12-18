package dev.animecombat.client.mixin;

import dev.animecombat.client.vfx.CameraFeedback;
import net.minecraft.client.Camera;
import net.minecraft.client.DeltaTracker;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin({Camera.class})
abstract class CameraMixin {
   @Shadow
   protected abstract void setRotation(float var1, float var2);

   @Shadow
   public abstract float yRot();

   @Shadow
   public abstract float xRot();

   @Inject(
      method = {"update"},
      at = {@At("TAIL")}
   )
   private void animecombat$shake(DeltaTracker delta, CallbackInfo ci) {
      float[] o = CameraFeedback.rotationOffset(delta.getGameTimeDeltaPartialTick(false));
      if (o != null) {
         this.setRotation(this.yRot() + o[0], this.xRot() + o[1]);
      }
   }

   @Inject(
      method = {"calculateFov"},
      at = {@At("RETURN")},
      cancellable = true
   )
   private void animecombat$fovPunch(float partialTick, CallbackInfoReturnable<Float> cir) {
      float mult = CameraFeedback.fovMultiplier();
      if (mult != 1.0F) {
         cir.setReturnValue(cir.getReturnValueF() * mult);
      }
   }
}
