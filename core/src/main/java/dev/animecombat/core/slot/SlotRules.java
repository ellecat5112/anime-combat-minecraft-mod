package dev.animecombat.core.slot;

public record SlotRules(int maxSlots, int maxNameLength, int startingStatPoints, String defaultNamePattern) {
   public static final SlotRules DEFAULT = new SlotRules(3, 24, 5, "Character %d");

   public SlotRules(int maxSlots, int maxNameLength, int startingStatPoints, String defaultNamePattern) {
      if (maxSlots < 1) {
         throw new IllegalArgumentException("maxSlots must be >= 1");
      } else if (maxNameLength < 1) {
         throw new IllegalArgumentException("maxNameLength must be >= 1");
      } else if (startingStatPoints < 0) {
         throw new IllegalArgumentException("startingStatPoints must be >= 0");
      } else {
         this.maxSlots = maxSlots;
         this.maxNameLength = maxNameLength;
         this.startingStatPoints = startingStatPoints;
         this.defaultNamePattern = defaultNamePattern;
      }
   }
}
