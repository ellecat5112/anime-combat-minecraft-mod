package dev.animecombat.client.jjk;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.animecombat.AnimeCombat;
import dev.animecombat.jjk.CharacterDef;
import dev.animecombat.jjk.JjkContent;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import net.minecraft.client.core.registries.BuiltInClientRegistries;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider.Context;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Mob;

public final class JjkRenderers {
   private JjkRenderers() {
   }

   public static void register() {
      JjkContent.types().forEach((id, type) -> {
         CharacterDef def = JjkContent.characters().get(id);
         EntityRendererProvider provider = def.humanoid() ? ctx -> new JjkRenderers.Humanoid(ctx, def) : ctx -> new JjkRenderers.Rigged(ctx, def, loadRig(def));
         EntityRenderers.register(BuiltInClientRegistries.ENTITY_RENDERER, type, provider);
      });
   }

   static Identifier texture(CharacterDef def) {
      return Identifier.fromNamespaceAndPath(def.ns(), "textures/entity/" + def.rig() + ".png");
   }

   private static JsonObject loadRig(CharacterDef def) {
      String path = "/assets/" + def.ns() + "/rigs/" + def.rig() + ".json";

      try {
         JsonObject var3;
         try (InputStream in = JjkRenderers.class.getResourceAsStream(path)) {
            if (in == null) {
               throw new IllegalStateException("missing rig " + path);
            }

            var3 = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
         }

         return var3;
      } catch (IOException var7) {
         throw new IllegalStateException("cannot read rig " + path, var7);
      }
   }

   private static void extract(Mob entity, CharacterRenderState state, float partialTicks) {
      state.clock = (entity.tickCount + partialTicks) / 20.0F;
      state.airborne = !entity.onGround() && entity.isNoGravity();
      state.entityId = entity.getId();
   }

   static {
      AnimeCombat.LOGGER.debug("JJK renderers ready");
   }

   static final class Humanoid extends HumanoidMobRenderer<Mob, CharacterRenderState, HumanoidModel<CharacterRenderState>> {
      private final CharacterDef def;
      private final Identifier texture;
      private final HumanoidModel<CharacterRenderState> classic;
      private final HumanoidModel<CharacterRenderState> slim;

      Humanoid(Context ctx, CharacterDef def) {
         super(ctx, mesh(def.slim()), 0.5F * def.scale());
         this.def = def;
         this.texture = JjkRenderers.texture(def);
         this.classic = def.slim() ? mesh(false) : (HumanoidModel)this.model;
         this.slim = def.slim() ? (HumanoidModel)this.model : mesh(true);
      }

      // tens of thousands of character types share two baked meshes: a model is posed from the render state each time
      // it is drawn, so sharing is as safe as the many mobs of one type sharing their renderer's model
      private static HumanoidModel<CharacterRenderState> sharedClassic;
      private static HumanoidModel<CharacterRenderState> sharedSlim;

      private static HumanoidModel<CharacterRenderState> mesh(boolean slimArms) {
         if (slimArms) {
            if (sharedSlim == null) {
               sharedSlim = new HumanoidModel(LayerDefinition.create(PlayerModel.createMesh(CubeDeformation.NONE, true), 64, 64).bakeRoot());
            }
            return sharedSlim;
         }
         if (sharedClassic == null) {
            sharedClassic = new HumanoidModel(LayerDefinition.create(PlayerModel.createMesh(CubeDeformation.NONE, false), 64, 64).bakeRoot());
         }
         return sharedClassic;
      }

      private boolean pickModel() {
         SkinFolder.Skin custom = SkinFolder.skin(this.def.id());
         boolean slimArms = custom != null ? custom.slim() : this.def.slim();
         this.model = slimArms ? this.slim : this.classic;
         return slimArms;
      }

      public CharacterRenderState createRenderState() {
         return new CharacterRenderState();
      }

      public void extractRenderState(Mob entity, CharacterRenderState state, float partialTicks) {
         boolean slimArms = this.pickModel();
         super.extractRenderState(entity, state, partialTicks);
         JjkRenderers.extract(entity, state, partialTicks);
         state.slim = slimArms;
      }

      public Identifier getTextureLocation(CharacterRenderState state) {
         Identifier custom = SkinFolder.texture(this.def.id());
         return custom != null ? custom : this.texture;
      }

      protected void scale(CharacterRenderState state, PoseStack pose) {
         pose.scale(this.def.scale() * 0.9375F, this.def.scale() * 0.9375F, this.def.scale() * 0.9375F);
      }
   }

   static final class Rigged extends MobRenderer<Mob, CharacterRenderState, RigModel> {
      private final CharacterDef def;
      private final Identifier texture;

      Rigged(Context ctx, CharacterDef def, JsonObject rig) {
         super(ctx, RigModel.build(rig), rig.has("shadow") ? rig.get("shadow").getAsFloat() : 0.5F * def.width());
         this.def = def;
         this.texture = JjkRenderers.texture(def);
      }

      public CharacterRenderState createRenderState() {
         return new CharacterRenderState();
      }

      public void extractRenderState(Mob entity, CharacterRenderState state, float partialTicks) {
         super.extractRenderState(entity, state, partialTicks);
         HumanoidMobRenderer.extractHumanoidRenderState(entity, state, partialTicks, this.itemModelResolver);
         JjkRenderers.extract(entity, state, partialTicks);
      }

      public Identifier getTextureLocation(CharacterRenderState state) {
         return this.texture;
      }

      protected void scale(CharacterRenderState state, PoseStack pose) {
         pose.scale(this.def.scale(), this.def.scale(), this.def.scale());
      }
   }
}
