package dev.animecombat.core.data;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;
import dev.animecombat.core.balance.BalanceDef;
import dev.animecombat.core.buff.BuffDef;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.BossDef;
import dev.animecombat.core.content.CatalystDef;
import dev.animecombat.core.content.CraftDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.content.QuestlineDef;
import dev.animecombat.core.content.Reward;
import dev.animecombat.core.content.StructureDef;
import dev.animecombat.core.content.RaceDef;
import dev.animecombat.core.content.UnlockPath;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.resource.ResourceDef;
import dev.animecombat.core.stat.StatDef;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import dev.animecombat.core.text.TextRef;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

public final class ContentParser {
   private ContentParser() {
   }

   public static StatDef stat(ContentId id, JsonObject o) {
      return new StatDef(id, display(ContentType.STAT, id, o), Json.optInt(o, "default_base", 10), Json.optInt(o, "min", 0), Json.optInt(o, "max", 200));
   }

   public static ResourceDef resource(ContentId id, JsonObject o) {
      ContentId stat = o.has("stat") ? Json.id(o, "stat") : id;
      String start = Json.optStr(o, "start", "full");
      if (!start.equals("full") && !start.equals("empty")) {
         throw new DataFormatException("start must be 'full' or 'empty'");
      } else {
         return new ResourceDef(
            id,
            display(ContentType.RESOURCE, id, o),
            stat,
            Json.optDouble(o, "base", 50.0),
            Json.optDouble(o, "per_point", 5.0),
            Json.optDouble(o, "regen", 0.0),
            Json.optInt(o, "regen_delay", 0),
            Json.optBool(o, "regen_in_mode", true),
            Json.optDouble(o, "gain_on_hit", 0.0),
            Json.optDouble(o, "gain_on_hurt", 0.0),
            start.equals("full"),
            color(Json.optStr(o, "color", "#FFFFFF"))
         );
      }
   }

   public static BalanceDef balance(ContentId id, JsonObject o) {
      BalanceDef d = BalanceDef.DEFAULT;

      try {
         return new BalanceDef(
            id,
            Json.optInt(o, "priority", 0),
            Json.optDouble(o, "health_per_point", d.healthPerPoint()),
            Json.optDouble(o, "defense_flat_per_point", d.defenseFlatPerPoint()),
            Json.optDouble(o, "defense_scale", d.defenseScale()),
            Json.optDouble(o, "max_defense_reduction", d.maxDefenseReduction()),
            Json.optDouble(o, "dash_cost", d.dashCost()),
            Json.optInt(o, "dash_cooldown", d.dashCooldownTicks()),
            Json.optDouble(o, "double_jump_cost", d.doubleJumpCost()),
            Json.optInt(o, "base_double_jumps", d.baseDoubleJumps()),
            Json.optInt(o, "mode_lockout", d.modeLockoutTicks())
         );
      } catch (IllegalArgumentException var4) {
         throw new DataFormatException(var4.getMessage());
      }
   }

   public static PowerDef power(ContentId id, JsonObject o) {
      List<AbilityDef> abilities = Json.list(o, "abilities", e -> ability(id, Json.obj(e, "ability")));
      List<JsonObject> modeJson = Json.list(o, "modes", e -> Json.obj(e, "mode"));
      List<ModeStageDef> modes = new ArrayList<>();

      for (int i = 0; i < modeJson.size(); i++) {
         modes.add(mode(id, i + 1, modeJson.get(i)));
      }

      return new PowerDef(id, display(ContentType.POWER, id, o), requirements(o.get("requirements")), abilities, modes, unlockPath(o), Json.strings(o, "tags"));
   }

