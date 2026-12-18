package dev.animecombat.client.jjk;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

public final class RigAnim {
   private RigAnim() {
   }

   public static void apply(ModelPart p, String anim, float a, float phase, RigAnim.Frame s) {
      float pos = s.walkPos();
      float speed = Math.min(1.0F, s.walkSpeed());
      float t = s.age();
      switch (anim) {
         case "head":
            p.yRot = p.yRot + s.yRot() * (float) (Math.PI / 180.0) * a;
            p.xRot = p.xRot + s.xRot() * (float) (Math.PI / 180.0) * a;
            break;
         case "leg_l":
         case "leg_r":
            p.xRot = p.xRot + Mth.cos(pos * 0.6662F + (anim.equals("leg_r") ? (float) Math.PI : 0.0F) + phase) * 1.2F * speed * a;
            break;
         case "arm_l":
         case "arm_r":
            boolean right = anim.equals("arm_r");
            p.xRot = p.xRot + Mth.cos(pos * 0.6662F + (right ? 0.0F : (float) Math.PI) + phase) * 0.9F * speed * a;
            p.zRot = p.zRot + (right ? 1 : -1) * (Mth.cos(t * 0.09F + phase) * 0.05F + 0.05F);
            if (s.attack() > 0.0F) {
               p.xRot = p.xRot - Mth.sin(Mth.sqrt(s.attack()) * (float) Math.PI) * 1.6F * a * (right ? 1.0F : 0.5F);
            }
            break;
         case "wing_l":
         case "wing_r":
            float flap = Mth.sin(t * (s.airborne() ? 0.9F : 0.25F) + phase) * (s.airborne() ? 0.7F : 0.2F) * a;
            p.zRot = p.zRot + (anim.equals("wing_l") ? flap : -flap);
            break;
         case "tail":
            p.yRot = p.yRot + Mth.sin(t * 0.12F + phase) * 0.3F * a;
            p.xRot = p.xRot + Mth.cos(pos * 0.6662F) * 0.15F * speed * a;
            break;
         case "tentacle":
            p.xRot = p.xRot + Mth.sin(t * 0.13F + phase) * 0.3F * a;
            p.zRot = p.zRot + Mth.cos(t * 0.11F + phase * 1.3F) * 0.2F * a;
            break;
         case "sway":
            p.zRot = p.zRot + Mth.sin(t * 0.07F + phase) * 0.08F * a;
            break;
         case "bob":
            p.y = p.y + Mth.sin(t * 0.1F + phase) * 1.2F * a;
            break;
         case "spin":
            p.yRot += t * 0.08F * a;
            break;
         case "roll":
            p.zRot += t * 0.05F * a;
            break;
         case "hover":
            p.y = p.y + Mth.sin(t * 0.08F + phase) * 0.8F * a;
            p.yRot = p.yRot + Mth.sin(t * 0.03F + phase) * 0.25F * a;
            break;
         case "flicker": {
            float k = 1.0F + Mth.sin(t * 0.55F + phase) * 0.12F * a + Mth.sin(t * 1.3F + phase * 2.1F) * 0.06F * a;
            p.yScale *= k;
            p.xScale *= 2.0F - k;
            break;
         }
         case "wheel":
            p.xRot = p.xRot + pos * 1.6F * a;
            break;
         case "turret":
            p.yRot = p.yRot + s.yRot() * (float) (Math.PI / 180.0) * a;
            break;
         case "thrust": {
            float k = s.airborne() ? 1.0F + Mth.sin(t * 1.7F + phase) * 0.25F * a : 0.25F;
            p.xScale *= k;
            p.yScale *= k;
            p.zScale *= k;
            break;
         }
         case "rotor":
            p.yRot += t * 0.9F * a;
            break;
         case "breathe": {
            float k = 1.0F + Mth.sin(t * 0.08F + phase) * 0.03F * a;
            p.xScale *= k;
            p.zScale *= k;
         }
      }
   }

   public record Frame(float walkPos, float walkSpeed, float age, float yRot, float xRot, float attack, boolean airborne) {
   }
}
