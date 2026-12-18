package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;

public record StatShortfall(ContentId stat, int required, int actual) {
   public int missing() {
      return this.required - this.actual;
   }
}
