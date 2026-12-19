package dev.animecombat.combat;

import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.gate.Denial;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.resource.ResourceShortfall;
import dev.animecombat.core.text.Feedback;
import java.util.List;
import java.util.Locale;

public final class CombatDenials {
   private CombatDenials() {
   }

   private static String seconds(long ticks) {
      return String.format(Locale.ROOT, "%.1f", ticks / 20.0);
   }

   public record CombatModeOff() implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.combat_mode_required", new Object[0]));
      }
   }

   public record Cooldown(ContentId ability, long ticksRemaining) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.cooldown", new Object[]{this.ability, CombatDenials.seconds(this.ticksRemaining)}));
      }
   }

   public record DashCooldown(long ticksRemaining) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.movement.dash_cooldown", new Object[]{CombatDenials.seconds(this.ticksRemaining)}));
      }
   }

   public record ModeLockout(long ticksRemaining) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.mode.lockout", new Object[]{CombatDenials.seconds(this.ticksRemaining)}));
      }
   }

   public record ModeMaxStage(ContentId power, int stage) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.info("animecombat.feedback.mode.max_stage", new Object[]{this.power, this.stage}));
      }
   }

   public record ModeRequired(ContentId power, int stage) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.mode.required", new Object[]{this.power, this.stage}));
      }
   }

   public record NoAirMoves() implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.movement.no_air_moves", new Object[0]));
      }
   }

   public record NoTransformation() implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.transform.none", new Object[0]));
      }
   }

   public record NoModes(ContentId power) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.mode.none", new Object[]{this.power}));
      }
   }

   public record NotEquipped(UnlockTarget required) implements Denial {
      public List<Feedback> feedback() {
         return List.of(Feedback.warning("animecombat.feedback.not_equipped", new Object[]{this.required.type(), this.required.id()}));
      }
   }

   public record Resources(List<ResourceShortfall> shortfalls) implements Denial {
      public Resources(List<ResourceShortfall> shortfalls) {
         shortfalls = List.copyOf(shortfalls);
         this.shortfalls = shortfalls;
      }

      public List<Feedback> feedback() {
         return this.shortfalls
            .stream()
            .map(
               s -> Feedback.error(
                  "animecombat.feedback.resource_shortfall", new Object[]{s.resource(), (int)Math.ceil(s.required()), (int)Math.floor(s.current())}
               )
            )
            .toList();
      }
   }
}
