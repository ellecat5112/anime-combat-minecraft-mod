package dev.animecombat.client.look;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.animecombat.client.jjk.CharacterRenderState;
import dev.animecombat.client.vfx.ModeAuras;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

public final class LookLayer<S extends HumanoidRenderState, M extends HumanoidModel<S>> extends RenderLayer<S, M> {
   private static final int FULL_BRIGHT = 15728880;
   private static final Map<Item, Optional<Looks.Look>> ITEM_LOOKS = new IdentityHashMap<>();

   public LookLayer(RenderLayerParent<S, M> parent) {
      super(parent);
   }

   public void submit(PoseStack pose, SubmitNodeCollector out, int light, S state, float yRot, float xRot) {
      if (!state.isInvisible) {
         int id;
         boolean slim;
         if (state instanceof AvatarRenderState a) {
            id = a.id;
            slim = a.skin.model() == PlayerModelType.SLIM;
         } else if (state instanceof CharacterRenderState c) {
            id = c.entityId;
            slim = c.slim;
         } else {
            id = Integer.MIN_VALUE;
            slim = false;
         }

         this.draw(armor(state.feetEquipment), pose, out, light, state, slim);
         this.draw(armor(state.legsEquipment), pose, out, light, state, slim);
         this.draw(armor(state.chestEquipment), pose, out, light, state, slim);
         this.draw(armor(state.headEquipment), pose, out, light, state, slim);
         if (id != Integer.MIN_VALUE) {
            this.draw(Looks.mode(ModeAuras.lookKey(id)), pose, out, light, state, slim);
         }
      }
   }

   private static Looks.Look armor(ItemStack stack) {
      return stack != null && !stack.isEmpty()
         ? ITEM_LOOKS.computeIfAbsent(stack.getItem(), item -> Optional.ofNullable(Looks.armor(BuiltInRegistries.ITEM.getKey(item).toString()))).orElse(null)
         : null;
   }

   private void draw(Looks.Look look, PoseStack pose, SubmitNodeCollector out, int light, S state, boolean slim) {
      if (look != null) {
         int overlay = LivingEntityRenderer.getOverlayCoords(state, 0.0F);

         for (Looks.Layer l : look.layers()) {
            Identifier tex = l.texture();
            Model<? super S> model;
            if (l.kind().equals("rig")) {
               model = Looks.rig(l.rig());
            } else {
               boolean slimMesh = slim && l.slimTexture() != null;
               model = Looks.skin(l.inflate(), slimMesh);
               if (slimMesh) {
                  tex = l.slimTexture();
               }
            }

            float t = state.ageInTicks;
            String bright = l.render();

            RenderType type = switch (bright) {
               case "glow" -> RenderTypes.eyes(tex);
               case "emissive" -> RenderTypes.entityTranslucentEmissive(tex);
               case "translucent" -> RenderTypes.entityTranslucent(tex);
               case "swirl" -> RenderTypes.energySwirl(tex, t * 0.01F % 1.0F, t * 0.007F % 1.0F);
               default -> RenderTypes.entityCutout(tex);
            };
            boolean bright = !l.render().equals("cutout") && !l.render().equals("translucent");
            int color = l.color();
            if (l.pulse() > 0.0F) {
               float k = 1.0F - l.pulse() * 0.5F * (1.0F + Mth.sin(t * 0.16F));
               if (!l.render().equals("glow") && !l.render().equals("swirl")) {
                  color = scale(color >>> 24, k) << 24 | color & 16777215;
               } else {
                  color = color & 0xFF000000 | scale(color >> 16, k) << 16 | scale(color >> 8, k) << 8 | scale(color, k);
               }
            }

            out.order(l.render().equals("cutout") ? 0 : 1)
               .submitModel(
                  model,
                  state,
                  pose,
                  type,
                  bright ? 15728880 : light,
                  l.render().equals("swirl") ? OverlayTexture.NO_OVERLAY : overlay,
                  color,
                  null,
                  state.outlineColor
               );
         }
      }
   }

   private static int scale(int channel, float k) {
      return Math.max(0, Math.min(255, Math.round((channel & 0xFF) * k)));
   }
}
