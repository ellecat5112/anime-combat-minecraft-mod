package dev.animecombat.core.stat;

import dev.animecombat.core.buff.ActiveBuff;
import dev.animecombat.core.buff.BuffDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

public final class StatCalculator {
   private final ContentRegistry registry;

   public StatCalculator(ContentRegistry registry) {
      this.registry = registry;
   }

   public StatBlock base(CharacterSlot slot) {
      Map<ContentId, Integer> values = new TreeMap<>();

      for (StatDef def : this.registry.stats()) {
         values.put(def.id(), def.clamp(slot.baseStats().getOrDefault(def.id(), def.defaultBase())));
      }

      return StatBlock.of(values);
   }

   public StatBlock effective(CharacterSlot slot) {
      return apply(this.base(slot), this.modifiers(slot, true));
   }

   public StatBlock effective(CharacterSlot slot, Collection<StatModifier> extra) {
      if (extra.isEmpty()) {
         return this.effective(slot);
      } else {
         List<StatModifier> mods = this.modifiers(slot, true);
         mods.addAll(extra);
         return apply(this.base(slot), mods);
      }
   }

   public StatBlock effectiveWithoutStyle(CharacterSlot slot) {
      return apply(this.base(slot), this.modifiers(slot, false));
   }

   public List<StatModifier> modifiers(CharacterSlot slot, boolean includeStyle) {
      List<StatModifier> mods = new ArrayList<>();

      for (ActiveBuff active : slot.buffs()) {
         this.registry.buff(active.buffId()).map(BuffDef::modifiers).ifPresent(list -> list.forEach(m -> mods.add(m.scaled(active.stacks()))));
      }

      slot.race().flatMap(this.registry::race).ifPresent(r -> mods.addAll(r.modifiers()));
      if (includeStyle) {
         slot.loadout()
            .style()
            .filter(id -> slot.isUnlocked(UnlockTarget.style(id)))
            .flatMap(this.registry::style)
            .map(FightingStyleDef::passives)
            .ifPresent(mods::addAll);
      }

      return mods;
   }

   public static StatBlock apply(StatBlock base, Collection<StatModifier> modifiers) {
      Map<ContentId, Double> add = new HashMap<>();
      Map<ContentId, Double> mul = new HashMap<>();

      for (StatModifier m : modifiers) {
         (m.operation() == StatModifier.Operation.ADD ? add : mul).merge(m.stat(), m.amount(), Double::sum);
      }

      Map<ContentId, Integer> out = new TreeMap<>(base.asMap());

      for (ContentId stat : union(base.asMap().keySet(), add.keySet(), mul.keySet())) {
         double v = (base.get(stat) + add.getOrDefault(stat, 0.0)) * (1.0 + mul.getOrDefault(stat, 0.0));
         out.put(stat, Math.max(0, (int)Math.floor(v + 1.0E-9)));
      }

      return StatBlock.of(out);
   }

   @SafeVarargs
   private static Set<ContentId> union(Collection<ContentId>... sets) {
      Set<ContentId> all = new TreeSet<>();

      for (Collection<ContentId> s : sets) {
         all.addAll(s);
      }

      return all;
   }
}
