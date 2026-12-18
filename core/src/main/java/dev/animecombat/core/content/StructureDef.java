package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.text.Display;
import java.util.List;

public record StructureDef(ContentId id, Display display, String structure, List<Reward> rewards) implements MilestoneDef {
   public StructureDef(ContentId id, Display display, String structure, List<Reward> rewards) {
      rewards = List.copyOf(rewards);
      if (structure != null && !structure.isBlank()) {
         this.id = id;
         this.display = display;
         this.structure = structure;
         this.rewards = rewards;
      } else {
         throw new IllegalArgumentException("structure needs 'structure'");
      }
   }

   @Override
   public MilestoneKind kind() {
      return MilestoneKind.STRUCTURE;
   }

   @Override
   public boolean repeatRewards() {
      return false;
   }
}
