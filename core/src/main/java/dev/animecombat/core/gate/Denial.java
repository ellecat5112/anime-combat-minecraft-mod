package dev.animecombat.core.gate;

import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.StatShortfall;
import dev.animecombat.core.text.Feedback;
import java.util.ArrayList;
import java.util.List;

public interface Denial {
   List<Feedback> feedback();

   public record Locked(UnlockTarget target, List<Feedback> hints) implements Denial {
      public Locked(UnlockTarget target, List<Feedback> hints) {
         hints = List.copyOf(hints);
         this.target = target;
         this.hints = hints;
      }

      @Override
      public List<Feedback> feedback() {
         List<Feedback> out = new ArrayList<>();
         out.add(Feedback.error("animecombat.feedback.locked", this.target.type(), this.target.id()));
         out.addAll(this.hints);
         return out;
      }
   }

   public record Stats(StatShortfall shortfall) implements Denial {
      @Override
      public List<Feedback> feedback() {
         return List.of(Feedback.error("animecombat.feedback.stat_shortfall", this.shortfall.stat(), this.shortfall.required(), this.shortfall.actual()));
      }
   }

   public record Unknown(ContentType type, ContentId id) implements Denial {
      @Override
      public List<Feedback> feedback() {
         return List.of(Feedback.error("animecombat.feedback.unknown_content", this.type, String.valueOf(this.id)));
      }
   }
}
