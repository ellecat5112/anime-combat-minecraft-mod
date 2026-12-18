package dev.animecombat.core.buff;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Optional;

public final class BuffService {
   private final ContentRegistry registry;

   public BuffService(ContentRegistry registry) {
      this.registry = registry;
   }

   public Outcome apply(CharacterSlot slot, ContentId buffId, String source) {
      BuffDef def = this.registry.buff(buffId).orElse(null);
      if (def == null) {
         return Outcome.fail(Feedback.error("animecombat.feedback.unknown_content", "buff", String.valueOf(buffId)));
      } else {
         int duration = def.permanent() ? -1 : def.durationTicks();
         Optional<ActiveBuff> existing = this.find(slot, buffId);
         if (existing.isEmpty()) {
            slot.mutableBuffs().add(new ActiveBuff(buffId, duration, 1, source));
            return Outcome.ok(Feedback.success("animecombat.feedback.buff.applied", buffId));
         } else {
            ActiveBuff a = existing.get();
            switch (def.stacking()) {
               case IGNORE:
                  return Outcome.fail(Feedback.info("animecombat.feedback.buff.refreshed", buffId));
               case REFRESH:
                  a.setRemainingTicks(duration);
                  break;
               case EXTEND:
                  a.setRemainingTicks(def.permanent() ? -1 : a.remainingTicks() + duration);
                  break;
               case STACK:
                  a.setRemainingTicks(duration);
                  if (a.stacks() >= def.maxStacks()) {
                     return Outcome.ok(Feedback.info("animecombat.feedback.buff.max_stacks", buffId, def.maxStacks()));
                  }

                  a.setStacks(a.stacks() + 1);
                  return Outcome.ok(Feedback.success("animecombat.feedback.buff.applied", buffId));
            }

            return Outcome.ok(Feedback.info("animecombat.feedback.buff.refreshed", buffId));
         }
      }
   }

   public List<ContentId> tick(CharacterSlot slot, int ticks) {
      List<ContentId> expired = new ArrayList<>();
      Iterator<ActiveBuff> it = slot.mutableBuffs().iterator();

      while (it.hasNext()) {
         ActiveBuff a = it.next();
         if (a.tick(ticks)) {
            it.remove();
            expired.add(a.buffId());
         }
      }

      return expired;
   }

   public boolean remove(CharacterSlot slot, ContentId buffId) {
      return slot.mutableBuffs().removeIf(a -> a.buffId().equals(buffId));
   }

   public Optional<ActiveBuff> find(CharacterSlot slot, ContentId buffId) {
      return slot.buffs().stream().filter(a -> a.buffId().equals(buffId)).findFirst();
   }
}
