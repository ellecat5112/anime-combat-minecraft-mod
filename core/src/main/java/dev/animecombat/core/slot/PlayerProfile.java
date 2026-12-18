package dev.animecombat.core.slot;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

public final class PlayerProfile {
   private final UUID owner;
   private final List<CharacterSlot> slots = new ArrayList<>();
   private int activeIndex;

   public PlayerProfile(UUID owner) {
      this.owner = Objects.requireNonNull(owner);
   }

   public UUID owner() {
      return this.owner;
   }

   public List<CharacterSlot> slots() {
      return Collections.unmodifiableList(this.slots);
   }

   public int activeIndex() {
      return this.activeIndex;
   }

   public boolean isEmpty() {
      return this.slots.isEmpty();
   }

   public CharacterSlot active() {
      if (this.slots.isEmpty()) {
         throw new IllegalStateException("Profile " + this.owner + " has no slots");
      } else {
         return this.slots.get(this.activeIndex);
      }
   }

   void addSlot(CharacterSlot slot) {
      this.slots.add(slot);
   }

   CharacterSlot removeSlot(int index) {
      return this.slots.remove(index);
   }

   void setActiveIndex(int index) {
      this.activeIndex = index;
   }

   public void restore(List<CharacterSlot> loaded, int active) {
      this.slots.clear();
      this.slots.addAll(loaded);
      this.activeIndex = this.slots.isEmpty() ? 0 : Math.max(0, Math.min(active, this.slots.size() - 1));
   }
}
