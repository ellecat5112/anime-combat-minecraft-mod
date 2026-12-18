package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import java.util.List;

public record QuestlineDef(ContentId id, Display display, StatRequirements requirements, List<ContentId> steps, List<Reward> rewards) implements MilestoneDef {
   public QuestlineDef(ContentId id, Display display, StatRequirements requirements, List<ContentId> steps, List<Reward> rewards) {
      steps = List.copyOf(steps);
      rewards = List.copyOf(rewards);
      if (steps.isEmpty()) {
         throw new IllegalArgumentException("Questline " + id + " has no steps");
      } else if (steps.stream().distinct().count() != steps.size()) {
         throw new IllegalArgumentException("Questline " + id + " lists a quest twice");
      } else {
         this.id = id;
         this.display = display;
         this.requirements = requirements;
         this.steps = steps;
         this.rewards = rewards;
      }
   }

   @Override
   public MilestoneKind kind() {
      return MilestoneKind.QUESTLINE;
   }

   @Override
   public boolean repeatRewards() {
      return false;
   }

   public int indexOf(ContentId quest) {
      return this.steps.indexOf(quest);
   }
}
