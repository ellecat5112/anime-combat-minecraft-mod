package dev.animecombat.combat;

import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.FightingStyleDef.ComboDef;
import dev.animecombat.core.content.FightingStyleDef.ComboStep;
import dev.animecombat.core.content.FightingStyleDef.Input;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.Predicate;

public final class ComboTracker {
   private final List<Input> history = new ArrayList<>();
   private long expiresAt = Long.MIN_VALUE;

   public ComboTracker.Step input(FightingStyleDef style, Input input, long now, Predicate<ComboDef> usable) {
      if (now > this.expiresAt) {
         this.history.clear();
      }

      this.history.add(input);
      Optional<ComboTracker.Step> s = this.match(style, usable);
      if (s.isEmpty() && this.history.size() > 1) {
         this.history.clear();
         this.history.add(input);
         s = this.match(style, usable);
      }

      if (s.isEmpty()) {
         this.reset();
         return ComboTracker.Step.NONE;
      } else {
         ComboTracker.Step step = s.get();
         if (step.finished()) {
            this.reset();
         } else {
            this.expiresAt = now + step.step().windowTicks();
         }

         return step;
      }
   }

   public List<Input> history() {
      return List.copyOf(this.history);
   }

   public void reset() {
      this.history.clear();
      this.expiresAt = Long.MIN_VALUE;
   }

   private Optional<ComboTracker.Step> match(FightingStyleDef style, Predicate<ComboDef> usable) {
      ComboTracker.Step best = null;

      for (ComboDef c : style.combos()) {
         if (c.steps().size() >= this.history.size() && usable.test(c)) {
            boolean prefix = true;

            for (int i = 0; i < this.history.size(); i++) {
               if (((ComboStep)c.steps().get(i)).input() != this.history.get(i)) {
                  prefix = false;
                  break;
               }
            }

            if (prefix) {
               int idx = this.history.size() - 1;
               ComboTracker.Step candidate = new ComboTracker.Step(Optional.of(c), idx, (ComboStep)c.steps().get(idx), c.steps().size() == this.history.size());
               if (best == null || candidate.finished() && !best.finished()) {
                  best = candidate;
               }
            }
         }
      }

      return Optional.ofNullable(best);
   }

   public record Step(Optional<ComboDef> combo, int stepIndex, ComboStep step, boolean finished) {
      public static final ComboTracker.Step NONE = new ComboTracker.Step(Optional.empty(), -1, null, false);
   }
}
