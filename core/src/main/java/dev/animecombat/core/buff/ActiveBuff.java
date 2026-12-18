package dev.animecombat.core.buff;

import dev.animecombat.core.id.ContentId;

public final class ActiveBuff {
   private final ContentId buffId;
   private int remainingTicks;
   private int stacks;
   private final String source;

   public ActiveBuff(ContentId buffId, int remainingTicks, int stacks, String source) {
      this.buffId = buffId;
      this.remainingTicks = remainingTicks;
      this.stacks = Math.max(1, stacks);
      this.source = source == null ? "" : source;
   }

   public ContentId buffId() {
      return this.buffId;
   }

   public int remainingTicks() {
      return this.remainingTicks;
   }

   public int stacks() {
      return this.stacks;
   }

   public String source() {
      return this.source;
   }

   public boolean permanent() {
      return this.remainingTicks < 0;
   }

   void setRemainingTicks(int ticks) {
      this.remainingTicks = ticks;
   }

   void setStacks(int stacks) {
      this.stacks = stacks;
   }

   boolean tick(int ticks) {
      if (this.permanent()) {
         return false;
      } else {
         this.remainingTicks = Math.max(0, this.remainingTicks - ticks);
         return this.remainingTicks == 0;
      }
   }

   public ActiveBuff copy() {
      return new ActiveBuff(this.buffId, this.remainingTicks, this.stacks, this.source);
   }
}
