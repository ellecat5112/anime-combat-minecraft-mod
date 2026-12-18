package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import java.util.List;
import java.util.Optional;

public record PowerDef(
   ContentId id, Display display, StatRequirements requirements, List<AbilityDef> abilities, List<ModeStageDef> modes, UnlockPath unlockPath, List<String> tags
) implements Lockable {
   public PowerDef(
      ContentId id,
      Display display,
      StatRequirements requirements,
      List<AbilityDef> abilities,
      List<ModeStageDef> modes,
      UnlockPath unlockPath,
      List<String> tags
   ) {
      abilities = List.copyOf(abilities);
      modes = List.copyOf(modes);
      tags = List.copyOf(tags);

      for (AbilityDef a : abilities) {
         if (!a.powerId().equals(id)) {
            throw new IllegalArgumentException("Ability " + a.id() + " belongs to " + a.powerId() + ", not " + id);
         }
      }

      for (int i = 0; i < modes.size(); i++) {
         ModeStageDef m = modes.get(i);
         if (!m.powerId().equals(id) || m.stage() != i + 1) {
            throw new IllegalArgumentException("Mode stage " + m.id() + " is out of order for " + id);
         }
      }

      this.id = id;
      this.display = display;
      this.requirements = requirements;
      this.abilities = abilities;
      this.modes = modes;
      this.unlockPath = unlockPath;
      this.tags = tags;
   }

   @Override
   public ContentType type() {
      return ContentType.POWER;
   }

   public Optional<AbilityDef> ability(ContentId abilityId) {
      return this.abilities.stream().filter(a -> a.id().equals(abilityId)).findFirst();
   }

   public Optional<ModeStageDef> modeStage(int stage) {
      return stage >= 1 && stage <= this.modes.size() ? Optional.of(this.modes.get(stage - 1)) : Optional.empty();
   }

   public Optional<ModeStageDef> mode(ContentId stageId) {
      return this.modes.stream().filter(m -> m.id().equals(stageId)).findFirst();
   }

   public PowerDef withAbilities(List<AbilityDef> newAbilities) {
      return new PowerDef(this.id, this.display, this.requirements, newAbilities, this.modes, this.unlockPath, this.tags);
   }

   public PowerDef withModes(List<ModeStageDef> newModes) {
      return new PowerDef(this.id, this.display, this.requirements, this.abilities, newModes, this.unlockPath, this.tags);
   }
}
