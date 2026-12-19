package dev.animecombat.vfx;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.animecombat.core.data.DataFormatException;
import dev.animecombat.core.data.Json;
import dev.animecombat.core.id.ContentId;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public final class VfxParser {
   private VfxParser() {
   }

   public static VfxDef parse(ContentId id, JsonObject o) {
      List<VfxPart> parts = new ArrayList<>();
      JsonArray arr = Json.optArray(o, "parts");

      for (int i = 0; i < arr.size(); i++) {
         try {
            parts.add(part(Json.obj(arr.get(i), "part")));
         } catch (DataFormatException var6) {
            throw new DataFormatException("parts[" + i + "]: " + var6.getMessage());
         }
      }

      if (parts.isEmpty()) {
         throw new DataFormatException("VFX has no parts");
      } else {
         return new VfxDef(id, parts, Json.optBool(o, "loop", false), Json.optStr(o, "pose", ""));
      }
   }

   static VfxPart part(JsonObject o) {
      String type = Json.str(o, "type");
      int delay = Json.optInt(o, "delay", 0);
      if (delay < 0) {
         throw new DataFormatException("delay must be >= 0");
      } else {
         VfxPart.Anchor anchor = anchor(Json.optStr(o, "anchor", "origin"));

         return (VfxPart)(switch (type) {
            case "slash" -> new VfxPart.Slash(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "radius", 2.0),
               Json.optDouble(o, "arc", 120.0),
               Json.optDouble(o, "roll", 0.0),
               positive(o, "duration", 4),
               positive(o, "segments", 16),
               Json.optStr(o, "particle", "minecraft:sweep_attack"),
               color(o),
               Json.optDouble(o, "thickness", 0.1),
               color(o, "glow_color"),
               color(o, "edge_color")
            );
            case "ring" -> new VfxPart.Ring(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "start_radius", 0.5),
               Json.optDouble(o, "end_radius", 4.0),
               positive(o, "duration", 8),
               positive(o, "segments", 24),
               Json.optStr(o, "particle", "minecraft:cloud"),
               color(o),
               Json.optDouble(o, "tilt", 0.0)
            );
            case "projectile" -> new VfxPart.Projectile(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "speed", 1.0),
               positive(o, "lifetime", 20),
               Json.optStr(o, "head_particle", "minecraft:flame"),
               Json.optStr(o, "trail_particle", "minecraft:smoke"),
               Json.optInt(o, "trail_density", 2),
               color(o),
               Json.optDouble(o, "size", 0.5),
               Json.optDouble(o, "gravity", 0.0)
            );
            case "aura" -> new VfxPart.Aura(
               delay,
               anchor,
               Json.optDouble(o, "radius", 1.0),
               Json.optDouble(o, "height", 2.0),
               positive(o, "duration", 20),
               Json.optStr(o, "particle", "minecraft:enchant"),
               color(o),
               positive(o, "density", 6),
               Json.optBool(o, "follow", true)
            );
            case "burst" -> new VfxPart.Burst(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optStr(o, "particle", "minecraft:crit"),
               positive(o, "count", 12),
               Json.optDouble(o, "spread", 0.5),
               Json.optDouble(o, "speed", 0.2),
               color(o)
            );
            case "sound" -> new VfxPart.Sound(
               delay,
               anchor,
               Json.str(o, "sound"),
               (float)Json.optDouble(o, "volume", 1.0),
               (float)Json.optDouble(o, "pitch", 1.0),
               (float)Json.optDouble(o, "pitch_variance", 0.0)
            );
            case "camera" -> new VfxPart.Camera(
               delay,
               anchor,
               Json.optDouble(o, "shake", 0.0),
               Json.optInt(o, "shake_ticks", 0),
               Json.optDouble(o, "fov_punch", 0.0),
               Json.optInt(o, "hitstop", 0),
               Json.optDouble(o, "radius", 16.0)
            );
            case "beam" -> new VfxPart.Beam(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "length", 16.0),
               Json.optDouble(o, "width", 0.6),
               positive(o, "duration", 14),
               color(o),
               color(o, "core_color"),
               Json.optDouble(o, "spiral", 1.0)
            );
            case "lightning" -> new VfxPart.Lightning(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "length", 12.0),
               Json.optInt(o, "branches", 3),
               positive(o, "duration", 6),
               color(o),
               Json.optDouble(o, "jitter", 0.6),
               Json.optBool(o, "from_sky", false)
            );
            case "dome" -> new VfxPart.Dome(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "radius", 12.0),
               positive(o, "duration", 80),
               positive(o, "expand", 16),
               color(o),
               color(o, "secondary_color"),
               positive(o, "segments", 24)
            );
            case "vortex" -> new VfxPart.Vortex(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "radius", 2.0),
               Json.optDouble(o, "height", 2.5),
               positive(o, "duration", 20),
               color(o),
               positive(o, "arms", 3),
               Json.optDouble(o, "spin", 1.0),
               Json.optBool(o, "inward", true)
            );
            case "pillar" -> new VfxPart.Pillar(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "radius", 1.2),
               Json.optDouble(o, "height", 14.0),
               positive(o, "duration", 24),
               color(o),
               color(o, "core_color")
            );
            case "shockwave" -> new VfxPart.Shockwave(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "radius", 6.0),
               positive(o, "duration", 12),
               color(o),
               Json.optInt(o, "debris", 24),
               Json.optInt(o, "cracks", 8)
            );
            case "orbit" -> new VfxPart.Orbit(
               delay,
               anchor,
               vec(o, "offset"),
               Json.optDouble(o, "radius", 1.4),
               positive(o, "count", 6),
               positive(o, "duration", 40),
               color(o),
               Json.optDouble(o, "speed", 1.0),
               Json.optDouble(o, "height", 1.0)
            );
            case "screen" -> new VfxPart.Screen(
               delay,
               anchor,
               screenEffect(Json.optStr(o, "effect", "flash")),
               positive(o, "duration", 6),
               color(o),
               Json.optDouble(o, "intensity", 1.0),
               Json.optDouble(o, "radius", 24.0)
            );
            default -> throw new DataFormatException("Unknown VFX part type '" + type + "'");
         });
      }
   }

   private static VfxPart.Screen.Effect screenEffect(String s) {
      try {
         return VfxPart.Screen.Effect.valueOf(s.toUpperCase(Locale.ROOT));
      } catch (IllegalArgumentException var2) {
         throw new DataFormatException("Unknown screen effect '" + s + "'");
      }
   }

   private static VfxPart.Anchor anchor(String s) {
      try {
         return VfxPart.Anchor.valueOf(s.toUpperCase(Locale.ROOT));
      } catch (IllegalArgumentException var2) {
         throw new DataFormatException("Unknown anchor '" + s + "'");
      }
   }

   private static int positive(JsonObject o, String key, int fallback) {
      int v = Json.optInt(o, key, fallback);
      if (v <= 0) {
         throw new DataFormatException("'" + key + "' must be > 0");
      } else {
         return v;
      }
   }

   private static VfxPart.Vec vec(JsonObject o, String key) {
      JsonElement e = o.get(key);
      if (e == null) {
         return VfxPart.Vec.ZERO;
      } else if (e.isJsonArray() && e.getAsJsonArray().size() == 3) {
         JsonArray a = e.getAsJsonArray();
         return new VfxPart.Vec(a.get(0).getAsDouble(), a.get(1).getAsDouble(), a.get(2).getAsDouble());
      } else {
         throw new DataFormatException("'" + key + "' must be [x, y, z]");
      }
   }

   private static int color(JsonObject o) {
      return color(o, "color");
   }

   private static int color(JsonObject o, String key) {
      JsonElement e = o.get(key);
      if (e == null) {
         return 0;
      } else if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isNumber()) {
         return e.getAsInt();
      } else {
         String s = e.getAsString();
         if (s.startsWith("#") && (s.length() == 7 || s.length() == 9)) {
            long v = Long.parseLong(s.substring(1), 16);
            return (int)(s.length() == 7 ? 4278190080L | v : v);
         } else {
            throw new DataFormatException(key + " must be #RRGGBB or #AARRGGBB");
         }
      }
   }
}
