package dev.animecombat.client.mixin;

import dev.animecombat.client.anim.ActionPoses;
import dev.animecombat.client.jjk.CharacterRenderState;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Layers cast poses over the vanilla humanoid animation for players and the mod's characters. */
@Mixin({HumanoidModel.class})
abstract class HumanoidModelMixin {
   @Inject(
      method = {"setupAnim(Lnet/minecraft/client/renderer/entity/state/HumanoidRenderState;)V"},
      at = {@At("TAIL")}
   )
   private void animecombat$castPose(HumanoidRenderState state, CallbackInfo ci) {
      int id;
      if (state instanceof AvatarRenderState a) {
         id = a.id;
      } else {
         if (!(state instanceof CharacterRenderState c)) {
            return;
         }

         id = c.entityId;
      }

      ActionPoses.apply((HumanoidModel<?>)(Object)this, id, state.ageInTicks);
   }
}