   static AbilityDef ability(ContentId powerId, JsonObject o) {
      String sub = Json.str(o, "id");
      ContentId id = child(powerId, sub, "ability");
      Map<String, Double> params = new TreeMap<>();
      Map<String, String> options = new TreeMap<>();
      Json.optObj(o, "params").entrySet().forEach(en -> {
         if (!((JsonElement)en.getValue()).isJsonPrimitive()) {
            throw new DataFormatException("ability '" + sub + "' param '" + (String)en.getKey() + "' must be a number, boolean or string");
         } else {
            JsonPrimitive prim = ((JsonElement)en.getValue()).getAsJsonPrimitive();
            if (prim.isNumber()) {
               params.put((String)en.getKey(), prim.getAsDouble());
            } else if (prim.isBoolean()) {
               params.put((String)en.getKey(), prim.getAsBoolean() ? 1.0 : 0.0);
            } else {
               options.put((String)en.getKey(), prim.getAsString());
            }
         }
      });
      int cooldown = Json.optInt(o, "cooldown", 20);
      if (cooldown < 0) {
         throw new DataFormatException("ability '" + sub + "' cooldown must be >= 0");
      } else {
         int modeStage = Json.optInt(o, "mode_stage", 0);
         if (modeStage < 0) {
            throw new DataFormatException("ability '" + sub + "' mode_stage must be >= 0");
         } else {
            return new AbilityDef(
               id,
               powerId,
               display(ContentType.ABILITY, id, o),
               requirements(o.get("requirements")),
               costs(o.get("costs")),
               modeStage,
               cooldown,
               Json.parseId(Json.optStr(o, "behavior", "animecombat:none"), "behavior"),
               params,
               options,
               Json.optId(o, "vfx"),
               unlockPath(o),
               Json.strings(o, "tags")
            );
         }
      }
   }

   static ModeStageDef mode(ContentId powerId, int stage, JsonObject o) {
      String sub = Json.str(o, "id");
      ContentId id = child(powerId, sub, "mode");

      try {
         return new ModeStageDef(
            id,
            powerId,
            stage,
            display(ContentType.MODE, id, o),
            requirements(o.get("requirements")),
            Json.optDouble(o, "entry_cost", 0.0),
            Json.optDouble(o, "drain", 0.0),
            modifiers(o, "modifiers"),
            Json.optId(o, "aura_vfx"),
            Json.optId(o, "enter_vfx"),
            unlockPath(o),
            Json.optDouble(o, "scale", 1.0),
            Json.strings(o, "effects")
         );
      } catch (IllegalArgumentException var6) {
         throw new DataFormatException("mode '" + sub + "': " + var6.getMessage());
      }
   }

   private static ContentId child(ContentId parent, String sub, String what) {
      try {
         return parent.child(sub);
      } catch (IllegalArgumentException var4) {
         throw new DataFormatException(what + " id '" + sub + "': " + var4.getMessage());
      }
   }

   public static FightingStyleDef style(ContentId id, JsonObject o) {
      JsonObject m = Json.optObj(o, "mobility");
      FightingStyleDef.Mobility d = FightingStyleDef.Mobility.DEFAULT;

      FightingStyleDef.Mobility mobility;
      try {
         mobility = new FightingStyleDef.Mobility(
            Json.optDouble(m, "dash_distance", d.dashDistanceMultiplier()),
            Json.optDouble(m, "dash_cooldown", d.dashCooldownMultiplier()),
            Json.optDouble(m, "dash_cost", d.dashCostMultiplier()),
            Json.optInt(m, "air_dashes", d.airDashes()),
            Json.optInt(m, "double_jumps", d.extraJumps()),
            Json.optDouble(m, "guard_reduction", d.guardDamageReduction()),
            Json.optDouble(m, "guard_move_speed", d.guardMoveSpeedMultiplier())
         );
      } catch (IllegalArgumentException var6) {
         throw new DataFormatException("mobility: " + var6.getMessage());
      }

      List<FightingStyleDef.ComboDef> combos = Json.list(o, "combos", e -> combo(Json.obj(e, "combo")));
      return new FightingStyleDef(
         id,
         display(ContentType.FIGHTING_STYLE, id, o),
         requirements(o.get("requirements")),
         combos,
         mobility,
         modifiers(o, "passives"),
         unlockPath(o),
         Json.strings(o, "tags")
      );
   }

   private static FightingStyleDef.ComboDef combo(JsonObject o) {
      String key = Json.str(o, "id");
      List<FightingStyleDef.ComboStep> steps = Json.list(o, "steps", e -> {
         JsonObject s = Json.obj(e, "step");
         FightingStyleDef.Input input = enumValue(FightingStyleDef.Input.class, Json.str(s, "input"), "input");

         try {
            return new FightingStyleDef.ComboStep(input, Json.optDouble(s, "damage", 1.0), Json.optInt(s, "window", 12), Json.optId(s, "vfx"));
         } catch (IllegalArgumentException var4) {
            throw new DataFormatException(var4.getMessage());
         }
      });
      if (steps.isEmpty()) {
         throw new DataFormatException("combo '" + key + "' has no steps");
      } else {
         return new FightingStyleDef.ComboDef(key, requirements(o.get("requirements")), steps, Json.optId(o, "finisher_vfx"));
      }
   }

