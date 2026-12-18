package dev.animecombat.core.slot;

import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.stat.StatDef;
import dev.animecombat.core.text.Feedback;
import java.util.UUID;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

public final class SlotService {
   private final ContentRegistry registry;
   private final SlotRules rules;
   private final LongSupplier clock;
   private final Supplier<UUID> idSource;

   public SlotService(ContentRegistry registry, SlotRules rules) {
      this(registry, rules, System::currentTimeMillis, UUID::randomUUID);
   }

   public SlotService(ContentRegistry registry, SlotRules rules, LongSupplier clock, Supplier<UUID> idSource) {
      this.registry = registry;
      this.rules = rules;
      this.clock = clock;
      this.idSource = idSource;
   }

   public SlotRules rules() {
      return this.rules;
   }

   public void ensureInitialized(PlayerProfile profile) {
      if (profile.isEmpty()) {
         profile.addSlot(this.fresh(String.format(this.rules.defaultNamePattern(), 1)));
         profile.setActiveIndex(0);
      }
   }

   public Outcome create(PlayerProfile profile, String requestedName) {
      if (profile.slots().size() >= this.rules.maxSlots()) {
         return Outcome.fail(Feedback.error("animecombat.feedback.slot.limit", this.rules.maxSlots()));
      } else {
         String name = requestedName != null && !requestedName.isBlank() ? requestedName.trim() : this.nextDefaultName(profile);
         Outcome nameCheck = this.checkName(profile, name, -1);
         if (!nameCheck.success()) {
            return nameCheck;
         } else {
            profile.addSlot(this.fresh(name));
            profile.setActiveIndex(profile.slots().size() - 1);
            return Outcome.ok(Feedback.success("animecombat.feedback.slot.created", name));
         }
      }
   }

   public Outcome switchTo(PlayerProfile profile, int index) {
      if (!validIndex(profile, index)) {
         return invalidIndex(index);
      } else if (profile.activeIndex() == index) {
         return Outcome.fail(Feedback.info("animecombat.feedback.slot.already_active", profile.active().name()));
      } else {
         profile.setActiveIndex(index);
         return Outcome.ok(Feedback.success("animecombat.feedback.slot.switched", profile.active().name()));
      }
   }

   public Outcome rename(PlayerProfile profile, int index, String newName) {
      if (!validIndex(profile, index)) {
         return invalidIndex(index);
      } else {
         String name = newName == null ? "" : newName.trim();
         Outcome nameCheck = this.checkName(profile, name, index);
         if (!nameCheck.success()) {
            return nameCheck;
         } else {
            profile.slots().get(index).setName(name);
            return Outcome.ok(Feedback.success("animecombat.feedback.slot.renamed", name));
         }
      }
   }

   public Outcome delete(PlayerProfile profile, int index) {
      if (!validIndex(profile, index)) {
         return invalidIndex(index);
      } else if (profile.slots().size() == 1) {
         return Outcome.fail(Feedback.error("animecombat.feedback.slot.cannot_delete_last"));
      } else {
         int active = profile.activeIndex();
         CharacterSlot removed = profile.removeSlot(index);
         if (index < active) {
            profile.setActiveIndex(active - 1);
         } else if (index == active) {
            profile.setActiveIndex(Math.max(0, index - 1));
         }

         return Outcome.ok(Feedback.success("animecombat.feedback.slot.deleted", removed.name()));
      }
   }

   public Outcome reset(PlayerProfile profile, int index) {
      if (!validIndex(profile, index)) {
         return invalidIndex(index);
      } else {
         CharacterSlot slot = profile.slots().get(index);
         slot.wipe();
         this.applyStartingValues(slot);
         return Outcome.ok(Feedback.success("animecombat.feedback.slot.reset", slot.name()));
      }
   }

   public CharacterSlot fresh(String name) {
      CharacterSlot slot = new CharacterSlot(this.idSource.get(), name, this.clock.getAsLong());
      this.applyStartingValues(slot);
      return slot;
   }

   private void applyStartingValues(CharacterSlot slot) {
      for (StatDef stat : this.registry.stats()) {
         slot.setBaseStat(stat.id(), stat.defaultBase());
      }

      slot.setUnspentStatPoints(this.rules.startingStatPoints());
   }

   private Outcome checkName(PlayerProfile profile, String name, int ignoreIndex) {
      if (!name.isEmpty() && name.length() <= this.rules.maxNameLength() && name.codePoints().allMatch(cp -> !Character.isISOControl(cp) && cp != 167)) {
         for (int i = 0; i < profile.slots().size(); i++) {
            if (i != ignoreIndex && profile.slots().get(i).name().equalsIgnoreCase(name)) {
               return Outcome.fail(Feedback.error("animecombat.feedback.slot.name_taken", name));
            }
         }

         return Outcome.ok();
      } else {
         return Outcome.fail(Feedback.error("animecombat.feedback.slot.invalid_name", this.rules.maxNameLength()));
      }
   }

   private String nextDefaultName(PlayerProfile profile) {
      int n = 1;

      while (true) {
         String candidate = String.format(this.rules.defaultNamePattern(), n);
         if (profile.slots().stream().noneMatch(s -> s.name().equalsIgnoreCase(candidate))) {
            return candidate;
         }

         n++;
      }
   }

   private static boolean validIndex(PlayerProfile profile, int index) {
      return index >= 0 && index < profile.slots().size();
   }

   private static Outcome invalidIndex(int index) {
      return Outcome.fail(Feedback.error("animecombat.feedback.slot.invalid_index", index + 1));
   }
}
