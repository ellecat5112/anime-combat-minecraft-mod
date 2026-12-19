package dev.animecombat.core.registry;

import dev.animecombat.core.balance.BalanceDef;
import dev.animecombat.core.buff.BuffDef;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.BossDef;
import dev.animecombat.core.content.CatalystDef;
import dev.animecombat.core.content.CraftDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.MilestoneDef;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.content.QuestlineDef;
import dev.animecombat.core.content.RaceDef;
import dev.animecombat.core.content.Reward;
import dev.animecombat.core.content.StructureDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.resource.CoreResources;
import dev.animecombat.core.resource.ResourceDef;
import dev.animecombat.core.stat.CoreStats;
import dev.animecombat.core.stat.StatDef;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

public final class ContentRegistry {
   public static final ContentRegistry EMPTY = builder().build().registry();
   private final Map<ContentId, StatDef> stats;
   private final Map<ContentId, ResourceDef> resources;
   private final BalanceDef balance;
   private final Map<ContentId, PowerDef> powers;
   private final Map<ContentId, AbilityDef> abilities;
   private final Map<ContentId, ModeStageDef> modes;
   private final Map<ContentId, FightingStyleDef> styles;
   private final Map<ContentId, WeaponDef> weapons;
   private final Map<ContentId, CatalystDef> catalysts;
   private final Map<ContentId, QuestDef> quests;
   private final Map<ContentId, QuestlineDef> questlines;
   private final Map<ContentId, BossDef> bosses;
   private final Map<ContentId, StructureDef> structures;
   private final Map<ContentId, CraftDef> crafts;
   private final Map<ContentId, BuffDef> buffs;
   private final Map<ContentId, RaceDef> races;
   private final Map<ContentId, List<ContentId>> transformationsByQuest;
   private final Map<UnlockTarget, List<CatalystDef>> catalystsByTarget;
   private final Map<UnlockTarget, List<ContentRegistry.RewardSource>> rewardSourcesByTarget;
   private final Map<ContentId, QuestlineDef> questlineByQuest;

   ContentRegistry(ContentRegistry.Builder b) {
      this.stats = freeze(b.stats);
      this.resources = freeze(b.resources);
      this.balance = b.balances.values().stream().max(Comparator.comparingInt(BalanceDef::priority).thenComparing(BalanceDef::id)).orElse(BalanceDef.DEFAULT);
      this.powers = freeze(b.powers);
      this.styles = freeze(b.styles);
      this.weapons = freeze(b.weapons);
      this.catalysts = freeze(b.catalysts);
      this.quests = freeze(b.quests);
      this.questlines = freeze(b.questlines);
      this.bosses = freeze(b.bosses);
      this.structures = freeze(b.structures);
      this.crafts = freeze(b.crafts);
      this.buffs = freeze(b.buffs);
      this.races = freeze(b.races);
      Map<ContentId, List<ContentId>> tq = new HashMap<>();
      java.util.Set<ContentId> lines = new java.util.HashSet<>();
      this.races.values().forEach(r -> lines.addAll(r.transformations()));

      for (ContentId line : lines) {
         PowerDef p = b.powers.get(line);
         if (p != null) {
            for (ModeStageDef m : p.modes()) {
               m.unlockPath().stages().forEach(st -> {
                  if (st.milestone().kind() == MilestoneKind.QUEST) {
                     tq.computeIfAbsent(st.milestone().id(), k -> new ArrayList<>()).add(line);
                  }
               });
            }
         }
      }

      this.transformationsByQuest = freezeLists(tq);
      Map<ContentId, AbilityDef> ab = new LinkedHashMap<>();
      Map<ContentId, ModeStageDef> md = new LinkedHashMap<>();
      this.powers.values().forEach(p -> {
         p.abilities().forEach(a -> ab.put(a.id(), a));
         p.modes().forEach(m -> md.put(m.id(), m));
      });
      this.abilities = freeze(ab);
      this.modes = freeze(md);
      Map<UnlockTarget, List<CatalystDef>> byTarget = new HashMap<>();

      for (CatalystDef c : this.catalysts.values()) {
         for (UnlockTarget t : c.unlocks()) {
            byTarget.computeIfAbsent(t, k -> new ArrayList<>()).add(c);
         }
      }

      this.catalystsByTarget = freezeLists(byTarget);
      Map<UnlockTarget, List<ContentRegistry.RewardSource>> sources = new HashMap<>();
      this.quests.values().forEach(q -> this.indexRewards(new ContentRegistry.RewardSource(ContentType.QUEST, q.id()), q.rewards(), sources));

      for (MilestoneDef m : this.milestoneDefs()) {
         this.indexRewards(new ContentRegistry.RewardSource(m.kind().contentType(), m.id()), m.rewards(), sources);
      }

      this.rewardSourcesByTarget = freezeLists(sources);
      Map<ContentId, QuestlineDef> qlByQuest = new HashMap<>();
      this.questlines.values().forEach(ql -> ql.steps().forEach(q -> qlByQuest.putIfAbsent(q, ql)));
      this.questlineByQuest = Collections.unmodifiableMap(qlByQuest);
   }

