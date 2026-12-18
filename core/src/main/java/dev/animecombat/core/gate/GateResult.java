package dev.animecombat.core.gate;

import dev.animecombat.core.stat.StatShortfall;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;

public record GateResult(List<Denial> denials) {
   public static final GateResult ALLOWED = new GateResult(List.of());

   public GateResult(List<Denial> denials) {
      denials = List.copyOf(denials);
      this.denials = denials;
   }

   public boolean allowed() {
      return this.denials.isEmpty();
   }

   public List<Feedback> feedback() {
      List<Feedback> out = new ArrayList<>();
      this.denials.forEach(d -> out.addAll(d.feedback()));
      return out;
   }

   public List<StatShortfall> shortfalls() {
      return this.denials.stream().filter(d -> d instanceof Denial.Stats).map(d -> ((Denial.Stats)d).shortfall()).toList();
   }

   public boolean has(Class<? extends Denial> type) {
      return this.denials.stream().anyMatch(type::isInstance);
   }
}
