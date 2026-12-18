package dev.animecombat.core;

import dev.animecombat.core.balance.DerivedStats;
import dev.animecombat.core.buff.BuffService;
import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.content.QuestlineDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.gate.LoadoutService;
import dev.animecombat.core.gate.RequirementGate;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.progression.RewardService;
import dev.animecombat.core.progression.UnlockLoopService;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.quest.QuestProgress;
import dev.animecombat.core.quest.QuestService;
import dev.animecombat.core.quest.RewardSink;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.resource.ResourceService;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.SlotRules;
import dev.animecombat.core.slot.SlotService;
import dev.animecombat.core.stat.StatCalculator;
import dev.animecombat.core.stat.StatService;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.core.unlock.UnlockResult;
import dev.animecombat.core.unlock.UnlockService;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

public final class ProgressionEngine {
   private final ContentRegistry registry;
   private final StatCalculator stats;
   private final StatService statService;
   private final ResourceService resources;
   private final DerivedStats derived;
   private final BuffService buffs;
   private final UnlockService unlocks;
   private final RequirementGate gate;
   private final LoadoutService loadout;
   private final RewardService rewards;
   private final QuestService quests;
   private final UnlockLoopService loop;
   private final SlotService slots;

   public ProgressionEngine(ContentRegistry registry, SlotRules rules) {
      this(registry, new SlotService(registry, rules));
   }

   public ProgressionEngine(ContentRegistry registry, SlotService slotService) {
      this.registry = registry;
      this.stats = new StatCalculator(registry);
      this.statService = new StatService(registry);
      this.resources = new ResourceService(registry);
      this.derived = new DerivedStats(registry);
      this.buffs = new BuffService(registry);
      this.unlocks = new UnlockService(registry, this.stats);
      this.gate = new RequirementGate(registry, this.stats, this.unlocks);
      this.loadout = new LoadoutService(registry, this.gate);
      this.rewards = new RewardService(registry, this.stats, this.statService, this.buffs, this.unlocks, this.resources, new RewardService.Listener() {
         {
            Objects.requireNonNull(ProgressionEngine.this);
         }

         @Override
         public List<Feedback> onUnlocked(CharacterSlot slot, List<UnlockTarget> unlocked, RewardSink sink) {
            return ProgressionEngine.this.onUnlocked(slot, unlocked, sink);
         }

         @Override
         public List<Feedback> onStatsChanged(CharacterSlot slot, RewardSink sink) {
            return ProgressionEngine.this.quests.refreshStatObjectives(slot, sink);
         }
      });
      this.quests = new QuestService(registry, this.stats, this.rewards, this::onQuestCompleted);
      this.loop = new UnlockLoopService(registry, this.unlocks, this.rewards, this.quests::post);
      this.slots = slotService;
   }

   public ContentRegistry registry() {
      return this.registry;
   }

   public StatCalculator stats() {
      return this.stats;
   }

   public StatService statService() {
      return this.statService;
   }

   public ResourceService resources() {
      return this.resources;
   }

   public DerivedStats derived() {
      return this.derived;
   }

   public BuffService buffs() {
      return this.buffs;
   }

   public UnlockService unlocks() {
      return this.unlocks;
   }

   public RequirementGate gate() {
      return this.gate;
   }

   public LoadoutService loadout() {
      return this.loadout;
   }

   public RewardService rewards() {
      return this.rewards;
   }

   public QuestService quests() {
      return this.quests;
   }

   public UnlockLoopService unlockLoop() {
      return this.loop;
   }

   public SlotService slots() {
      return this.slots;
   }

   public UnlockResult useCatalyst(CharacterSlot slot, ContentId catalystId, RewardSink sink) {
      return this.rewards.afterUnlock(slot, this.unlocks.applyCatalyst(slot, catalystId), sink);
   }

   public UnlockResult grant(CharacterSlot slot, UnlockTarget target, RewardSink sink) {
      return this.rewards.afterUnlock(slot, this.unlocks.grant(slot, target), sink);
   }

   public UnlockResult grantPowerWithEverything(CharacterSlot slot, ContentId power, RewardSink sink) {
      return this.rewards.afterUnlock(slot, this.unlocks.grantPowerWithEverything(slot, power), sink);
   }

   public Outcome allocateStat(CharacterSlot slot, ContentId stat, int points, RewardSink sink) {
      Outcome o = this.statService.allocate(slot, stat, points);
      return o.success() ? o.plus(this.quests.refreshStatObjectives(slot, sink)) : o;
   }

   public Outcome applyBuff(CharacterSlot slot, ContentId buff, String source, RewardSink sink) {
      Outcome o = this.buffs.apply(slot, buff, source);
      return o.success() ? o.plus(this.quests.refreshStatObjectives(slot, sink)) : o;
   }

   public List<Feedback> recordMilestone(CharacterSlot slot, Milestone milestone, RewardSink sink) {
      return this.loop.record(slot, milestone, sink);
   }

   public List<Feedback> postQuestEvent(CharacterSlot slot, QuestEvent event, RewardSink sink) {
      return this.quests.post(slot, event, sink);
   }

   public List<Feedback> tickBuffs(CharacterSlot slot, int ticks) {
      List<ContentId> expired = this.buffs.tick(slot, ticks);
      if (expired.isEmpty()) {
         return List.of();
      } else {
         List<Feedback> fb = new ArrayList<>();
         expired.forEach(b -> fb.add(Feedback.info("animecombat.feedback.buff.expired", b)));
         fb.addAll(this.loadout.revalidate(slot));
         this.resources.clampAll(slot, this.stats.effective(slot));
         return fb;
      }
   }

   private List<Feedback> onUnlocked(CharacterSlot slot, List<UnlockTarget> unlocked, RewardSink sink) {
      List<Feedback> out = new ArrayList<>();

      for (UnlockTarget t : unlocked) {
         out.addAll(this.quests.post(slot, QuestEvent.of(ObjectiveTypes.UNLOCK, t.toString()), sink));
      }

      out.addAll(this.loop.evaluate(slot, sink));
      return out;
   }

   private List<Feedback> onQuestCompleted(CharacterSlot slot, QuestDef quest, RewardSink sink) {
      List<Feedback> out = new ArrayList<>(this.loop.record(slot, new Milestone(MilestoneKind.QUEST, quest.id()), sink));
      QuestlineDef line = this.registry.questlineOf(quest.id()).orElse(null);
      if (line != null) {
         Milestone lineMilestone = line.milestone();
         boolean allDone = line.steps().stream().allMatch(step -> {
            QuestProgress p = slot.quests().get(step);
            return p != null && p.completions() > 0;
         });
         if (allDone && !slot.milestones().has(lineMilestone)) {
            out.addAll(this.loop.record(slot, lineMilestone, sink));
         }
      }

      return out;
   }

   public CharacterSlot freshSlot(String name) {
      return this.slots.fresh(name);
   }
}