   private void indexRewards(ContentRegistry.RewardSource src, List<Reward> rewards, Map<UnlockTarget, List<ContentRegistry.RewardSource>> out) {
      for (Reward r : rewards) {
         if (r instanceof Reward.Unlock u) {
            out.computeIfAbsent(u.target(), k -> new ArrayList<>()).add(src);
         } else if (r instanceof Reward.GrantCatalyst gc && this.catalysts.containsKey(gc.catalyst())) {
            for (UnlockTarget t : this.catalysts.get(gc.catalyst()).unlocks()) {
               out.computeIfAbsent(t, k -> new ArrayList<>()).add(src);
            }
         }
      }
   }

   public static ContentRegistry.Builder builder() {
      return new ContentRegistry.Builder();
   }

   public Optional<StatDef> stat(ContentId id) {
      return Optional.ofNullable(this.stats.get(id));
   }

   public Collection<StatDef> stats() {
      return this.stats.values();
   }

   public Optional<ResourceDef> resource(ContentId id) {
      return Optional.ofNullable(this.resources.get(id));
   }

   public Collection<ResourceDef> resources() {
      return this.resources.values();
   }

   public BalanceDef balance() {
      return this.balance;
   }

   public Optional<PowerDef> power(ContentId id) {
      return Optional.ofNullable(this.powers.get(id));
   }

   public Collection<PowerDef> powers() {
      return this.powers.values();
   }

   public Optional<AbilityDef> ability(ContentId id) {
      return Optional.ofNullable(this.abilities.get(id));
   }

   public Collection<AbilityDef> abilities() {
      return this.abilities.values();
   }

   public Optional<ModeStageDef> mode(ContentId id) {
      return Optional.ofNullable(this.modes.get(id));
   }

   public Collection<ModeStageDef> modes() {
      return this.modes.values();
   }

   public Optional<FightingStyleDef> style(ContentId id) {
      return Optional.ofNullable(this.styles.get(id));
   }

   public Collection<FightingStyleDef> styles() {
      return this.styles.values();
   }

   public Optional<WeaponDef> weapon(ContentId id) {
      return Optional.ofNullable(this.weapons.get(id));
   }

   public Collection<WeaponDef> weapons() {
      return this.weapons.values();
   }

   public Optional<CatalystDef> catalyst(ContentId id) {
      return Optional.ofNullable(this.catalysts.get(id));
   }

   public Collection<CatalystDef> catalysts() {
      return this.catalysts.values();
   }

   public Optional<QuestDef> quest(ContentId id) {
      return Optional.ofNullable(this.quests.get(id));
   }

   public Collection<QuestDef> quests() {
      return this.quests.values();
   }

   public Optional<QuestlineDef> questline(ContentId id) {
      return Optional.ofNullable(this.questlines.get(id));
   }

   public Collection<QuestlineDef> questlines() {
      return this.questlines.values();
   }

   public Optional<BossDef> boss(ContentId id) {
      return Optional.ofNullable(this.bosses.get(id));
   }

   public Collection<BossDef> bosses() {
      return this.bosses.values();
   }

   public Optional<StructureDef> structure(ContentId id) {
      return Optional.ofNullable(this.structures.get(id));
   }

   public Collection<StructureDef> structures() {
      return this.structures.values();
   }

   public Optional<CraftDef> craft(ContentId id) {
      return Optional.ofNullable(this.crafts.get(id));
   }

   public Collection<CraftDef> crafts() {
      return this.crafts.values();
   }

   public Optional<BuffDef> buff(ContentId id) {
      return Optional.ofNullable(this.buffs.get(id));
   }

   public Collection<BuffDef> buffs() {
      return this.buffs.values();
   }

   public Optional<RaceDef> race(ContentId id) {
      return Optional.ofNullable(this.races.get(id));
   }

