package dev.animecombat.client.anim;

import dev.animecombat.client.vfx.VfxSettings;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Map.Entry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

/**
 * Cast poses: when an entity fires off an effect, its body acts it out. Each pose has a wind-up, a snap into
 * the strike (with a little overshoot), a hold while the effect plays, and a recovery back to the normal
 * animation. Works on players, the mod's humanoid characters and rigged models.
 */
public final class ActionPoses {
   private static final Map<Integer, ActionPoses.Playing> PLAYING = new HashMap<>();

   private ActionPoses() {
   }

   /** Joint angles in radians: arms, body, head and legs, x/y/z each. */
   public record Angles(
      float rax, float ray, float raz, float lax, float lay, float laz, float bx, float by, float hx, float rlx, float rlz, float llx, float llz
   ) {
      static final ActionPoses.Angles REST = new ActionPoses.Angles(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);

      ActionPoses.Angles lerp(ActionPoses.Angles o, float t) {
         return new ActionPoses.Angles(
            Mth.lerp(t, this.rax, o.rax),
            Mth.lerp(t, this.ray, o.ray),
            Mth.lerp(t, this.raz, o.raz),
            Mth.lerp(t, this.lax, o.lax),
            Mth.lerp(t, this.lay, o.lay),
            Mth.lerp(t, this.laz, o.laz),
            Mth.lerp(t, this.bx, o.bx),
            Mth.lerp(t, this.by, o.by),
            Mth.lerp(t, this.hx, o.hx),
            Mth.lerp(t, this.rlx, o.rlx),
            Mth.lerp(t, this.rlz, o.rlz),
            Mth.lerp(t, this.llx, o.llx),
            Mth.lerp(t, this.llz, o.llz)
         );
      }
   }

   /** A pose: where the body winds up to, where it strikes, and when (as fractions of the pose's length). */
   public record Pose(ActionPoses.Angles windup, ActionPoses.Angles strike, float windupEnd, float strikeEnd, float tremble, int minTicks, int maxTicks) {
   }

   private static final Map<String, ActionPoses.Pose> POSES = Map.of(
      "slash",
      new ActionPoses.Pose(
         new ActionPoses.Angles(-2.7F, 0.6F, 0.3F, 0.4F, 0, -0.2F, 0, 0.45F, -0.1F, -0.2F, 0, 0.3F, 0),
         new ActionPoses.Angles(-0.5F, -1.0F, -0.2F, 0.6F, 0, -0.3F, 0.15F, -0.55F, 0.1F, 0.35F, 0, -0.3F, 0),
         0.3F,
         0.45F,
         0.0F,
         8,
         14
      ),
      "thrust",
      new ActionPoses.Pose(
         new ActionPoses.Angles(0.6F, 0.4F, 0.1F, 0.6F, -0.4F, -0.1F, -0.1F, 0.5F, 0.1F, -0.3F, 0.1F, 0.3F, -0.1F),
         new ActionPoses.Angles(-1.6F, -0.2F, 0, -1.6F, 0.2F, 0, 0.2F, 0, -0.05F, 0.4F, 0.12F, -0.4F, -0.12F),
         0.35F,
         0.45F,
         0.04F,
         14,
         60
      ),
      "throw",
      new ActionPoses.Pose(
         new ActionPoses.Angles(-2.9F, 0.3F, 0.2F, -0.7F, -0.2F, 0, -0.1F, 0.5F, -0.1F, 0, 0, 0, 0),
         new ActionPoses.Angles(-1.25F, -0.3F, 0, 0.5F, 0, -0.1F, 0.18F, -0.4F, 0.05F, 0.3F, 0, -0.25F, 0),
         0.3F,
         0.42F,
         0.0F,
         8,
         14
      ),
      "cast",
      new ActionPoses.Pose(
         new ActionPoses.Angles(-0.9F, 0.2F, 0, -0.5F, 0.4F, 0, 0, 0.25F, 0.1F, 0, 0, 0, 0),
         new ActionPoses.Angles(-1.55F, -0.1F, 0, -1.2F, 0.75F, 0, 0.1F, -0.1F, 0, 0.25F, 0.08F, -0.25F, -0.08F),
         0.3F,
         0.42F,
         0.03F,
         12,
         40
      ),
      "sign",
      new ActionPoses.Pose(
         new ActionPoses.Angles(-0.6F, 0, 0.2F, -0.6F, 0, -0.2F, 0, 0, 0, 0, 0, 0, 0),
         new ActionPoses.Angles(-1.35F, -0.6F, 0, -1.35F, 0.6F, 0, 0.05F, 0, 0.2F, 0, 0.12F, 0, -0.12F),
         0.25F,
         0.35F,
         0.015F,
         20,
         50
      ),
      "power_up",
      new ActionPoses.Pose(
         new ActionPoses.Angles(-0.4F, 0, 0.3F, -0.4F, 0, -0.3F, 0.35F, 0, 0.4F, -0.2F, 0.05F, -0.2F, -0.05F),
         new ActionPoses.Angles(0.25F, 0, 1.05F, 0.25F, 0, -1.05F, -0.2F, 0, -0.45F, 0, 0.22F, 0, -0.22F),
         0.35F,
         0.45F,
         0.06F,
         18,
         40
      ),
      "slam",
      new ActionPoses.Pose(
         new ActionPoses.Angles(-3.0F, -0.15F, 0.1F, -3.0F, 0.15F, -0.1F, -0.25F, 0, -0.3F, 0, 0, 0, 0),
         new ActionPoses.Angles(-0.35F, 0, 0.1F, -0.35F, 0, -0.1F, 0.5F, 0, 0.3F, -0.5F, 0.15F, 0.3F, -0.15F),
         0.4F,
         0.5F,
         0.0F,
         12,
         20
      )
   );

