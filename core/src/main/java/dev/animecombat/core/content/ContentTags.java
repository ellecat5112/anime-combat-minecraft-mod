package dev.animecombat.core.content;

import java.util.List;

public final class ContentTags {
   public static final String ULTIMATE = "animecombat:ultimate";
   public static final String HIDDEN = "animecombat:hidden";
   public static final String PASSIVE = "animecombat:passive";
   public static final String UNIVERSAL = "animecombat:universal";

   private ContentTags() {
   }

   public static boolean has(List<String> tags, String tag) {
      return tags.contains(tag);
   }

   public static boolean unbindable(AbilityDef a) {
      return a.tags().contains("animecombat:hidden") || a.tags().contains("animecombat:passive");
   }

   public static boolean skipAutoBind(AbilityDef a) {
      return unbindable(a) || a.tags().contains("animecombat:ultimate");
   }
}