   public Collection<RaceDef> races() {
      return this.races.values();
   }

   /** The transformation lines (race-gated powers) whose mode stages this quest unlocks; empty for ordinary quests. */
   public List<ContentId> transformationsUnlockedBy(ContentId quest) {
      return this.transformationsByQuest.getOrDefault(quest, List.of());
   }

   /** Whether a slot of this race may take the quest: quests that unlock a race's transformation need that race. */
   public boolean questAllowedForRace(ContentId quest, ContentId race) {
      List<ContentId> lines = this.transformationsUnlockedBy(quest);
      if (lines.isEmpty()) {
         return true;
      } else {
         RaceDef r = race == null ? null : this.races.get(race);
         return r != null && lines.stream().anyMatch(r::allows);
      }
   }

   /** The races that can enter a transformation line. */
   public List<RaceDef> racesWith(ContentId transformation) {
      return this.races.values().stream().filter(r -> r.allows(transformation)).toList();
   }

   public Optional<QuestlineDef> questlineOf(ContentId quest) {
      return Optional.ofNullable(this.questlineByQuest.get(quest));
   }

   public List<MilestoneDef> milestoneDefs() {
      List<MilestoneDef> out = new ArrayList<>();
      out.addAll(this.questlines.values());
      out.addAll(this.bosses.values());
      out.addAll(this.structures.values());
      out.addAll(this.crafts.values());
      return out;
   }

   public Optional<? extends MilestoneDef> milestoneDef(Milestone m) {
      return switch (m.kind()) {
         case QUEST -> Optional.empty();
         case QUESTLINE -> this.questline(m.id());
         case BOSS -> this.boss(m.id());
         case STRUCTURE -> this.structure(m.id());
         case CRAFT -> this.craft(m.id());
      };
   }

   public boolean milestoneExists(Milestone m) {
      return m.kind() == MilestoneKind.QUEST ? this.quests.containsKey(m.id()) : this.milestoneDef(m).isPresent();
   }

   public Optional<? extends Lockable> lockable(UnlockTarget target) {
      return switch (target.type()) {
         case POWER -> this.power(target.id());
         case ABILITY -> this.ability(target.id());
         case MODE -> this.mode(target.id());
         case FIGHTING_STYLE -> this.style(target.id());
         case WEAPON -> this.weapon(target.id());
         default -> Optional.empty();
      };
   }

   public boolean exists(UnlockTarget target) {
      return this.lockable(target).isPresent();
   }

   public Collection<? extends Lockable> lockables(ContentType type) {
      return (Collection<? extends Lockable>)(switch (type) {
         case POWER -> this.powers();
         case ABILITY -> this.abilities();
         case MODE -> this.modes();
         case FIGHTING_STYLE -> this.styles();
         case WEAPON -> this.weapons();
         default -> List.of();
      });
   }

   public List<Lockable> allLockables() {
      List<Lockable> out = new ArrayList<>();

      for (ContentType t : ContentType.values()) {
         if (t.lockable()) {
            out.addAll(this.lockables(t));
         }
      }

      return out;
   }

   public List<CatalystDef> catalystsUnlocking(UnlockTarget target) {
      return this.catalystsByTarget.getOrDefault(target, List.of());
   }

   public List<ContentRegistry.RewardSource> rewardSourcesUnlocking(UnlockTarget target) {
      return this.rewardSourcesByTarget.getOrDefault(target, List.of());
   }

   public int size() {
      return this.stats.size()
         + this.resources.size()
         + this.powers.size()
         + this.abilities.size()
         + this.modes.size()
         + this.styles.size()
         + this.weapons.size()
         + this.catalysts.size()
         + this.quests.size()
         + this.questlines.size()
         + this.bosses.size()
         + this.structures.size()
         + this.crafts.size()
         + this.buffs.size()
         + this.races.size();
   }

   private static <V> Map<ContentId, V> freeze(Map<ContentId, V> m) {
      return Collections.unmodifiableMap(new LinkedHashMap<>(m));
   }

   private static <K, V> Map<K, List<V>> freezeLists(Map<K, List<V>> m) {
      Map<K, List<V>> out = new HashMap<>();
      m.forEach((k, v) -> out.put((K)k, List.copyOf(v)));
      return Collections.unmodifiableMap(out);
   }

   public record BuildResult(ContentRegistry registry, List<ValidationIssue> issues) {
      public BuildResult(ContentRegistry registry, List<ValidationIssue> issues) {
         issues = List.copyOf(issues);
         this.registry = registry;
         this.issues = issues;
      }

