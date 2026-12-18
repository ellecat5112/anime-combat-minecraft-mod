package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import dev.animecombat.core.text.TextRef;
import java.util.List;
import java.util.Optional;

public record QuestDef(
   ContentId id,
   Display display,
   StatRequirements requirements,
   List<ContentId> prerequisites,
   List<QuestDef.Objective> objectives,
   List<Reward> rewards,
   boolean repeatable,
   boolean autoClaim
) {
   public QuestDef(
      ContentId id,
      Display display,
      StatRequirements requirements,
      List<ContentId> prerequisites,
      List<QuestDef.Objective> objectives,
      List<Reward> rewards,
      boolean repeatable,
      boolean autoClaim
   ) {
      prerequisites = List.copyOf(prerequisites);
      objectives = List.copyOf(objectives);
      rewards = List.copyOf(rewards);
      if (objectives.isEmpty()) {
         throw new IllegalArgumentException("Quest " + id + " has no objectives");
      } else if (objectives.stream().map(QuestDef.Objective::key).distinct().count() != objectives.size()) {
         throw new IllegalArgumentException("Quest " + id + " has duplicate objective keys");
      } else {
         this.id = id;
         this.display = display;
         this.requirements = requirements;
         this.prerequisites = prerequisites;
         this.objectives = objectives;
         this.rewards = rewards;
         this.repeatable = repeatable;
         this.autoClaim = autoClaim;
      }
   }

   public Optional<QuestDef.Objective> objective(String key) {
      return this.objectives.stream().filter(o -> o.key().equals(key)).findFirst();
   }

   public record Objective(String key, ContentId type, String target, int count, TextRef description) {
      public Objective(String key, ContentId type, String target, int count, TextRef description) {
         if (count <= 0) {
            throw new IllegalArgumentException("Objective " + key + " count must be > 0");
         } else {
            this.key = key;
            this.type = type;
            this.target = target;
            this.count = count;
            this.description = description;
         }
      }
   }
}
