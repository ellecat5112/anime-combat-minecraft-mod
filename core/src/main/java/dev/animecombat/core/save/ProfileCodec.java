package dev.animecombat.core.save;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonPrimitive;
import dev.animecombat.core.buff.ActiveBuff;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.data.DataFormatException;
import dev.animecombat.core.data.Json;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.quest.QuestProgress;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.PlayerProfile;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

public final class ProfileCodec {
   public static final int VERSION = 2;

   private ProfileCodec() {
   }

   public static JsonObject encode(PlayerProfile profile) {
      JsonObject root = new JsonObject();
      root.addProperty("schema", 2);
      root.addProperty("owner", profile.owner().toString());
      root.addProperty("active_slot", profile.activeIndex());
      JsonArray slots = new JsonArray();
      profile.slots().forEach(s -> slots.add(encodeSlot(s)));
      root.add("slots", slots);
      return root;
   }

   public static JsonObject encodeSlot(CharacterSlot s) {
      JsonObject o = new JsonObject();
      o.addProperty("id", s.slotId().toString());
      o.addProperty("name", s.name());
      o.addProperty("created_at", s.createdAt());
      o.addProperty("stat_points", s.unspentStatPoints());
      JsonObject base = new JsonObject();
      s.baseStats().forEach((k, v) -> base.addProperty(k.toString(), v));
      o.add("base_stats", base);
      JsonObject unlocked = new JsonObject();

      for (ContentType t : ContentType.values()) {
         if (t.lockable()) {
            JsonArray arr = new JsonArray();
            s.unlocked(t).forEach(id -> arr.add(id.toString()));
            unlocked.add(t.serialName(), arr);
         }
      }

      o.add("unlocked", unlocked);
      JsonObject loadout = new JsonObject();
      s.loadout().power().ifPresent(p -> loadout.addProperty("power", p.toString()));
      s.loadout().style().ifPresent(p -> loadout.addProperty("fighting_style", p.toString()));
      JsonArray bar = new JsonArray();
      s.loadout().abilityBar().forEach(a -> bar.add((JsonElement)(a == null ? JsonNull.INSTANCE : new JsonPrimitive(a.toString()))));
      loadout.add("ability_bar", bar);
      o.add("loadout", loadout);
      s.race().ifPresent(r -> o.addProperty("race", r.toString()));
      s.transformation().ifPresent(t -> o.addProperty("transformation", t.toString()));
      JsonArray buffs = new JsonArray();

      for (ActiveBuff b : s.buffs()) {
         JsonObject bo = new JsonObject();
         bo.addProperty("id", b.buffId().toString());
         bo.addProperty("remaining", b.remainingTicks());
         bo.addProperty("stacks", b.stacks());
         bo.addProperty("source", b.source());
         buffs.add(bo);
      }

      o.add("buffs", buffs);
      JsonObject quests = new JsonObject();
      s.quests().forEach((id, p) -> {
         JsonObject qo = new JsonObject();
         qo.addProperty("status", p.status().name().toLowerCase(Locale.ROOT));
         qo.addProperty("completions", p.completions());
         JsonObject prog = new JsonObject();
         p.progressView().forEach(prog::addProperty);
         qo.add("progress", prog);
         quests.add(id.toString(), qo);
      });
      o.add("quests", quests);
      JsonObject resources = new JsonObject();
      s.resources().forEach((k, v) -> resources.addProperty(k.toString(), Math.round(v * 100.0) / 100.0));
      o.add("resources", resources);
      JsonObject milestones = new JsonObject();
      s.milestones().view().forEach((m, n) -> milestones.addProperty(m.toString(), n));
      o.add("milestones", milestones);
      return o;
   }

   public static PlayerProfile decode(JsonObject root) {
      root = migrate(root);
      UUID owner = UUID.fromString(Json.str(root, "owner"));
      PlayerProfile profile = new PlayerProfile(owner);
      List<CharacterSlot> slots = new ArrayList<>();

      for (JsonElement e : Json.optArray(root, "slots")) {
         slots.add(decodeSlot(Json.obj(e, "slot")));
      }

      profile.restore(slots, Json.optInt(root, "active_slot", 0));
      return profile;
   }

