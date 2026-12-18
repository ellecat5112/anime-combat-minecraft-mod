package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import java.util.Map;

public sealed interface Reward
   permits Reward.StatPoints,
   Reward.BaseStat,
   Reward.GrantBuff,
   Reward.GrantCatalyst,
   Reward.Unlock,
   Reward.RestoreResource,
   Reward.Custom {
   public record BaseStat(ContentId stat, int amount) implements Reward {
   }

   public record Custom(ContentId type, Map<String, String> params) implements Reward {
      public Custom(ContentId type, Map<String, String> params) {
         params = Map.copyOf(params);
         this.type = type;
         this.params = params;
      }
   }

   public record GrantBuff(ContentId buff) implements Reward {
   }

   public record GrantCatalyst(ContentId catalyst, int count, boolean applyImmediately) implements Reward {
   }

   public record RestoreResource(ContentId resource, double amount) implements Reward {
   }

   public record StatPoints(int amount) implements Reward {
   }

   public record Unlock(UnlockTarget target) implements Reward {
   }
}
