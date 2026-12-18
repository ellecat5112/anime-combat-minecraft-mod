package dev.animecombat.core.quest;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.MilestoneKind;

public final class ObjectiveTypes {
   public static final ContentId KILL_ENTITY = id("kill_entity");
   public static final ContentId USE_ABILITY = id("use_ability");
   public static final ContentId COMPLETE_COMBO = id("complete_combo");
   public static final ContentId COLLECT_ITEM = id("collect_item");
   public static final ContentId REACH_STAT = id("reach_stat");
   public static final ContentId UNLOCK = id("unlock");
   public static final ContentId TRIGGER = id("trigger");
   public static final ContentId COMPLETE_QUEST = id("complete_quest");
   public static final ContentId COMPLETE_QUESTLINE = id("complete_questline");
   public static final ContentId DEFEAT_BOSS = id("defeat_boss");
   public static final ContentId DISCOVER_STRUCTURE = id("discover_structure");
   public static final ContentId CRAFT_ITEM = id("craft_item");
   public static final ContentId ENTER_MODE = id("enter_mode");

   private ObjectiveTypes() {
   }

   public static ContentId forMilestone(MilestoneKind kind) {
      return switch (kind) {
         case QUEST -> COMPLETE_QUEST;
         case QUESTLINE -> COMPLETE_QUESTLINE;
         case BOSS -> DEFEAT_BOSS;
         case STRUCTURE -> DISCOVER_STRUCTURE;
         case CRAFT -> CRAFT_ITEM;
      };
   }

   private static ContentId id(String path) {
      return ContentId.of("animecombat", path);
   }
}
