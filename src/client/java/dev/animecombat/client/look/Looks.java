package dev.animecombat.client.look;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.resources.Identifier;

public final class Looks {
   static final String[] NAMESPACES = new String[]{"animecombat", "naruto", "jjk", "fma", "bleach", "sds", "codegeass", "onepiece", "dragonball", "marvel", "dc"};
   private static Map<String, String> modes;
   private static Map<String, String> armor;
   private static final Map<String, Looks.Look> LOOKS = new HashMap<>();
   private static final Map<Identifier, AttachedModel> RIGS = new HashMap<>();
   private static final Map<Long, HumanoidModel<HumanoidRenderState>> SKINS = new HashMap<>();

   private Looks() {
   }

   private static void init() {
      if (modes == null) {
         modes = new HashMap<>();
         armor = new HashMap<>();

         for (String ns : NAMESPACES) {
            JsonObject index = read("/assets/" + ns + "/looks/index.json");
            if (index != null) {
               if (index.has("modes")) {
                  index.getAsJsonObject("modes").entrySet().forEach(e -> modes.put((String)e.getKey(), ns + ":" + ((JsonElement)e.getValue()).getAsString()));
               }

               if (index.has("armor")) {
                  index.getAsJsonObject("armor").entrySet().forEach(e -> armor.put((String)e.getKey(), ns + ":" + ((JsonElement)e.getValue()).getAsString()));
               }
            }
         }

         AnimeCombat.LOGGER.info("Cosmetic looks: {} Mode stages, {} armour pieces", modes.size(), armor.size());
      }
   }

   private static JsonObject read(String path) {
      try {
         JsonObject var2;
         try (InputStream in = Looks.class.getResourceAsStream(path)) {
            if (in == null) {
               return null;
            }

            var2 = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
         }

         return var2;
      } catch (Exception var6) {
         AnimeCombat.LOGGER.warn("Cannot read look file {}: {}", path, var6.toString());
         return null;
      }
   }

   public static Looks.Look mode(String key) {
      init();
      String ref = key == null ? null : modes.get(key);
      return ref == null ? null : look(ref);
   }

   public static Looks.Look armor(String itemId) {
      init();
      String ref = armor.get(itemId);
      if (ref == null && itemId != null && itemId.indexOf(':') > 0) {
         // packs whose generator writes looks/armor/<item>.json without an index entry (3D armour from tools/armor3d)
         ref = itemId.substring(0, itemId.indexOf(':')) + ":armor/" + itemId.substring(itemId.indexOf(':') + 1);
      }
      return ref == null ? null : look(ref);
   }

   private static Looks.Look look(String ref) {
      Looks.Look cached = LOOKS.get(ref);
      if (cached == null && !LOOKS.containsKey(ref)) {
         Identifier id = Identifier.parse(ref);
         JsonObject o = read("/assets/" + id.getNamespace() + "/looks/" + id.getPath() + ".json");
         Looks.Look look = null;
         if (o != null) {
            List<Looks.Layer> layers = new ArrayList<>();

            for (JsonElement e : o.getAsJsonArray("layers")) {
               JsonObject l = e.getAsJsonObject();
               layers.add(
                  new Looks.Layer(
                     l.get("kind").getAsString(),
                     Identifier.parse(l.get("texture").getAsString()),
                     l.has("slim_texture") ? Identifier.parse(l.get("slim_texture").getAsString()) : null,
                     l.has("inflate") ? l.get("inflate").getAsFloat() : 0.0F,
                     l.has("render") ? l.get("render").getAsString() : "cutout",
                     l.has("color") ? parseColor(l.get("color").getAsString()) : -1,
                     l.has("pulse") ? l.get("pulse").getAsFloat() : 0.0F,
                     l.has("rig") ? Identifier.parse(l.get("rig").getAsString()) : null
                  )
               );
            }

            look = new Looks.Look(ref, layers);
         }

         LOOKS.put(ref, look);
         return look;
      } else {
         return cached;
      }
   }

   static int parseColor(String hex) {
      String h = hex.startsWith("#") ? hex.substring(1) : hex;
      long v = Long.parseLong(h, 16);
      return h.length() <= 6 ? (int)(4278190080L | v) : (int)v;
   }

   static AttachedModel rig(Identifier rig) {
      return RIGS.computeIfAbsent(rig, r -> {
         JsonObject o = read("/assets/" + r.getNamespace() + "/looks/" + r.getPath() + ".json");
         if (o == null) {
            throw new IllegalStateException("missing look rig " + r);
         } else {
            return AttachedModel.build(o);
         }
      });
   }

   static HumanoidModel<HumanoidRenderState> skin(float inflate, boolean slim) {
      long key = (long)Float.floatToIntBits(inflate) << 1 | (slim ? 1 : 0);
      return SKINS.computeIfAbsent(
         key, k -> new HumanoidModel(LayerDefinition.create(PlayerModel.createMesh(new CubeDeformation(inflate), slim), 64, 64).bakeRoot())
      );
   }

   public record Layer(String kind, Identifier texture, Identifier slimTexture, float inflate, String render, int color, float pulse, Identifier rig) {
   }

   public record Look(String name, List<Looks.Layer> layers) {
   }
}
