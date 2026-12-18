package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import java.util.Comparator;
import java.util.Objects;

public record UnlockTarget(ContentType type, ContentId id) implements Comparable<UnlockTarget> {
   private static final Comparator<UnlockTarget> ORDER = Comparator.comparing(UnlockTarget::type).thenComparing(UnlockTarget::id);

   public UnlockTarget(ContentType type, ContentId id) {
      Objects.requireNonNull(type, "type");
      Objects.requireNonNull(id, "id");
      if (!type.lockable()) {
         throw new IllegalArgumentException(type + " is not lockable");
      } else {
         this.type = type;
         this.id = id;
      }
   }

   public static UnlockTarget power(ContentId id) {
      return new UnlockTarget(ContentType.POWER, id);
   }

   public static UnlockTarget ability(ContentId id) {
      return new UnlockTarget(ContentType.ABILITY, id);
   }

   public static UnlockTarget mode(ContentId id) {
      return new UnlockTarget(ContentType.MODE, id);
   }

   public static UnlockTarget style(ContentId id) {
      return new UnlockTarget(ContentType.FIGHTING_STYLE, id);
   }

   public static UnlockTarget weapon(ContentId id) {
      return new UnlockTarget(ContentType.WEAPON, id);
   }

   public int compareTo(UnlockTarget o) {
      return ORDER.compare(this, o);
   }

   @Override
   public String toString() {
      return this.type.serialName() + "/" + this.id;
   }
}
