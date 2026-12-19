package dev.animecombat.core.data;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.registry.ValidationIssue;
import java.util.EnumMap;
import java.util.Map;
import java.util.TreeMap;

public final class ContentLoader {
   private ContentLoader() {
   }

   public static ContentRegistry.BuildResult load(ContentLoader.RawContent raw) {
      ContentRegistry.Builder b = ContentRegistry.builder();
      each(raw, ContentType.STAT, b, (id, o) -> b.stat(ContentParser.stat(id, o)));
      each(raw, ContentType.RESOURCE, b, (id, o) -> b.resource(ContentParser.resource(id, o)));
      each(raw, ContentType.BALANCE, b, (id, o) -> b.balance(ContentParser.balance(id, o)));
      each(raw, ContentType.BUFF, b, (id, o) -> b.buff(ContentParser.buff(id, o)));
      each(raw, ContentType.POWER, b, (id, o) -> b.power(ContentParser.power(id, o)));
      each(raw, ContentType.FIGHTING_STYLE, b, (id, o) -> b.style(ContentParser.style(id, o)));
      each(raw, ContentType.WEAPON, b, (id, o) -> b.weapon(ContentParser.weapon(id, o)));
      each(raw, ContentType.CATALYST, b, (id, o) -> b.catalyst(ContentParser.catalyst(id, o)));
      each(raw, ContentType.QUEST, b, (id, o) -> b.quest(ContentParser.quest(id, o)));
      each(raw, ContentType.QUESTLINE, b, (id, o) -> b.questline(ContentParser.questline(id, o)));
      each(raw, ContentType.BOSS, b, (id, o) -> b.boss(ContentParser.boss(id, o)));
      each(raw, ContentType.STRUCTURE, b, (id, o) -> b.structure(ContentParser.structure(id, o)));
      each(raw, ContentType.CRAFT, b, (id, o) -> b.craft(ContentParser.craft(id, o)));
      each(raw, ContentType.RACE, b, (id, o) -> b.race(ContentParser.race(id, o)));
      return b.build();
   }

   private static void each(ContentLoader.RawContent raw, ContentType type, ContentRegistry.Builder b, ContentLoader.EntryParser p) {
      raw.of(type).forEach((id, json) -> {
         try {
            p.parse(id, Json.obj(json, "file"));
         } catch (IllegalArgumentException | IllegalStateException | DataFormatException var6) {
            b.issue(ValidationIssue.error(type, id, var6.getMessage()));
         }
      });
   }

   public static String toJson(ContentLoader.RawContent raw) {
      JsonObject root = new JsonObject();
      raw.entries.forEach((type, map) -> {
         JsonObject t = new JsonObject();
         map.forEach((id, json) -> t.add(id.toString(), json));
         root.add(type.serialName(), t);
      });
      return root.toString();
   }

   public static ContentLoader.RawContent fromJson(String text) {
      ContentLoader.RawContent raw = new ContentLoader.RawContent();
      JsonObject root = JsonParser.parseString(text).getAsJsonObject();

      for (String typeName : root.keySet()) {
         ContentType type = ContentType.bySerialName(typeName).orElseThrow(() -> new DataFormatException("Unknown content type " + typeName));
         JsonObject t = root.getAsJsonObject(typeName);

         for (String id : t.keySet()) {
            raw.put(type, ContentId.parse(id), t.get(id));
         }
      }

      return raw;
   }

   private interface EntryParser {
      void parse(ContentId var1, JsonObject var2);
   }

   public static final class RawContent {
      private final EnumMap<ContentType, Map<ContentId, JsonElement>> entries = new EnumMap<>(ContentType.class);

      public ContentLoader.RawContent put(ContentType type, ContentId id, JsonElement json) {
         if (type.directory() == null) {
            throw new IllegalArgumentException(type + " has no standalone files");
         } else {
            this.entries.computeIfAbsent(type, t -> new TreeMap<>()).put(id, json);
            return this;
         }
      }

      public Map<ContentId, JsonElement> of(ContentType type) {
         return this.entries.getOrDefault(type, Map.of());
      }

      public int size() {
         return this.entries.values().stream().mapToInt(Map::size).sum();
      }
   }
}
