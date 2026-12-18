package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.text.Display;
import java.util.List;

public sealed interface MilestoneDef permits QuestlineDef, BossDef, StructureDef, CraftDef {
   ContentId id();

   Display display();

   MilestoneKind kind();

   List<Reward> rewards();

   boolean repeatRewards();

   default Milestone milestone() {
      return new Milestone(this.kind(), this.id());
   }
}
