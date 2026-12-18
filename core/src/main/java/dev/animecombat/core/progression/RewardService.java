package dev.animecombat.core.progression;

import dev.animecombat.core.buff.BuffService;
import dev.animecombat.core.content.Reward;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.quest.RewardSink;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.resource.ResourceService;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.stat.StatCalculator;
import dev.animecombat.core.stat.StatService;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.core.unlock.UnlockResult;
import dev.animecombat.core.unlock.UnlockService;
import java.util.ArrayList;
import java.util.List;

public final class RewardService {
   private final ContentRegistry registry;
   private final StatCalculator stats;
   private final StatService statService;
   private final BuffService buffs;
   private final UnlockService unlocks;
   private final ResourceService resources;
   private final RewardService.Listener listener;

   public RewardService(
      ContentRegistry registry,
      StatCalculator stats,
      StatService statService,
      BuffService buffs,
      UnlockService unlocks,
      ResourceService resources,
      RewardService.Listener listener
   ) {
      this.registry = registry;
      this.stats = stats;
      this.statService = statService;
      this.buffs = buffs;
      this.unlocks = unlocks;
      this.resources = resources;
      this.listener = listener;
   }

   public List<Feedback> grantAll(CharacterSlot slot, List<Reward> rewards, String source, RewardSink sink) {
      List<Feedback> out = new ArrayList<>();
      boolean statsChanged = false;

      for (Reward r : rewards) {
         out.addAll(this.grant(slot, r, source, sink));
         statsChanged |= r instanceof Reward.BaseStat || r instanceof Reward.GrantBuff;
      }

      if (statsChanged) {
         out.addAll(this.listener.onStatsChanged(slot, sink));
      }

      return out;
   }

   private List<Feedback> grant(CharacterSlot slot, Reward reward, String source, RewardSink sink) {
      return switch (reward) {
         case Reward.StatPoints sp -> this.statService.grantPoints(slot, sp.amount()).feedback();
         case Reward.BaseStat bs -> this.statService.addBase(slot, bs.stat(), bs.amount()).feedback();
         case Reward.GrantBuff gb -> this.buffs.apply(slot, gb.buff(), source).feedback();
         case Reward.GrantCatalyst gc -> !gc.applyImmediately() && sink.giveCatalyst(gc.catalyst(), gc.count())
            ? List.of(Feedback.success("animecombat.feedback.quest.catalyst_granted", gc.catalyst(), gc.count()))
            : this.afterUnlock(slot, this.unlocks.applyCatalyst(slot, gc.catalyst()), sink).feedback();
         case Reward.Unlock u -> this.afterUnlock(slot, this.unlocks.grant(slot, u.target()), sink).feedback();
         case Reward.RestoreResource rr -> {
            double v = this.resources.add(slot, rr.resource(), rr.amount(), this.stats.effective(slot));
            yield List.of(Feedback.success("animecombat.feedback.resource.restored", rr.resource(), (int)Math.round(v)));
         }
         case Reward.Custom c -> {
            sink.custom(c);
            yield List.of();
         }
         default -> throw new MatchException(null, null);
      };
   }

   public UnlockResult afterUnlock(CharacterSlot slot, UnlockResult r, RewardSink sink) {
      if (r.success() && !r.newlyUnlocked().isEmpty()) {
         List<Feedback> fb = new ArrayList<>(r.feedback());
         fb.addAll(this.listener.onUnlocked(slot, r.newlyUnlocked(), sink));
         return new UnlockResult(r.status(), r.newlyUnlocked(), fb);
      } else {
         return r;
      }
   }

   public ContentRegistry registry() {
      return this.registry;
   }

   public interface Listener {
      List<Feedback> onUnlocked(CharacterSlot var1, List<UnlockTarget> var2, RewardSink var3);

      List<Feedback> onStatsChanged(CharacterSlot var1, RewardSink var2);
   }
}