      public boolean hasErrors() {
         return this.issues.stream().anyMatch(i -> i.severity() == ValidationIssue.Severity.ERROR);
      }
   }

   public static final class Builder {
      final Map<ContentId, StatDef> stats = new LinkedHashMap<>();
      final Map<ContentId, ResourceDef> resources = new LinkedHashMap<>();
      final Map<ContentId, BalanceDef> balances = new LinkedHashMap<>();
      final Map<ContentId, PowerDef> powers = new LinkedHashMap<>();
      final Map<ContentId, FightingStyleDef> styles = new LinkedHashMap<>();
      final Map<ContentId, WeaponDef> weapons = new LinkedHashMap<>();
      final Map<ContentId, CatalystDef> catalysts = new LinkedHashMap<>();
      final Map<ContentId, QuestDef> quests = new LinkedHashMap<>();
      final Map<ContentId, QuestlineDef> questlines = new LinkedHashMap<>();
      final Map<ContentId, BossDef> bosses = new LinkedHashMap<>();
      final Map<ContentId, StructureDef> structures = new LinkedHashMap<>();
      final Map<ContentId, CraftDef> crafts = new LinkedHashMap<>();
      final Map<ContentId, BuffDef> buffs = new LinkedHashMap<>();
      final Map<ContentId, RaceDef> races = new LinkedHashMap<>();
      final List<ValidationIssue> issues = new ArrayList<>();

      private Builder() {
         CoreStats.defaults().forEach(s -> this.stats.put(s.id(), s));
         CoreResources.defaults().forEach(r -> this.resources.put(r.id(), r));
      }

      public ContentRegistry.Builder stat(StatDef def) {
         this.stats.put(def.id(), def);
         return this;
      }

      public ContentRegistry.Builder resource(ResourceDef def) {
         this.resources.put(def.id(), def);
         return this;
      }

      public ContentRegistry.Builder balance(BalanceDef def) {
         return this.put(this.balances, ContentType.BALANCE, def.id(), def);
      }

      public ContentRegistry.Builder power(PowerDef def) {
         return this.put(this.powers, ContentType.POWER, def.id(), def);
      }

      public ContentRegistry.Builder style(FightingStyleDef def) {
         return this.put(this.styles, ContentType.FIGHTING_STYLE, def.id(), def);
      }

      public ContentRegistry.Builder weapon(WeaponDef def) {
         return this.put(this.weapons, ContentType.WEAPON, def.id(), def);
      }

      public ContentRegistry.Builder catalyst(CatalystDef def) {
         return this.put(this.catalysts, ContentType.CATALYST, def.id(), def);
      }

      public ContentRegistry.Builder quest(QuestDef def) {
         return this.put(this.quests, ContentType.QUEST, def.id(), def);
      }

      public ContentRegistry.Builder questline(QuestlineDef def) {
         return this.put(this.questlines, ContentType.QUESTLINE, def.id(), def);
      }

      public ContentRegistry.Builder boss(BossDef def) {
         return this.put(this.bosses, ContentType.BOSS, def.id(), def);
      }

      public ContentRegistry.Builder structure(StructureDef def) {
         return this.put(this.structures, ContentType.STRUCTURE, def.id(), def);
      }

      public ContentRegistry.Builder craft(CraftDef def) {
         return this.put(this.crafts, ContentType.CRAFT, def.id(), def);
      }

      public ContentRegistry.Builder buff(BuffDef def) {
         return this.put(this.buffs, ContentType.BUFF, def.id(), def);
      }

      public ContentRegistry.Builder race(RaceDef def) {
         return this.put(this.races, ContentType.RACE, def.id(), def);
      }

      public ContentRegistry.Builder issue(ValidationIssue issue) {
         this.issues.add(issue);
         return this;
      }

      private <V> ContentRegistry.Builder put(Map<ContentId, V> map, ContentType type, ContentId id, V def) {
         if (map.putIfAbsent(id, def) != null) {
            this.issues.add(ValidationIssue.error(type, id, "Duplicate definition ignored"));
         }

         return this;
      }

      public ContentRegistry.BuildResult build() {
         List<ValidationIssue> all = new ArrayList<>(this.issues);
         all.addAll(new RegistryValidator(this).run());
         return new ContentRegistry.BuildResult(new ContentRegistry(this), all);
      }
   }

   public record RewardSource(ContentType type, ContentId id) {
   }
}
