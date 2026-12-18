package dev.animecombat.core.quest;

import dev.animecombat.core.content.Reward;
import dev.animecombat.core.id.ContentId;

public interface RewardSink {
   RewardSink APPLY_DIRECTLY = (catalyst, count) -> false;

   boolean giveCatalyst(ContentId var1, int var2);

   default void custom(Reward.Custom reward) {
   }
}
