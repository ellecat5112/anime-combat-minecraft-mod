package dev.animecombat.client.jjk;

import dev.animecombat.client.anim.ActionPoses;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;

/**
 * Procedural bone animation for rigged characters, creatures and vehicles. Motions are layered: a base cycle
 * (walk, flap, sway), secondary motion that lags behind it (tails, tentacles, capes), idle life (breathing,
 * glances) and attacks with anticipation, a snap and follow-through.
 */
public final class RigAnim {
   private RigAnim() {
   }

   /** Attack curve: pull back for the first quarter, snap through with a little overshoot, then settle. */
   static float attackCurve(float attack) {
      if (attack <= 0.0F) {
         return 0.0F;
      } else if (attack < 0.25F) {
         return -0.35F * Mth.sin(attack / 0.25F * (float) (Math.PI / 2));
      } else {
         float u = (attack - 0.25F) / 0.75F;
         return Mth.sin(Mth.sqrt(u) * (float) Math.PI) * 1.1F - 0.35F * (1.0F - u) * (1.0F - u);
      }
   }

   public static void apply(ModelPart p, String anim, float a, float phase, RigAnim.Frame s) {
      float pos = s.walkPos();
      float speed = Math.min(1.0F, s.walkSpeed());
      float t = s.age();
      float idle = 1.0F - speed;
      switch (anim) {
         case "head": {
            p.yRot = p.yRot + s.yRot() * (float) (Math.PI / 180.0) * a;
            p.xRot = p.xRot + s.xRot() * (float) (Math.PI / 180.0) * a;
            // idle glances and a nod in time with the stride
            p.yRot = p.yRot + Mth.sin(t * 0.021F + phase) * Mth.sin(t * 0.007F) * 0.18F * idle * a;
            p.xRot = p.xRot + Mth.cos(pos * 1.3324F) * 0.05F * speed * a + Mth.sin(t * 0.08F) * 0.02F * idle * a;
            break;
         }
         case "leg_l":
         case "leg_r": {
            boolean r = anim.equals("leg_r");
            if (s.airborne()) {
               // tuck for the jump, one leg ahead of the other
               p.xRot = p.xRot + (r ? -0.55F : 0.25F) * a;
            } else {
               p.xRot = p.xRot + Mth.cos(pos * 0.6662F + (r ? (float) Math.PI : 0.0F) + phase) * 1.2F * speed * a;
            }
            break;
         }
         case "arm_l":
         case "arm_r": {
            boolean right = anim.equals("arm_r");
            float swing = Mth.cos(pos * 0.6662F + (right ? 0.0F : (float) Math.PI) + phase) * 0.9F * speed * a;
            p.xRot += swing;
            // breathing sway when standing, arms flung back in the air
            p.zRot = p.zRot + (right ? 1 : -1) * (Mth.cos(t * 0.09F + phase) * 0.05F + 0.05F + (s.airborne() ? 0.35F : 0.0F)) * a;
            if (s.airborne()) {
               p.xRot -= 0.4F * a;
            }

            if (s.attack() > 0.0F) {
               float k = attackCurve(s.attack());
               p.xRot = p.xRot - k * 1.7F * a * (right ? 1.0F : 0.45F);
               p.yRot = p.yRot + k * (right ? -0.45F : 0.2F) * a;
            }
            break;
         }
         case "wing_l":
         case "wing_r": {
            boolean left = anim.equals("wing_l");
            float rate = s.airborne() ? 0.9F : 0.22F;
            float raw = Mth.sin(t * rate + phase);
            // a strong, quick downstroke and a slower recovery
            float shaped = Math.signum(raw) * (float)Math.pow(Math.abs(raw), 0.6);
            float flap = shaped * (s.airborne() ? 0.75F : 0.18F) * a;
            p.zRot += left ? flap : -flap;
            // folded back a little on the ground, swept forward on the downstroke in flight
            p.yRot = p.yRot + (left ? -1 : 1) * (s.airborne() ? shaped * 0.15F : 0.12F) * a;
            break;
         }
         case "tail": {
            // a travelling wave: each bone's phase lags behind its parent, so the tip whips
            float amp = 0.3F + 0.25F * speed;
            p.yRot = p.yRot + (Mth.sin(t * 0.12F + phase) + 0.3F * Mth.sin(t * 0.31F + phase * 1.7F)) * amp * a;
            p.xRot = p.xRot + (Mth.cos(pos * 0.6662F) * 0.15F * speed + Mth.sin(t * 0.07F + phase) * 0.05F) * a;
            break;
         }
         case "tentacle":
            p.xRot = p.xRot + (Mth.sin(t * 0.13F + phase) * 0.3F + Mth.sin(t * 0.37F + phase * 2.3F) * 0.08F) * a;
            p.zRot = p.zRot + (Mth.cos(t * 0.11F + phase * 1.3F) * 0.2F + Mth.cos(t * 0.29F + phase) * 0.06F) * a;
            if (s.attack() > 0.0F) {
               p.xRot = p.xRot - attackCurve(s.attack()) * 0.8F * a;
            }
            break;
         case "sway":
            p.zRot = p.zRot + (Mth.sin(t * 0.07F + phase) * 0.08F + Mth.sin(t * 0.19F + phase) * 0.02F) * a;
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
            // bank into the direction of travel
            p.zRot = p.zRot + Mth.sin(t * 0.05F + phase) * 0.06F * a + speed * 0.12F * a;
            p.xRot = p.xRot + speed * 0.2F * a;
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
            float k = s.airborne() ? 1.0F + Mth.sin(t * 1.7F + phase) * 0.25F * a + Mth.sin(t * 4.3F) * 0.08F * a : 0.25F;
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
            p.yScale *= 1.0F + (k - 1.0F) * 0.4F;
            break;
         }
         case "cape": {
            // hangs, lifts and flutters with speed
            float lift = 0.12F + speed * 0.9F + (s.airborne() ? 0.35F : 0.0F);
            p.xRot = p.xRot + (lift + Mth.sin(t * 0.25F + phase) * (0.04F + speed * 0.12F)) * a;
            p.zRot = p.zRot + Mth.sin(t * 0.17F + phase) * 0.04F * a;
            break;
         }
         case "jaw":
            p.xRot = p.xRot + (Mth.sin(t * 0.05F + phase) * 0.04F + 0.05F + Math.max(0.0F, attackCurve(s.attack())) * 0.6F) * a;
            break;
         case "pulse": {
            float k = 1.0F + (Mth.sin(t * 0.2F + phase) * 0.5F + 0.5F) * 0.15F * a;
            p.xScale *= k;
            p.yScale *= k;
            p.zScale *= k;
            break;
         }
         case "float":
            p.y = p.y + Mth.sin(t * 0.06F + phase) * 1.6F * a;
            p.yRot = p.yRot + t * 0.02F * a;
            p.xRot = p.xRot + Mth.sin(t * 0.045F + phase) * 0.1F * a;
      }
   }

   /** Lays a cast pose over a rigged bone (arms, head, legs), relative to the bone's rest pose. */
   public static void pose(ModelPart p, String anim, ActionPoses.Sample s) {
      if (s != null) {
         ActionPoses.Angles a = s.angles();
         float w = s.weight();
         switch (anim) {
            case "arm_r":
               p.xRot = p.xRot + (a.rax() + s.tremble()) * w;
               p.yRot = p.yRot + a.ray() * w;
               p.zRot = p.zRot + a.raz() * w;
               break;
            case "arm_l":
               p.xRot = p.xRot + (a.lax() - s.tremble()) * w;
               p.yRot = p.yRot + a.lay() * w;
               p.zRot = p.zRot + a.laz() * w;
               break;
            case "head":
               p.xRot = p.xRot + a.hx() * w;
               break;
            case "leg_r":
               p.xRot = p.xRot + a.rlx() * w * 0.8F;
               p.zRot = p.zRot + a.rlz() * w;
               break;
            case "leg_l":
               p.xRot = p.xRot + a.llx() * w * 0.8F;
               p.zRot = p.zRot + a.llz() * w;
         }
      }
   }

   public record Frame(float walkPos, float walkSpeed, float age, float yRot, float xRot, float attack, boolean airborne) {
   }
}
