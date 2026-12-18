package dev.animecombat.core.stat;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.text.Display;

public record StatDef(ContentId id, Display display, int defaultBase, int min, int max) {
   public int clamp(int value) {
      return Math.max(this.min, Math.min(this.max, value));
   }
}
