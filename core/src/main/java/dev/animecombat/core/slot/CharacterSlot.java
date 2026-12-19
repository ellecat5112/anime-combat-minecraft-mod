package dev.animecombat.core.slot;

import dev.animecombat.core.buff.ActiveBuff;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.MilestoneLog;
import dev.animecombat.core.quest.QuestProgress;
import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.UUID;

public final class CharacterSlot {
   private final UUID slotId;
   private String name;
   private final long createdAt;
   private final Map<ContentId, Integer> baseStats = new TreeMap<>();
   private int unspentStatPoints;
   private final EnumMap<ContentType, Set<ContentId>> unlocked = new EnumMap<>(ContentType.class);
   private final List<ActiveBuff> buffs = new ArrayList<>();
   private final Map<ContentId, QuestProgress> quests = new LinkedHashMap<>();
   private final Map<ContentId, Double> resources = new TreeMap<>();
   private final MilestoneLog milestones = new MilestoneLog();
   private final Loadout loadout = new Loadout();
   private ContentId race;
   private ContentId transformation;

   public CharacterSlot(UUID slotId, String name, long createdAt) {
      this.slotId = Objects.requireNonNull(slotId);
      this.name = Objects.requireNonNull(name);
      this.createdAt = createdAt;

      for (ContentType t : ContentType.values()) {
         if (t.lockable()) {
            this.unlocked.put(t, new TreeSet<>());
         }
      }
   }

   public UUID slotId() {
      return this.slotId;
   }

   public String name() {
      return this.name;
   }

   public long createdAt() {
      return this.createdAt;
   }

   public void setName(String name) {
      this.name = Objects.requireNonNull(name);
   }

   /** The slot's race, or empty before the player picks one in the Races tab. */
   public java.util.Optional<ContentId> race() {
      return java.util.Optional.ofNullable(this.race);
   }

   public void setRace(ContentId race) {
      this.race = race;
   }

   /** The transformation line the Transform key enters (one of the race's lines). */
   public java.util.Optional<ContentId> transformation() {
      return java.util.Optional.ofNullable(this.transformation);
   }

   public void setTransformation(ContentId transformation) {
      this.transformation = transformation;
   }

   public Map<ContentId, Integer> baseStats() {
      return Collections.unmodifiableMap(this.baseStats);
   }

   public void setBaseStat(ContentId stat, int value) {
      this.baseStats.put(stat, value);
   }

   public int unspentStatPoints() {
      return this.unspentStatPoints;
   }

   public void setUnspentStatPoints(int points) {
      this.unspentStatPoints = Math.max(0, points);
   }

   public Map<ContentId, Double> resources() {
      return Collections.unmodifiableMap(this.resources);
   }

   public void setResource(ContentId resource, double value) {
      this.resources.put(resource, Math.max(0.0, value));
   }

   public MilestoneLog milestones() {
      return this.milestones;
   }

   public boolean isUnlocked(UnlockTarget target) {
      return this.unlocked.get(target.type()).contains(target.id());
   }

   public boolean isUnlocked(ContentType type, ContentId id) {
      Set<ContentId> set = this.unlocked.get(type);
      return set != null && set.contains(id);
   }

   public Set<ContentId> unlocked(ContentType type) {
      Set<ContentId> set = this.unlocked.get(type);
      return set == null ? Set.of() : Collections.unmodifiableSet(set);
   }

   public boolean addUnlock(UnlockTarget target) {
      return this.unlocked.get(target.type()).add(target.id());
   }

   public boolean removeUnlock(UnlockTarget target) {
      return this.unlocked.get(target.type()).remove(target.id());
   }

   public List<ActiveBuff> buffs() {
      return Collections.unmodifiableList(this.buffs);
   }

   public List<ActiveBuff> mutableBuffs() {
      return this.buffs;
   }

   public Map<ContentId, QuestProgress> quests() {
      return Collections.unmodifiableMap(this.quests);
   }

   public Map<ContentId, QuestProgress> mutableQuests() {
      return this.quests;
   }

   public Loadout loadout() {
      return this.loadout;
   }

   public void equipPower(ContentId power) {
      this.loadout.setPower(power);
   }

   public void equipStyle(ContentId style) {
      this.loadout.setStyle(style);
   }

   public void bindAbility(int index, ContentId ability) {
      this.loadout.setAbility(index, ability);
   }

   public void unbindAbility(ContentId ability) {
      this.loadout.unbind(ability);
   }

   public void wipe() {
      this.baseStats.clear();
      this.unspentStatPoints = 0;
      this.unlocked.values().forEach(Set::clear);
      this.buffs.clear();
      this.quests.clear();
      this.resources.clear();
      this.milestones.clear();
      this.loadout.clear();
      this.race = null;
      this.transformation = null;
   }

   public CharacterSlot copy() {
      CharacterSlot c = new CharacterSlot(this.slotId, this.name, this.createdAt);
      c.baseStats.putAll(this.baseStats);
      c.unspentStatPoints = this.unspentStatPoints;
      this.unlocked.forEach((t, s) -> c.unlocked.get(t).addAll(s));
      this.buffs.forEach(b -> c.buffs.add(b.copy()));
      this.quests.forEach((k, v) -> c.quests.put(k, v.copy()));
      c.resources.putAll(this.resources);
      c.milestones.copyFrom(this.milestones);
      c.loadout.copyFrom(this.loadout);
      c.race = this.race;
      c.transformation = this.transformation;
      return c;
   }
}
