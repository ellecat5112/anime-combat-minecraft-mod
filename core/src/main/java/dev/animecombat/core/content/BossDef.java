package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.text.Display;
import java.util.List;

public record BossDef(ContentId id, Display display, String entity, String tag, double minDamageShare, List<Reward> rewards, boolean repeatRewards)
   implements MilestoneDef {
   public BossDef(ContentId id, Display display, String entity, String tag, double minDamageShare, List<Reward> rewards, boolean repeatRewards) {
      rewards = List.copyOf(rewards);
      if (entity == null || entity.isBlank()) {
         throw new IllegalArgumentException("boss needs an 'entity'");
      } else if (!(minDamageShare < 0.0) && !(minDamageShare > 1.0)) {
         this.id = id;
         this.display = display;
         this.entity = entity;
         this.tag = tag;
         this.minDamageShare = minDamageShare;
         this.rewards = rewards;
         this.repeatRewards = repeatRewards;
      } else {
         throw new IllegalArgumentException("min_damage_share must be within [0,1]");
      }
   }

   @Override
   public MilestoneKind kind() {
      return MilestoneKind.BOSS;
   }
}
