package dev.animecombat.core.slot;

import dev.animecombat.core.id.ContentId;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Optional;

public final class Loadout {
   public static final int ABILITY_BAR_SIZE = 4;
   private ContentId power;
   private ContentId style;
   private final ContentId[] abilityBar = new ContentId[4];

   public Optional<ContentId> power() {
      return Optional.ofNullable(this.power);
   }

   public Optional<ContentId> style() {
      return Optional.ofNullable(this.style);
   }

   public Optional<ContentId> abilityAt(int index) {
      return index >= 0 && index < 4 ? Optional.ofNullable(this.abilityBar[index]) : Optional.empty();
   }

   public List<ContentId> abilityBar() {
      return Collections.unmodifiableList(Arrays.asList((ContentId[])this.abilityBar.clone()));
   }

   void setPower(ContentId power) {
      this.power = power;
   }

   void setStyle(ContentId style) {
      this.style = style;
   }

   void setAbility(int index, ContentId ability) {
      this.abilityBar[index] = ability;
   }

   void unbind(ContentId ability) {
      for (int i = 0; i < 4; i++) {
         if (ability.equals(this.abilityBar[i])) {
            this.abilityBar[i] = null;
         }
      }
   }

   void clear() {
      this.power = null;
      this.style = null;
      Arrays.fill(this.abilityBar, null);
   }

   void copyFrom(Loadout other) {
      this.power = other.power;
      this.style = other.style;
      System.arraycopy(other.abilityBar, 0, this.abilityBar, 0, 4);
   }
}
