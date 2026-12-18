package dev.animecombat.core.quest;

import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.content.QuestlineDef;
import dev.animecombat.core.gate.Denial;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.RewardService;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.stat.StatCalculator;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;

public final class QuestService {
   private final ContentRegistry registry;
   private final StatCalculator stats;
   private final RewardService rewards;
   private final QuestService.Listener listener;

   public QuestService(ContentRegistry registry, StatCalculator stats, RewardService rewards, QuestService.Listener listener) {
      this.registry = registry;
      this.stats = stats;
      this.rewards = rewards;
      this.listener = listener;
   }

   public List<Feedback> acceptBlockers(CharacterSlot slot, ContentId questId) {
      QuestDef q = this.registry.quest(questId).orElse(null);
      if (q == null) {
         return new Denial.Unknown(ContentType.QUEST, questId).feedback();
      } else {
         List<Feedback> out = new ArrayList<>();
         QuestProgress p = slot.quests().get(questId);
         if (p != null && p.status() != QuestProgress.Status.COMPLETED) {
            out.add(Feedback.info("animecombat.feedback.quest.already_active", questId));
         } else if (p != null && !q.repeatable()) {
            out.add(Feedback.info("animecombat.feedback.quest.already_completed", questId));
         }

         for (ContentId pre : q.prerequisites()) {
            QuestProgress pp = slot.quests().get(pre);
            if (pp == null || pp.completions() == 0) {
               out.add(Feedback.error("animecombat.feedback.quest.prerequisite", pre));
            }
         }

         StatRequirements req = q.requirements();
         QuestlineDef line = this.registry.questlineOf(questId).orElse(null);
         if (line != null) {
            req = req.and(line.requirements());
            int idx = line.indexOf(questId);
            if (idx > 0) {
               ContentId prev = line.steps().get(idx - 1);
               QuestProgress pp = slot.quests().get(prev);
               if ((pp == null || pp.completions() == 0) && !q.prerequisites().contains(prev)) {
                  out.add(Feedback.error("animecombat.feedback.quest.previous_step", line.id(), prev));
               }
            }
         }

         req.check(this.stats.effective(slot)).forEach(s -> out.addAll(new Denial.Stats(s).feedback()));
         return out;
      }
   }

   public Outcome accept(CharacterSlot slot, ContentId questId, RewardSink sink) {
      List<Feedback> blockers = this.acceptBlockers(slot, questId);
      if (!blockers.isEmpty()) {
         return Outcome.fail(blockers);
      } else {
         QuestProgress existing = slot.quests().get(questId);
         if (existing != null) {
            existing.restart();
         } else {
            slot.mutableQuests().put(questId, QuestProgress.started(questId));
         }

         List<Feedback> fb = new ArrayList<>();
         fb.add(Feedback.success("animecombat.feedback.quest.accepted", questId));
         fb.addAll(this.refreshStatObjectives(slot, sink));
         return new Outcome(true, fb);
      }
   }

   public Outcome abandon(CharacterSlot slot, ContentId questId) {
      QuestProgress p = slot.quests().get(questId);
      if (p != null && p.status() != QuestProgress.Status.COMPLETED) {
         if (p.completions() > 0) {
            p.markClaimedWithoutIncrement();
         } else {
            slot.mutableQuests().remove(questId);
         }

         return Outcome.ok(Feedback.info("animecombat.feedback.quest.abandoned", questId));
      } else {
         return Outcome.fail(Feedback.error("animecombat.feedback.quest.not_active", questId));
      }
   }

   public List<Feedback> post(CharacterSlot slot, QuestEvent event, RewardSink sink) {
      List<Feedback> out = new ArrayList<>();

      for (QuestProgress p : List.copyOf(slot.quests().values())) {
         if (p.status() == QuestProgress.Status.ACTIVE) {
            QuestDef q = this.registry.quest(p.questId()).orElse(null);
            if (q != null) {
               boolean changed = false;

               for (QuestDef.Objective o : q.objectives()) {
                  if (event.matches(o)) {
                     int before = p.progress(o.key());
                     int after = Math.min(o.count(), before + event.amount());
                     if (after != before) {
                        p.setProgress(o.key(), after);
                        out.add(Feedback.info("animecombat.feedback.quest.progress", q.id(), o.key(), after, o.count()));
                        changed = true;
                     }
                  }
               }

               if (changed) {
                  out.addAll(this.checkReady(slot, q, p, sink));
               }
            }
         }
      }

      return out;
   }

   public List<Feedback> refreshStatObjectives(CharacterSlot slot, RewardSink sink) {
      List<Feedback> out = new ArrayList<>();
      StatBlock eff = null;

      for (QuestProgress p : List.copyOf(slot.quests().values())) {
         if (p.status() == QuestProgress.Status.ACTIVE) {
            QuestDef q = this.registry.quest(p.questId()).orElse(null);
            if (q != null) {
               boolean changed = false;

               for (QuestDef.Objective o : q.objectives()) {
                  if (o.type().equals(ObjectiveTypes.REACH_STAT)) {
                     if (eff == null) {
                        eff = this.stats.effective(slot);
                     }

                     int value = Math.min(o.count(), eff.get(ContentId.parse(o.target())));
                     if (value > p.progress(o.key())) {
                        p.setProgress(o.key(), value);
                        changed = true;
                     }
                  }
               }

               if (changed) {
                  out.addAll(this.checkReady(slot, q, p, sink));
               }
            }
         }
      }

      return out;
   }

   public Outcome claim(CharacterSlot slot, ContentId questId, RewardSink sink) {
      QuestDef q = this.registry.quest(questId).orElse(null);
      if (q == null) {
         return Outcome.fail(new Denial.Unknown(ContentType.QUEST, questId).feedback());
      } else {
         QuestProgress p = slot.quests().get(questId);
         if (p == null || p.status() == QuestProgress.Status.COMPLETED) {
            return Outcome.fail(Feedback.error("animecombat.feedback.quest.not_active", questId));
         } else if (p.status() != QuestProgress.Status.READY) {
            return Outcome.fail(Feedback.error("animecombat.feedback.quest.not_ready", questId));
         } else {
            p.markClaimed();
            List<Feedback> fb = new ArrayList<>();
            fb.add(Feedback.success("animecombat.feedback.quest.claimed", questId));
            fb.addAll(this.rewards.grantAll(slot, q.rewards(), "quest", sink));
            fb.addAll(this.listener.onQuestCompleted(slot, q, sink));
            fb.addAll(this.refreshStatObjectives(slot, sink));
            return new Outcome(true, fb);
         }
      }
   }

   private List<Feedback> checkReady(CharacterSlot slot, QuestDef q, QuestProgress p, RewardSink sink) {
      boolean done = q.objectives().stream().allMatch(o -> p.progress(o.key()) >= o.count());
      if (!done) {
         return List.of();
      } else {
         p.setStatus(QuestProgress.Status.READY);
         return q.autoClaim() ? this.claim(slot, q.id(), sink).feedback() : List.of(Feedback.success("animecombat.feedback.quest.ready", q.id()));
      }
   }

   public interface Listener {
      List<Feedback> onQuestCompleted(CharacterSlot var1, QuestDef var2, RewardSink var3);
   }
}
