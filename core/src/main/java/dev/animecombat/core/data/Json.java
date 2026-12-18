package dev.animecombat.core.data;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;
import dev.animecombat.core.id.ContentId;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

public final class Json {
   private Json() {
   }

   public static JsonObject obj(JsonElement e, String what) {
      if (e != null && e.isJsonObject()) {
         return e.getAsJsonObject();
      } else {
         throw new DataFormatException(what + " must be an object");
      }
   }

   public static JsonObject optObj(JsonObject o, String key) {
      JsonElement e = o.get(key);
      return e != null && !e.isJsonNull() ? obj(e, "'" + key + "'") : new JsonObject();
   }

   public static String str(JsonObject o, String key) {
      JsonElement e = o.get(key);
      if (e != null && e.isJsonPrimitive() && e.getAsJsonPrimitive().isString()) {
         return e.getAsString();
      } else {
         throw new DataFormatException("'" + key + "' must be a string");
      }
   }

   public static String optStr(JsonObject o, String key, String fallback) {
      return o.has(key) && !o.get(key).isJsonNull() ? str(o, key) : fallback;
   }

   public static int optInt(JsonObject o, String key, int fallback) {
      if (!o.has(key)) {
         return fallback;
      } else {
         JsonElement e = o.get(key);
         if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isNumber()) {
            double d = e.getAsDouble();
            if (d != Math.rint(d)) {
               throw new DataFormatException("'" + key + "' must be a whole number");
            } else {
               return (int)d;
            }
         } else {
            throw new DataFormatException("'" + key + "' must be a number");
         }
      }
   }

   public static int requireInt(JsonObject o, String key) {
      if (!o.has(key)) {
         throw new DataFormatException("Missing '" + key + "'");
      } else {
         return optInt(o, key, 0);
      }
   }

   public static double optDouble(JsonObject o, String key, double fallback) {
      if (!o.has(key)) {
         return fallback;
      } else {
         JsonElement e = o.get(key);
         if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isNumber()) {
            return e.getAsDouble();
         } else {
            throw new DataFormatException("'" + key + "' must be a number");
         }
      }
   }

   public static boolean optBool(JsonObject o, String key, boolean fallback) {
      if (!o.has(key)) {
         return fallback;
      } else {
         JsonElement e = o.get(key);
         if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isBoolean()) {
            return e.getAsBoolean();
         } else {
            throw new DataFormatException("'" + key + "' must be true or false");
         }
      }
   }

   public static ContentId id(JsonObject o, String key) {
      return parseId(str(o, key), key);
   }

   public static ContentId optId(JsonObject o, String key) {
      return o.has(key) && !o.get(key).isJsonNull() ? id(o, key) : null;
   }

   public static ContentId parseId(String text, String where) {
      try {
         return ContentId.parse(text);
      } catch (IllegalArgumentException var3) {
         throw new DataFormatException("'" + where + "': " + var3.getMessage());
      }
   }

   public static JsonArray optArray(JsonObject o, String key) {
      JsonElement e = o.get(key);
      if (e == null || e.isJsonNull()) {
         return new JsonArray();
      } else if (!e.isJsonArray()) {
         throw new DataFormatException("'" + key + "' must be an array");
      } else {
         return e.getAsJsonArray();
      }
   }

   public static <T> List<T> list(JsonObject o, String key, Function<JsonElement, T> fn) {
      List<T> out = new ArrayList<>();
      JsonArray arr = optArray(o, key);

      for (int i = 0; i < arr.size(); i++) {
         try {
            out.add(fn.apply(arr.get(i)));
         } catch (DataFormatException var7) {
            throw new DataFormatException(key + "[" + i + "]: " + var7.getMessage());
         }
      }

      return out;
   }

   public static List<String> strings(JsonObject o, String key) {
      return list(o, key, e -> {
         if (e.isJsonPrimitive() && ((JsonPrimitive)e).isString()) {
            return e.getAsString();
         } else {
            throw new DataFormatException("must be a string");
         }
      });
   }

   public static List<ContentId> ids(JsonObject o, String key) {
      return list(o, key, e -> {
         if (e.isJsonPrimitive() && ((JsonPrimitive)e).isString()) {
            return parseId(e.getAsString(), key);
         } else {
            throw new DataFormatException("must be an id string");
         }
      });
   }
}
