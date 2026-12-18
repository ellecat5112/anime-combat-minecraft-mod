package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.text.Display;
import java.util.List;

public record CraftDef(ContentId id, Display display, String item, ContentId catalyst, String station, List<Reward> rewards) implements MilestoneDef {
   public CraftDef(ContentId id, Display display, String item, ContentId catalyst, String station, List<Reward> rewards) {
      rewards = List.copyOf(rewards);
      if (item != null && !item.isBlank()) {
         this.id = id;
         this.display = display;
         this.item = item;
         this.catalyst = catalyst;
         this.station = station;
         this.rewards = rewards;
      } else {
         throw new IllegalArgumentException("craft needs an 'item'");
      }
   }

   @Override
   public MilestoneKind kind() {
      return MilestoneKind.CRAFT;
   }

   @Override
   public boolean repeatRewards() {
      return false;
   }
}