   public static WeaponDef weapon(ContentId id, JsonObject o) {
      List<WeaponDef.Synergy> synergies = Json.list(o, "synergies", e -> {
         JsonObject s = Json.obj(e, "synergy");
         UnlockTarget with;
         if (s.has("power")) {
            with = UnlockTarget.power(Json.id(s, "power"));
         } else {
            if (!s.has("fighting_style")) {
               throw new DataFormatException("synergy needs 'power' or 'fighting_style'");
            }

            with = UnlockTarget.style(Json.id(s, "fighting_style"));
         }

         return new WeaponDef.Synergy(with, modifiers(s, "stats"), Json.optDouble(s, "damage_multiplier", 1.0), Json.optId(s, "vfx"));
      });
      return new WeaponDef(
         id,
         display(ContentType.WEAPON, id, o),
         requirements(o.get("requirements")),
         Json.strings(o, "items"),
         Json.optDouble(o, "damage_bonus", 0.0),
         synergies,
         unlockPath(o),
         Json.strings(o, "tags")
      );
   }

   public static CatalystDef catalyst(ContentId id, JsonObject o) {
      JsonObject u = Json.optObj(o, "unlocks");
      List<UnlockTarget> targets = new ArrayList<>();
      Json.ids(u, "powers").forEach(x -> targets.add(UnlockTarget.power(x)));
      Json.ids(u, "abilities").forEach(x -> targets.add(UnlockTarget.ability(x)));
      Json.ids(u, "modes").forEach(x -> targets.add(UnlockTarget.mode(x)));
      Json.ids(u, "fighting_styles").forEach(x -> targets.add(UnlockTarget.style(x)));
      Json.ids(u, "weapons").forEach(x -> targets.add(UnlockTarget.weapon(x)));
      TextRef hint = o.has("hint") ? text(o.get("hint"), "hint") : null;
      return new CatalystDef(id, display(ContentType.CATALYST, id, o), targets, requirements(o.get("requirements")), hint, Json.optBool(o, "consumable", true));
   }

   public static QuestDef quest(ContentId id, JsonObject o) {
      List<QuestDef.Objective> objectives = Json.list(
         o,
         "objectives",
         e -> {
            JsonObject j = Json.obj(e, "objective");
            String key = Json.str(j, "id");
            int count = Json.optInt(j, "count", 1);
            if (count <= 0) {
               throw new DataFormatException("objective '" + key + "' count must be > 0");
            } else {
               TextRef desc = j.has("description")
                  ? text(j.get("description"), "description")
                  : TextRef.key("animecombat.quest." + id.toKeySuffix() + ".objective." + key);
               return new QuestDef.Objective(key, Json.id(j, "type"), Json.optStr(j, "target", null), count, desc);
            }
         }
      );
      List<Reward> rewards = rewards(o);

      try {
         return new QuestDef(
            id,
            display(ContentType.QUEST, id, o),
            requirements(o.get("requirements")),
            Json.ids(o, "prerequisites"),
            objectives,
            rewards,
            Json.optBool(o, "repeatable", false),
            Json.optBool(o, "auto_claim", false)
         );
      } catch (IllegalArgumentException var5) {
         throw new DataFormatException(var5.getMessage());
      }
   }

   public static QuestlineDef questline(ContentId id, JsonObject o) {
      try {
         return new QuestlineDef(id, display(ContentType.QUESTLINE, id, o), requirements(o.get("requirements")), Json.ids(o, "steps"), rewards(o));
      } catch (IllegalArgumentException var3) {
         throw new DataFormatException(var3.getMessage());
      }
   }

   public static BossDef boss(ContentId id, JsonObject o) {
      try {
         return new BossDef(
            id,
            display(ContentType.BOSS, id, o),
            Json.str(o, "entity"),
            Json.optStr(o, "tag", null),
            Json.optDouble(o, "min_damage_share", 0.1),
            rewards(o),
            Json.optBool(o, "repeat_rewards", false)
         );
      } catch (IllegalArgumentException var3) {
         throw new DataFormatException(var3.getMessage());
      }
   }

