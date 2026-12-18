package dev.animecombat.core.quest;

import dev.animecombat.core.id.ContentId;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

public final class QuestProgress {
   private final ContentId questId;
   private QuestProgress.Status status;
   private final Map<String, Integer> progress = new LinkedHashMap<>();
   private int completions;

   public QuestProgress(ContentId questId, QuestProgress.Status status, Map<String, Integer> progress, int completions) {
      this.questId = questId;
      this.status = status;
      this.progress.putAll(progress);
      this.completions = completions;
   }

   public static QuestProgress started(ContentId questId) {
      return new QuestProgress(questId, QuestProgress.Status.ACTIVE, Map.of(), 0);
   }

   public ContentId questId() {
      return this.questId;
   }

   public QuestProgress.Status status() {
      return this.status;
   }

   public int completions() {
      return this.completions;
   }

   public int progress(String objectiveKey) {
      return this.progress.getOrDefault(objectiveKey, 0);
   }

   public Map<String, Integer> progressView() {
      return Collections.unmodifiableMap(this.progress);
   }

   void setProgress(String key, int value) {
      this.progress.put(key, value);
   }

   void setStatus(QuestProgress.Status status) {
      this.status = status;
   }

   void restart() {
      this.progress.clear();
      this.status = QuestProgress.Status.ACTIVE;
   }

   void markClaimedWithoutIncrement() {
      this.progress.clear();
      this.status = QuestProgress.Status.COMPLETED;
   }

   void markClaimed() {
      this.status = QuestProgress.Status.COMPLETED;
      this.completions++;
   }

   public QuestProgress copy() {
      return new QuestProgress(this.questId, this.status, this.progress, this.completions);
   }

   public static enum Status {
      ACTIVE,
      READY,
      COMPLETED;
   }
}