   public static CharacterSlot decodeSlot(JsonObject o) {
      CharacterSlot s = new CharacterSlot(UUID.fromString(Json.str(o, "id")), Json.str(o, "name"), o.has("created_at") ? o.get("created_at").getAsLong() : 0L);
      s.setUnspentStatPoints(Json.optInt(o, "stat_points", 0));
      Json.optObj(o, "base_stats")
         .entrySet()
         .forEach(en -> ContentId.tryParse((String)en.getKey()).ifPresent(id -> s.setBaseStat(id, ((JsonElement)en.getValue()).getAsInt())));
      JsonObject unlocked = Json.optObj(o, "unlocked");

      for (ContentType t : ContentType.values()) {
         if (t.lockable()) {
            for (JsonElement e : Json.optArray(unlocked, t.serialName())) {
               ContentId.tryParse(e.getAsString()).ifPresent(id -> s.addUnlock(new UnlockTarget(t, id)));
            }
         }
      }

      optId(o, "race").ifPresent(s::setRace);
      optId(o, "transformation").ifPresent(s::setTransformation);
      JsonObject loadout = Json.optObj(o, "loadout");
      optId(loadout, "power").ifPresent(s::equipPower);
      optId(loadout, "fighting_style").ifPresent(s::equipStyle);
      JsonArray bar = Json.optArray(loadout, "ability_bar");

      for (int i = 0; i < Math.min(bar.size(), 4); i++) {
         JsonElement e = bar.get(i);
         if (e != null && !e.isJsonNull()) {
            int idx = i;
            ContentId.tryParse(e.getAsString()).ifPresent(id -> s.bindAbility(idx, id));
         }
      }

      for (JsonElement e : Json.optArray(o, "buffs")) {
         JsonObject bo = Json.obj(e, "buff");
         ContentId.tryParse(Json.str(bo, "id"))
            .ifPresent(
               id -> s.mutableBuffs().add(new ActiveBuff(id, Json.optInt(bo, "remaining", -1), Json.optInt(bo, "stacks", 1), Json.optStr(bo, "source", "")))
            );
      }

      Json.optObj(o, "quests").entrySet().forEach(en -> ContentId.tryParse((String)en.getKey()).ifPresent(id -> {
         JsonObject qo = Json.obj((JsonElement)en.getValue(), "quest");

         QuestProgress.Status status;
         try {
            status = QuestProgress.Status.valueOf(Json.optStr(qo, "status", "active").toUpperCase(Locale.ROOT));
         } catch (IllegalArgumentException var6x) {
            status = QuestProgress.Status.ACTIVE;
         }

         Map<String, Integer> progress = new LinkedHashMap<>();
         Json.optObj(qo, "progress").entrySet().forEach(pe -> progress.put((String)pe.getKey(), ((JsonElement)pe.getValue()).getAsInt()));
         s.mutableQuests().put(id, new QuestProgress(id, status, progress, Json.optInt(qo, "completions", 0)));
      }));
      Json.optObj(o, "resources")
         .entrySet()
         .forEach(en -> ContentId.tryParse((String)en.getKey()).ifPresent(id -> s.setResource(id, ((JsonElement)en.getValue()).getAsDouble())));
      Json.optObj(o, "milestones")
         .entrySet()
         .forEach(en -> parseMilestone((String)en.getKey()).ifPresent(m -> s.milestones().set(m, ((JsonElement)en.getValue()).getAsInt())));
      return s;
   }

   static JsonObject migrate(JsonObject root) {
      int version = Json.optInt(root, "schema", 1);
      if (version > 2) {
         throw new DataFormatException("Save schema " + version + " is newer than supported 2");
      } else {
         if (version < 2) {
            Map<String, String> renames = Map.of(
               "animecombat:agility", "animecombat:stamina", "animecombat:vitality", "animecombat:hp", "animecombat:technique", "animecombat:defense"
            );

            for (JsonElement e : Json.optArray(root, "slots")) {
               if (e.isJsonObject()) {
                  JsonObject base = Json.optObj(e.getAsJsonObject(), "base_stats");
                  renames.forEach((from, to) -> {
                     if (base.has(from) && !base.has(to)) {
                        base.add(to, base.get(from));
                     }

                     base.remove(from);
                  });
               }
            }

            root.addProperty("schema", 2);
         }

         return root;
      }
   }

   static Optional<Milestone> parseMilestone(String key) {
      int slash = key.indexOf(47);
      return slash < 0
         ? Optional.empty()
         : MilestoneKind.bySerialName(key.substring(0, slash)).flatMap(kind -> ContentId.tryParse(key.substring(slash + 1)).map(id -> new Milestone(kind, id)));
   }

   private static Optional<ContentId> optId(JsonObject o, String key) {
      return o.has(key) && !o.get(key).isJsonNull() ? ContentId.tryParse(o.get(key).getAsString()) : Optional.empty();
   }
}