   public static RaceDef race(ContentId id, JsonObject o) {
      int color = 0xFFFFFF;
      String c = Json.optStr(o, "color", null);
      if (c != null) {
         try {
            color = (int)Long.parseLong(c.startsWith("#") ? c.substring(1) : c, 16) & 0xFFFFFF;
         } catch (NumberFormatException var5) {
            throw new DataFormatException("race color '" + c + "' is not a hex colour");
         }
      }

      return new RaceDef(
         id,
         display(ContentType.RACE, id, o),
         Json.optStr(o, "group", ""),
         modifiers(o, "modifiers"),
         Json.strings(o, "effects"),
         Json.strings(o, "traits"),
         Json.ids(o, "powers"),
         Json.ids(o, "transformations"),
         Json.strings(o, "tags"),
         Json.optBool(o, "hidden", false),
         color
      );
   }

   public static StructureDef structure(ContentId id, JsonObject o) {
      try {
         return new StructureDef(id, display(ContentType.STRUCTURE, id, o), Json.str(o, "structure"), rewards(o));
      } catch (IllegalArgumentException var3) {
         throw new DataFormatException(var3.getMessage());
      }
   }

   public static CraftDef craft(ContentId id, JsonObject o) {
      try {
         return new CraftDef(id, display(ContentType.CRAFT, id, o), Json.str(o, "item"), Json.optId(o, "catalyst"), Json.optStr(o, "station", null), rewards(o));
      } catch (IllegalArgumentException var3) {
         throw new DataFormatException(var3.getMessage());
      }
   }

   public static List<Reward> rewards(JsonObject o) {
      return Json.list(o, "rewards", e -> reward(Json.obj(e, "reward")));
   }

   private static Reward reward(JsonObject o) {
      String type = Json.str(o, "type");

      return (Reward)(switch (type) {
         case "stat_points" -> new Reward.StatPoints(Json.requireInt(o, "amount"));
         case "base_stat" -> new Reward.BaseStat(Json.id(o, "stat"), Json.requireInt(o, "amount"));
         case "buff" -> new Reward.GrantBuff(Json.id(o, "buff"));
         case "catalyst" -> new Reward.GrantCatalyst(Json.id(o, "catalyst"), Json.optInt(o, "count", 1), Json.optBool(o, "apply_immediately", false));
         case "unlock" -> new Reward.Unlock(unlockTarget(o));
         case "resource" -> new Reward.RestoreResource(Json.id(o, "resource"), Json.optDouble(o, "amount", 1.0E9));
         case "custom" -> {
            Map<String, String> params = new LinkedHashMap<>();
            Json.optObj(o, "params").entrySet().forEach(en -> params.put((String)en.getKey(), ((JsonElement)en.getValue()).getAsString()));
            yield new Reward.Custom(Json.id(o, "id"), params);
         }
         default -> throw new DataFormatException("Unknown reward type '" + type + "'");
      });
   }

   public static UnlockPath unlockPath(JsonObject o) {
      if (!o.has("unlock")) {
         return UnlockPath.NONE;
      } else {
         List<UnlockPath.Stage> stages = Json.list(o, "unlock", e -> {
            JsonObject s = Json.obj(e, "unlock stage");
            MilestoneKind kind = null;

            for (MilestoneKind k : MilestoneKind.values()) {
               if (s.has(k.serialName())) {
                  if (kind != null) {
                     throw new DataFormatException("unlock stage names more than one of quest/questline/boss/structure/craft");
                  }

                  kind = k;
               }
            }

            if (kind == null) {
               throw new DataFormatException("unlock stage needs one of quest/questline/boss/structure/craft");
            } else {
               int count = Json.optInt(s, "count", 1);
               if (count <= 0) {
                  throw new DataFormatException("unlock stage count must be > 0");
               } else {
                  return new UnlockPath.Stage(new Milestone(kind, Json.id(s, kind.serialName())), count, s.has("hint") ? text(s.get("hint"), "hint") : null);
               }
            }
         });
         if (stages.isEmpty()) {
            throw new DataFormatException("'unlock' must list at least one stage");
         } else {
            return new UnlockPath(stages);
         }
      }
   }