   /** Starts a pose on an entity; {@code ticks} is how long its effect runs. */
   public static void play(int entityId, String pose, int ticks) {
      ActionPoses.Pose p = POSES.get(pose);
      Minecraft mc = Minecraft.getInstance();
      if (p != null && mc.level != null && VfxSettings.poses()) {
         Entity e = mc.level.getEntity(entityId);
         if (e != null) {
            int len = Math.clamp(ticks, p.minTicks(), p.maxTicks());
            PLAYING.put(entityId, new ActionPoses.Playing(p, e.tickCount, len));
         }
      }
   }

   public static void tick(Minecraft mc) {
      if (mc.level == null) {
         PLAYING.clear();
      } else {
         Iterator<Entry<Integer, ActionPoses.Playing>> it = PLAYING.entrySet().iterator();

         while (it.hasNext()) {
            Entry<Integer, ActionPoses.Playing> e = it.next();
            Entity entity = mc.level.getEntity(e.getKey());
            if (entity == null || !entity.isAlive() || entity.tickCount > e.getValue().start + e.getValue().length + 1) {
               it.remove();
            }
         }
      }
   }

   public static void clear() {
      PLAYING.clear();
   }

   /** The pose's angles right now and how strongly to blend them in (0 = not posing). */
   public static ActionPoses.Sample sample(int entityId, float ageInTicks) {
      ActionPoses.Playing p = PLAYING.get(entityId);
      if (p == null) {
         return null;
      } else {
         float t = (ageInTicks - p.start) / p.length;
         if (!(t < 0.0F) && !(t >= 1.0F)) {
            ActionPoses.Pose pose = p.pose;
            ActionPoses.Angles a;
            if (t < pose.windupEnd()) {
               a = ActionPoses.Angles.REST.lerp(pose.windup(), easeInOut(t / pose.windupEnd()));
            } else if (t < pose.strikeEnd()) {
               a = pose.windup().lerp(pose.strike(), easeOutBack((t - pose.windupEnd()) / (pose.strikeEnd() - pose.windupEnd())));
            } else {
               a = pose.strike();
            }

            float weight = t > 0.78F ? easeInOut((1.0F - t) / 0.22F) : Math.min(1.0F, t * 8.0F);
            float tremble = pose.tremble() * Mth.sin(ageInTicks * 2.9F) * (t > pose.windupEnd() ? 1.0F : 0.3F);
            return new ActionPoses.Sample(a, weight, tremble);
         } else {
            return null;
         }
      }
   }

   public static void apply(HumanoidModel<?> model, int entityId, float ageInTicks) {
      ActionPoses.Sample s = sample(entityId, ageInTicks);
      if (s != null) {
         ActionPoses.Angles a = s.angles();
         float w = s.weight();
         blend(model.rightArm, a.rax() + s.tremble(), a.ray(), a.raz(), w);
         blend(model.leftArm, a.lax() - s.tremble(), a.lay(), a.laz(), w);
         model.body.xRot = Mth.lerp(w, model.body.xRot, a.bx());
         model.body.yRot = Mth.lerp(w, model.body.yRot, a.by());
         model.head.xRot = model.head.xRot + a.hx() * w;
         model.rightLeg.xRot = Mth.lerp(w * 0.8F, model.rightLeg.xRot, a.rlx());
         model.rightLeg.zRot = Mth.lerp(w, model.rightLeg.zRot, a.rlz());
         model.leftLeg.xRot = Mth.lerp(w * 0.8F, model.leftLeg.xRot, a.llx());
         model.leftLeg.zRot = Mth.lerp(w, model.leftLeg.zRot, a.llz());
         // arms hang off the body: follow its twist so the swing reads as one motion
         float twist = a.by() * w;
         model.rightArm.z = model.rightArm.z + Mth.sin(twist) * 5.0F;
         model.leftArm.z = model.leftArm.z - Mth.sin(twist) * 5.0F;
      }
   }

   private static void blend(ModelPart p, float x, float y, float z, float w) {
      p.xRot = Mth.lerp(w, p.xRot, x);
      p.yRot = Mth.lerp(w, p.yRot, y);
      p.zRot = Mth.lerp(w, p.zRot, z);
   }

   static float easeInOut(float t) {
      t = Math.clamp(t, 0.0F, 1.0F);
      return t * t * (3.0F - 2.0F * t);
   }

   static float easeOutBack(float t) {
      t = Math.clamp(t, 0.0F, 1.0F);
      float c1 = 1.70158F;
      float c3 = c1 + 1.0F;
      float u = t - 1.0F;
      return 1.0F + c3 * u * u * u + c1 * u * u;
   }

   public record Sample(ActionPoses.Angles angles, float weight, float tremble) {
   }

   private record Playing(ActionPoses.Pose pose, int start, int length) {
   }
}
