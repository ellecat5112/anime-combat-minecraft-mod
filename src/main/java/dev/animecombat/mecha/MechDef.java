package dev.animecombat.mecha;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.resources.Identifier;

/**
 * One rideable machine: a Knightmare Frame, a tank, a VTOL, a floating battleship...
 *
 * Mechs are read from /animecombat/<pack>_mechs.json. Each one is its own entity type with its own
 * rig (assets/<ns>/rigs/<id>.json) and texture, its own stats and up to four weapons. A weapon is an
 * ordinary ability (data/<ns>/animecombat/powers/...): the pilot fires it with the ability keys and
 * the mech is the caster, so every behaviour, VFX and parameter of the combat framework works here.
 */
public record MechDef(
   String ns,
   String id,
   String name,
   String kind,
   float width,
   float height,
   float scale,
   double health,
   double armor,
   double toughness,
   double speed,
   double boost,
   double jump,
   boolean flight,
   double flySpeed,
   double step,
   double energy,
   double drain,
   double melee,
   double meleeReach,
   double camera,
   float seatX,
   float seatY,
   float seatZ,
   int passengers,
   boolean hidePilot,
   List<Identifier> weapons,
   List<String> weaponNames,
   String line,
   int stage,
   String sound
) {
   public Identifier key() {
      return Identifier.fromNamespaceAndPath(this.ns, this.id);
   }

   public String langKey() {
      return "entity." + this.ns + "." + this.id;
   }

   /** Hulls that float: ships, boats and submarines sail on water (submarines can dive). */
   public boolean naval() {
      return this.kind.equals("ship") || this.kind.equals("boat") || this.kind.equals("submarine");
   }

   public boolean walker() {
      return this.kind.equals("knightmare") || this.kind.equals("walker");
   }

   static MechDef parse(String ns, JsonObject o) {
      List<Identifier> weapons = new ArrayList<>();
      List<String> names = new ArrayList<>();
      if (o.has("weapons")) {
         for (JsonElement e : o.getAsJsonArray("weapons")) {
            JsonObject w = e.getAsJsonObject();
            weapons.add(Identifier.parse(w.get("ability").getAsString()));
            names.add(w.has("name") ? w.get("name").getAsString() : "?");
         }
      }
      JsonArray seat = o.has("seat") ? o.getAsJsonArray("seat") : null;
      float h = f(o, "height", 4.5F);
      return new MechDef(
         ns,
         o.get("id").getAsString(),
         o.get("name").getAsString(),
         o.has("kind") ? o.get("kind").getAsString() : "knightmare",
         f(o, "width", 1.8F),
         h,
         f(o, "scale", 2.0F),
         d(o, "health", 200.0),
         d(o, "armor", 10.0),
         d(o, "toughness", 4.0),
         d(o, "speed", 0.3),
         d(o, "boost", 1.7),
         d(o, "jump", 0.8),
         o.has("flight") && o.get("flight").getAsBoolean(),
         d(o, "fly_speed", 0.35),
         d(o, "step", 1.5),
         d(o, "energy", 1000.0),
         d(o, "drain", 0.25),
         d(o, "melee", 10.0),
         d(o, "melee_reach", 3.0),
         d(o, "camera", 8.0),
         seat == null ? 0.0F : seat.get(0).getAsFloat(),
         seat == null ? h * 0.42F : seat.get(1).getAsFloat(),
         seat == null ? 0.35F : seat.get(2).getAsFloat(),
         o.has("passengers") ? o.get("passengers").getAsInt() : 0,
         !o.has("hide_pilot") || o.get("hide_pilot").getAsBoolean(),
         List.copyOf(weapons),
         List.copyOf(names),
         o.has("line") ? o.get("line").getAsString() : o.get("id").getAsString(),
         o.has("stage") ? o.get("stage").getAsInt() : 0,
         o.has("sound") ? o.get("sound").getAsString() : "knightmare"
      );
   }

   private static float f(JsonObject o, String k, float def) {
      return o.has(k) ? o.get(k).getAsFloat() : def;
   }

   private static double d(JsonObject o, String k, double def) {
      return o.has(k) ? o.get(k).getAsDouble() : def;
   }

   /** A family of frames that one activation key deploys; the pilot's progress picks the stage. */
   public record Line(String ns, String id, String name, String rarity, List<Stage> stages) {
      static Line parse(String ns, JsonObject o) {
         List<Stage> stages = new ArrayList<>();
         for (JsonElement e : o.getAsJsonArray("stages")) {
            JsonObject s = e.getAsJsonObject();
            stages.add(new Stage(s.get("mech").getAsString(), s.has("ability") ? Identifier.parse(s.get("ability").getAsString()) : null));
         }
         return new Line(ns, o.get("id").getAsString(), o.get("name").getAsString(), o.has("rarity") ? o.get("rarity").getAsString() : "rare",
            List.copyOf(stages));
      }
   }

   /** A stage of a line: the frame it deploys and the ability that unlocks it (null for the first). */
   public record Stage(String mech, Identifier ability) {
   }
}