   public static ResourceCosts costs(JsonElement e) {
      if (e != null && !e.isJsonNull()) {
         JsonObject o = Json.obj(e, "costs");
         Map<ContentId, Double> m = new HashMap<>();

         for (String key : o.keySet()) {
            double v = Json.optDouble(o, key, 0.0);
            if (v < 0.0) {
               throw new DataFormatException("cost '" + key + "' must be >= 0");
            }

            m.put(Json.parseId(key, "costs"), v);
         }

         return new ResourceCosts(m);
      } else {
         return ResourceCosts.NONE;
      }
   }

   public static int color(String text) {
      String hex = text.startsWith("#") ? text.substring(1) : text;

      try {
         if (hex.length() == 6) {
            return 0xFF000000 | Integer.parseInt(hex, 16);
         }

         if (hex.length() == 8) {
            return (int)Long.parseLong(hex, 16);
         }
      } catch (NumberFormatException var3) {
      }

      throw new DataFormatException("Invalid colour '" + text + "' (expected #RRGGBB or #AARRGGBB)");
   }

   public static UnlockTarget unlockTarget(JsonObject o) {
      for (ContentType t : ContentType.values()) {
         if (t.lockable() && o.has(t.serialName())) {
            return new UnlockTarget(t, Json.id(o, t.serialName()));
         }
      }

      throw new DataFormatException("Expected one of power / ability / mode / fighting_style / weapon");
   }

   public static BuffDef buff(ContentId id, JsonObject o) {
      try {
         return new BuffDef(
            id,
            display(ContentType.BUFF, id, o),
            modifiers(o, "modifiers"),
            Json.optInt(o, "duration", 600),
            enumValue(BuffDef.StackPolicy.class, Json.optStr(o, "stacking", "refresh"), "stacking"),
            Json.optInt(o, "max_stacks", 1)
         );
      } catch (IllegalArgumentException var3) {
         throw new DataFormatException(var3.getMessage());
      }
   }

   public static StatRequirements requirements(JsonElement e) {
      if (e != null && !e.isJsonNull()) {
         JsonObject o = Json.obj(e, "requirements");
         Map<ContentId, Integer> m = new HashMap<>();

         for (String key : o.keySet()) {
            int v = Json.requireInt(o, key);
            if (v < 0) {
               throw new DataFormatException("requirement '" + key + "' must be >= 0");
            }

            m.put(Json.parseId(key, "requirements"), v);
         }

         return new StatRequirements(m);
      } else {
         return StatRequirements.NONE;
      }
   }

   public static List<StatModifier> modifiers(JsonObject o, String key) {
      return Json.list(
         o,
         key,
         e -> {
            JsonObject m = Json.obj(e, "modifier");
            ContentId stat = Json.id(m, "stat");
            if (m.has("add") == m.has("multiply")) {
               throw new DataFormatException("modifier needs exactly one of 'add' or 'multiply'");
            } else {
               return m.has("add")
                  ? new StatModifier(stat, StatModifier.Operation.ADD, Json.optDouble(m, "add", 0.0))
                  : new StatModifier(stat, StatModifier.Operation.MULTIPLY, Json.optDouble(m, "multiply", 0.0));
            }
         }
      );
   }

   public static TextRef text(JsonElement e, String what) {
      if (e.isJsonPrimitive() && e.getAsJsonPrimitive().isString()) {
         return TextRef.literal(e.getAsString());
      } else if (e.isJsonObject() && e.getAsJsonObject().has("translate")) {
         return TextRef.key(Json.str(e.getAsJsonObject(), "translate"));
      } else {
         throw new DataFormatException("'" + what + "' must be a string or {\"translate\": key}");
      }
   }

   static Display display(ContentType type, ContentId id, JsonObject o) {
      Display d = Display.defaults(type, id);
      return new Display(
         o.has("name") ? text(o.get("name"), "name") : d.name(),
         o.has("description") ? text(o.get("description"), "description") : d.description(),
         Json.optStr(o, "icon", null)
      );
   }

   static <E extends Enum<E>> E enumValue(Class<E> type, String text, String what) {
      try {
         return Enum.valueOf(type, text.toUpperCase(Locale.ROOT));
      } catch (IllegalArgumentException var4) {
         throw new DataFormatException("Unknown " + what + " '" + text + "'");
      }
   }
}
