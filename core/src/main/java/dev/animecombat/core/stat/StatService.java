package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.text.Feedback;

public final class StatService {
   private final ContentRegistry registry;

   public StatService(ContentRegistry registry) {
      this.registry = registry;
   }

   public Outcome allocate(CharacterSlot slot, ContentId stat, int points) {
      StatDef def = this.registry.stat(stat).orElse(null);
      if (def != null && points > 0) {
         if (slot.unspentStatPoints() < points) {
            return Outcome.fail(Feedback.error("animecombat.feedback.stat.not_enough_points", points, slot.unspentStatPoints()));
         } else {
            int current = currentBase(slot, def);
            int room = def.max() - current;
            if (room <= 0) {
               return Outcome.fail(Feedback.error("animecombat.feedback.stat.at_max", stat, def.max()));
            } else {
               int spent = Math.min(points, room);
               slot.setBaseStat(stat, current + spent);
               slot.setUnspentStatPoints(slot.unspentStatPoints() - spent);
               return Outcome.ok(Feedback.success("animecombat.feedback.stat.allocated", spent, stat, current + spent));
            }
         }
      } else {
         return Outcome.fail(Feedback.error("animecombat.feedback.unknown_content", "stat", String.valueOf(stat)));
      }
   }

   public Outcome addBase(CharacterSlot slot, ContentId stat, int amount) {
      StatDef def = this.registry.stat(stat).orElse(null);
      if (def == null) {
         return Outcome.fail(Feedback.error("animecombat.feedback.unknown_content", "stat", String.valueOf(stat)));
      } else {
         int next = def.clamp(currentBase(slot, def) + amount);
         slot.setBaseStat(stat, next);
         return Outcome.ok(Feedback.success("animecombat.feedback.stat.base_gained", stat, amount, next));
      }
   }

   public Outcome setBase(CharacterSlot slot, ContentId stat, int value) {
      StatDef def = this.registry.stat(stat).orElse(null);
      if (def == null) {
         return Outcome.fail(Feedback.error("animecombat.feedback.unknown_content", "stat", String.valueOf(stat)));
      } else {
         slot.setBaseStat(stat, def.clamp(value));
         return Outcome.ok();
      }
   }

   public Outcome grantPoints(CharacterSlot slot, int amount) {
      slot.setUnspentStatPoints(slot.unspentStatPoints() + amount);
      return Outcome.ok(Feedback.success("animecombat.feedback.stat.points_gained", amount));
   }

   private static int currentBase(CharacterSlot slot, StatDef def) {
      return def.clamp(slot.baseStats().getOrDefault(def.id(), def.defaultBase()));
   }
}
