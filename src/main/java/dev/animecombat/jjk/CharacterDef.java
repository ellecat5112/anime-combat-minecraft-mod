package dev.animecombat.jjk;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.resources.Identifier;

public record CharacterDef(
   String ns,
   String id,
   String name,
   String faction,
   String model,
   float width,
   float height,
   float scale,
   double health,
   double attack,
   double armor,
   double speed,
   double follow,
   Identifier power,
   boolean boss,
   int fingers,
   Identifier held,
   boolean adapts,
   boolean flying,
   int primary,
   int secondary,
   CharacterDef.Spawn spawn,
   List<CharacterDef.Drop> drops,
   double abilityScale,
   int grade,
   String evolveInto,
   int evolveAfter,
   boolean slim,
   String structure,
   String rig
) {
   public boolean hostile() {
      return this.faction.equals("hostile");
   }

   public boolean ally() {
      return this.faction.equals("ally");
   }

   public boolean summon() {
      return this.faction.equals("summon");
   }

   public boolean humanoid() {
      return this.model.equals("humanoid");
   }

   public Identifier key() {
      return Identifier.fromNamespaceAndPath(this.ns, this.id);
   }

   public String langKey() {
      return "entity." + this.ns + "." + this.id;
   }

   static CharacterDef parse(String ns, JsonObject o) {
      String id = o.get("id").getAsString();
      CharacterDef.Spawn spawn = null;
      if (o.has("spawn")) {
         JsonObject s = o.getAsJsonObject("spawn");
         spawn = new CharacterDef.Spawn(
            s.get("where").getAsString(), s.get("weight").getAsInt(), s.has("min") ? s.get("min").getAsInt() : 1, s.has("max") ? s.get("max").getAsInt() : 1
         );
      }

      List<CharacterDef.Drop> drops = new ArrayList<>();
      if (o.has("drops")) {
         for (JsonElement e : o.getAsJsonArray("drops")) {
            JsonObject d = e.getAsJsonObject();
            drops.add(
               new CharacterDef.Drop(
                  Identifier.parse(d.get("item").getAsString()), d.get("chance").getAsDouble(), d.has("count") ? d.get("count").getAsInt() : 1
               )
            );
         }
      }

      return new CharacterDef(
         ns,
         id,
         o.get("name").getAsString(),
         o.get("faction").getAsString(),
         o.get("model").getAsString(),
         f(o, "width", 0.6F),
         f(o, "height", 1.8F),
         f(o, "scale", 1.0F),
         d(o, "health", 40.0),
         d(o, "attack", 5.0),
         d(o, "armor", 2.0),
         d(o, "speed", 0.3),
         d(o, "follow", 32.0),
         o.has("power") ? Identifier.parse(o.get("power").getAsString()) : null,
         o.has("boss") && o.get("boss").getAsBoolean(),
         o.has("fingers") ? o.get("fingers").getAsInt() : 0,
         o.has("held") ? Identifier.parse(o.get("held").getAsString()) : null,
         o.has("adapts") && o.get("adapts").getAsBoolean(),
         o.has("flying") && o.get("flying").getAsBoolean(),
         color(o, "primary", 4210752),
         color(o, "secondary", 10526880),
         spawn,
         List.copyOf(drops),
         d(o, "ability_scale", 1.0),
         o.has("grade") ? o.get("grade").getAsInt() : 0,
         o.has("evolve_into") ? o.get("evolve_into").getAsString() : null,
         o.has("evolve_after") ? o.get("evolve_after").getAsInt() : 0,
         o.has("slim") && o.get("slim").getAsBoolean(),
         o.has("structure") ? o.get("structure").getAsString() : null,
         o.has("rig") ? o.get("rig").getAsString() : id
      );
   }

   private static float f(JsonObject o, String k, float def) {
      return o.has(k) ? o.get(k).getAsFloat() : def;
   }

   private static double d(JsonObject o, String k, double def) {
      return o.has(k) ? o.get(k).getAsDouble() : def;
   }

   private static int color(JsonObject o, String k, int def) {
      return o.has(k) ? Integer.parseInt(o.get(k).getAsString().replace("#", ""), 16) : def;
   }

   public record Drop(Identifier item, double chance, int count) {
   }

   public record Spawn(String where, int weight, int min, int max) {
   }
}
