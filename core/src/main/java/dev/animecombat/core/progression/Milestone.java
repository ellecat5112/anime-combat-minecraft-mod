package dev.animecombat.core.progression;

import dev.animecombat.core.id.ContentId;
import java.util.Comparator;
import java.util.Objects;

public record Milestone(MilestoneKind kind, ContentId id) implements Comparable<Milestone> {
   private static final Comparator<Milestone> ORDER = Comparator.comparing(Milestone::kind).thenComparing(Milestone::id);

   public Milestone(MilestoneKind kind, ContentId id) {
      Objects.requireNonNull(kind, "kind");
      Objects.requireNonNull(id, "id");
      this.kind = kind;
      this.id = id;
   }

   public int compareTo(Milestone o) {
      return ORDER.compare(this, o);
   }

   @Override
   public String toString() {
      return this.kind.serialName() + "/" + this.id;
   }
}
