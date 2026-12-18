package dev.animecombat.client.mecha;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.animecombat.client.jjk.CharacterRenderState;
import dev.animecombat.client.jjk.RigModel;
import dev.animecombat.mecha.MechDef;
import dev.animecombat.mecha.MechEntity;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import net.minecraft.client.renderer.entity.EntityRendererProvider.Context;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.Identifier;

/** Draws a mech from its rig (assets/<ns>/rigs/<id>.json), the same format as the character rigs. */
public final class MechRenderer extends MobRenderer<MechEntity, CharacterRenderState, RigModel> {
   private final MechDef def;
   private final Identifier texture;

   public MechRenderer(Context ctx, MechDef def) {
      this(ctx, def, rig(def));
   }

   private MechRenderer(Context ctx, MechDef def, JsonObject rig) {
      super(ctx, RigModel.build(rig), rig.has("shadow") ? rig.get("shadow").getAsFloat() : 0.6F * def.width());
      this.def = def;
      this.texture = Identifier.fromNamespaceAndPath(def.ns(), "textures/entity/" + def.id() + ".png");
   }

   static JsonObject rig(MechDef def) {
      String path = "/assets/" + def.ns() + "/rigs/" + def.id() + ".json";
      try (InputStream in = MechRenderer.class.getResourceAsStream(path)) {
         if (in == null) {
            throw new IllegalStateException("missing mech rig " + path);
         }
         return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
      } catch (Exception ex) {
         throw new IllegalStateException("cannot read mech rig " + path, ex);
      }
   }

   @Override
   public CharacterRenderState createRenderState() {
      return new CharacterRenderState();
   }

   @Override
   public void extractRenderState(MechEntity entity, CharacterRenderState state, float partialTicks) {
      super.extractRenderState(entity, state, partialTicks);
      state.clock = (entity.tickCount + partialTicks) / 20.0F;
      state.airborne = !entity.onGround();
      state.entityId = entity.getId();
      if (entity.boosting()) {
         state.walkAnimationSpeed = Math.max(state.walkAnimationSpeed, 1.0F);
      }
   }

   @Override
   public Identifier getTextureLocation(CharacterRenderState state) {
      return this.texture;
   }

   @Override
   protected void scale(CharacterRenderState state, PoseStack pose) {
      pose.scale(this.def.scale(), this.def.scale(), this.def.scale());
   }
}
