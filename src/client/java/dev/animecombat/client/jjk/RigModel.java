package dev.animecombat.client.jjk;

import com.google.gson.JsonArray;
import dev.animecombat.client.anim.ActionPoses;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;

public class RigModel extends EntityModel<CharacterRenderState> {
   private final List<RigModel.Bone> bones;

   private RigModel(ModelPart root, List<RigModel.Bone> bones) {
      super(root);
      this.bones = bones;
   }

   public static RigModel build(JsonObject rig) {
      JsonArray tex = rig.getAsJsonArray("texture");
      MeshDefinition mesh = new MeshDefinition();
      PartDefinition root = mesh.getRoot();
      Map<String, PartDefinition> parts = new HashMap<>();
      Map<String, JsonObject> defs = new HashMap<>();
      List<String> order = new ArrayList<>();

      for (JsonElement e : rig.getAsJsonArray("bones")) {
         JsonObject b = e.getAsJsonObject();
         String name = b.get("name").getAsString();
         defs.put(name, b);
         order.add(name);
         PartDefinition parent = b.has("parent") ? parts.get(b.get("parent").getAsString()) : root;
         if (parent == null) {
            throw new IllegalArgumentException("rig bone " + name + " precedes its parent");
         }

         CubeListBuilder cubes = CubeListBuilder.create();
         if (b.has("cubes")) {
            for (JsonElement ce : b.getAsJsonArray("cubes")) {
               JsonObject c = ce.getAsJsonObject();
               JsonArray from = c.getAsJsonArray("from");
               JsonArray size = c.getAsJsonArray("size");
               JsonArray uv = c.getAsJsonArray("uv");
               float inflate = c.has("inflate") ? c.get("inflate").getAsFloat() : 0.0F;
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
                  new CubeDeformation(inflate)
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
      }

      ModelPart baked = LayerDefinition.create(mesh, tex.get(0).getAsInt(), tex.get(1).getAsInt()).bakeRoot();
      List<RigModel.Bone> bones = new ArrayList<>();

      for (String namex : order) {
         JsonObject bx = defs.get(namex);
         String anim = bx.has("anim") ? bx.get("anim").getAsString() : "none";
         if (!anim.equals("none")) {
            bones.add(
               new RigModel.Bone(
                  find(baked, namex, defs), anim, bx.has("amp") ? bx.get("amp").getAsFloat() : 1.0F, bx.has("phase") ? bx.get("phase").getAsFloat() : 0.0F
               )
            );
         }
      }

      return new RigModel(baked, bones);
   }

   private static ModelPart find(ModelPart root, String name, Map<String, JsonObject> defs) {
      List<String> chain = new ArrayList<>();
      String n = name;

      while (n != null) {
         chain.add(0, n);
         n = defs.get(n).has("parent") ? defs.get(n).get("parent").getAsString() : null;
      }

      ModelPart p = root;

      for (String nx : chain) {
         p = p.getChild(nx);
      }

      return p;
   }

   public void setupAnim(CharacterRenderState s) {
      super.setupAnim(s);
      RigAnim.Frame f = new RigAnim.Frame(s.walkAnimationPos, s.walkAnimationSpeed, s.ageInTicks, s.yRot, s.xRot, s.swingAnimation, s.airborne);

      ActionPoses.Sample pose = ActionPoses.sample(s.entityId, s.ageInTicks);

      for (RigModel.Bone b : this.bones) {
         RigAnim.apply(b.part(), b.anim(), b.amp(), b.phase(), f);
         RigAnim.pose(b.part(), b.anim(), pose);
      }
   }

   private record Bone(ModelPart part, String anim, float amp, float phase) {
   }
}
