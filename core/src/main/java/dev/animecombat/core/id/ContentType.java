package dev.animecombat.core.id;

import java.util.Locale;
import java.util.Optional;

public enum ContentType {
   POWER("power", "powers", true),
   ABILITY("ability", null, true),
   MODE("mode", null, true),
   FIGHTING_STYLE("fighting_style", "fighting_styles", true),
   WEAPON("weapon", "weapons", true),
   CATALYST("catalyst", "catalysts", false),
   QUEST("quest", "quests", false),
   QUESTLINE("questline", "questlines", false),
   BOSS("boss", "bosses", false),
   STRUCTURE("structure", "structures", false),
   CRAFT("craft", "crafts", false),
   BUFF("buff", "buffs", false),
   STAT("stat", "stats", false),
   RESOURCE("resource", "resources", false),
   BALANCE("balance", "balance", false),
   RACE("race", "races", false);

   private final String serialName;
   private final String directory;
   private final boolean lockable;

   private ContentType(String serialName, String directory, boolean lockable) {
      this.serialName = serialName;
      this.directory = directory;
      this.lockable = lockable;
   }

   public String serialName() {
      return this.serialName;
   }

   public String directory() {
      return this.directory;
   }

   public boolean lockable() {
      return this.lockable;
   }

   public String typeKey() {
      return "animecombat.type." + this.serialName;
   }

   public static Optional<ContentType> bySerialName(String name) {
      String n = name.toLowerCase(Locale.ROOT);

      for (ContentType t : values()) {
         if (t.serialName.equals(n)) {
            return Optional.of(t);
         }
      }

      return Optional.empty();
   }
}
