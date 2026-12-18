package dev.animecombat.client.look;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.animecombat.client.jjk.RigAnim;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;

public final class AttachedModel extends HumanoidModel<HumanoidRenderState> {
   static final Set<String> ANCHORS = Set.of("head", "body", "right_arm", "left_arm", "right_leg", "left_leg");
   private final List<AttachedModel.Bone> bones;

   private AttachedModel(ModelPart root, List<AttachedModel.Bone> bones) {
      super(root);
      this.bones = bones;
   }

   public static AttachedModel build(JsonObject rig) {
      JsonArray tex = rig.getAsJsonArray("texture");
      MeshDefinition mesh = new MeshDefinition();
      PartDefinition root = mesh.getRoot();
      Map<String, PartDefinition> parts = new HashMap<>();
      Map<String, String> parents = new HashMap<>();
      Map<String, JsonObject> defs = new HashMap<>();
      List<String> order = new ArrayList<>();

      for (JsonElement e : rig.getAsJsonArray("bones")) {
         JsonObject b = e.getAsJsonObject();
         String name = b.get("name").getAsString();
         String parentName = b.has("parent") ? b.get("parent").getAsString() : null;
         if (parentName == null && !ANCHORS.contains(name)) {
            throw new IllegalArgumentException("attached rig: top bone " + name + " is not a body part");
         }

         PartDefinition parent = parentName == null ? root : parts.get(parentName);
         if (parent == null) {
            throw new IllegalArgumentException("attached rig: bone " + name + " precedes its parent");
         }

         CubeListBuilder cubes = CubeListBuilder.create();
         if (b.has("cubes")) {
            for (JsonElement ce : b.getAsJsonArray("cubes")) {
               JsonObject c = ce.getAsJsonObject();
               JsonArray from = c.getAsJsonArray("from");
               JsonArray size = c.getAsJsonArray("size");
               JsonArray uv = c.getAsJsonArray("uv");
               cubes.texOffs(uv.get(0).getAsInt(), uv.get(1).getAsInt());
               if (c.has("mirror") && c.get("mirror").getAsBoolean()) {
                  cubes.mirror();
               }

               cubes.addBox(
                  from.get(0).getAsFloat(),
                  from.get(1).getAsFloat(),
                  from.get(2).getAsFloat(),
                  size.get(0).getAsFloat(),
                  size.get(1).getAsFloat(),
                  size.get(2).getAsFloat(),
                  new CubeDeformation(c.has("inflate") ? c.get("inflate").getAsFloat() : 0.0F)
               );
               cubes.mirror(false);
            }
         }

         JsonArray pivot = b.getAsJsonArray("pivot");
         JsonArray rot = b.has("rot") ? b.getAsJsonArray("rot") : null;
         PartPose pose = PartPose.offsetAndRotation(
            pivot.get(0).getAsFloat(),
            pivot.get(1).getAsFloat(),
            pivot.get(2).getAsFloat(),
            rot == null ? 0.0F : rot.get(0).getAsFloat() * (float) (Math.PI / 180.0),
            rot == null ? 0.0F : rot.get(1).getAsFloat() * (float) (Math.PI / 180.0),
            rot == null ? 0.0F : rot.get(2).getAsFloat() * (float) (Math.PI / 180.0)
         );
         parts.put(name, parent.addOrReplaceChild(name, cubes, pose));
         parents.put(name, parentName);
         defs.put(name, b);
         order.add(name);
      }

      PartPose[] vanilla = new PartPose[]{
         PartPose.ZERO,
         PartPose.ZERO,
         PartPose.offset(-5.0F, 2.0F, 0.0F),
         PartPose.offset(5.0F, 2.0F, 0.0F),
         PartPose.offset(-1.9F, 12.0F, 0.0F),
         PartPose.offset(1.9F, 12.0F, 0.0F)
      };
      String[] names = new String[]{"head", "body", "right_arm", "left_arm", "right_leg", "left_leg"};

      for (int i = 0; i < names.length; i++) {
         if (!parts.containsKey(names[i])) {
            parts.put(names[i], root.addOrReplaceChild(names[i], CubeListBuilder.create(), vanilla[i]));
         }
      }

      if (!parents.containsKey("hat")) {
         parts.get("head").addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
      }

      ModelPart baked = LayerDefinition.create(mesh, tex.get(0).getAsInt(), tex.get(1).getAsInt()).bakeRoot();
      List<AttachedModel.Bone> bones = new ArrayList<>();

      for (String namex : order) {
         JsonObject bx = defs.get(namex);
         String anim = bx.has("anim") ? bx.get("anim").getAsString() : "none";
         if (!anim.equals("none") && !ANCHORS.contains(namex)) {
            List<String> chain = new ArrayList<>();

            for (String n = namex; n != null; n = parents.get(n)) {
               chain.add(0, n);
            }

            ModelPart p = baked;

            for (String n : chain) {
               p = p.getChild(n);
            }

            bones.add(new AttachedModel.Bone(p, anim, bx.has("amp") ? bx.get("amp").getAsFloat() : 1.0F, bx.has("phase") ? bx.get("phase").getAsFloat() : 0.0F));
         }
      }

      return new AttachedModel(baked, bones);
   }

   public void setupAnim(HumanoidRenderState s) {
      super.setupAnim(s);
      if (!this.bones.isEmpty()) {
         RigAnim.Frame f = new RigAnim.Frame(
            s.walkAnimationPos, s.walkAnimationSpeed, s.ageInTicks, s.yRot, s.xRot, s.swingAnimation, s.isFallFlying || s.swimAmount > 0.0F
         );

         for (AttachedModel.Bone b : this.bones) {
            RigAnim.apply(b.part(), b.anim(), b.amp(), b.phase(), f);
         }
      }
   }

   private record Bone(ModelPart part, String anim, float amp, float phase) {
   }
}
