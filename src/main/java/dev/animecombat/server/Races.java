package dev.animecombat.server;

import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.Texts;
import dev.animecombat.core.content.RaceDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;

/** Server side of the race framework: passive potion effects and chat text. Races themselves are content ({@link RaceDef}). */
public final class Races {
   private static final int REFRESH = 100;
   private static final Identifier SCALE_MODIFIER = Identifier.fromNamespaceAndPath("animecombat", "mode_scale");
   private static final int DURATION = 260;
   private static final Map<String, List<Races.Effect>> PARSED = new ConcurrentHashMap<>();

   private Races() {
   }

   public static MutableComponent name(RaceDef race) {
      return Texts.text(race.display().name());
   }

   /** "Saiyan, Half-Saiyan" for a quest that unlocks a race transformation. */
   public static MutableComponent racesFor(ContentRegistry reg, ContentId quest) {
      MutableComponent out = Component.empty();
      List<RaceDef> races = new ArrayList<>();

      for (ContentId line : reg.transformationsUnlockedBy(quest)) {
         for (RaceDef r : reg.racesWith(line)) {
            if (!races.contains(r)) {
               races.add(r);
            }
         }
      }

      for (int i = 0; i < races.size(); i++) {
         if (i > 0) {
            out.append(", ");
         }

         if (i == 6) {
            out.append("...");
            break;
         }

         out.append(name(races.get(i)));
      }

      return out;
   }

   /**
    * Called every tick for each player: keeps the race's passive effects up (refreshed every 5 s), and the size and
    * effects of the Mode stage the player is in (a Great Ape towers over everyone).
    */
   static void tick(ServerPlayer p, CharacterSlot slot, dev.animecombat.combat.CombatSession session, long now) {
      dev.animecombat.core.content.ModeStageDef stage = session.mode()
         .flatMap(m -> CombatServer.engine().registry().power(m.power()).flatMap(pw -> pw.modeStage(m.stage())))
         .orElse(null);
      double scale = stage == null ? 1.0 : stage.scale();
      net.minecraft.world.entity.ai.attributes.AttributeInstance attr = p.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.SCALE);
      if (attr != null) {
         net.minecraft.world.entity.ai.attributes.AttributeModifier cur = attr.getModifier(SCALE_MODIFIER);
         double want = scale - 1.0;
         if (Math.abs(want) < 1.0E-4) {
            if (cur != null) {
               attr.removeModifier(SCALE_MODIFIER);
            }
         } else if (cur == null || Math.abs(cur.amount() - want) > 1.0E-4) {
            attr.addOrUpdateTransientModifier(
               new net.minecraft.world.entity.ai.attributes.AttributeModifier(
                  SCALE_MODIFIER, want, net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL
               )
            );
         }
      }

      if ((now + p.getId()) % 40L == 0L && stage != null) {
         for (Races.Effect e : parse(stage.id().toString(), stage.effects())) {
            p.addEffect(new MobEffectInstance(e.effect(), 60, e.amplifier(), true, false, true));
         }
      }

      if ((now + p.getId()) % REFRESH == 0L) {
         applyEffects(p, slot);
      }
   }

   static void applyEffects(ServerPlayer p, CharacterSlot slot) {
      slot.race().flatMap(CombatServer.engine().registry()::race).ifPresent(race -> {
         for (Races.Effect e : parse(race.id().toString(), race.effects())) {
            p.addEffect(new MobEffectInstance(e.effect(), DURATION, e.amplifier(), true, false, true));
         }
      });
   }

   static void joinHint(ServerPlayer p, CharacterSlot slot) {
      if (slot.race().isEmpty() && !CombatServer.engine().registry().races().isEmpty()) {
         p.sendSystemMessage(Component.translatable("animecombat.race.hint").withStyle(ChatFormatting.YELLOW));
      }
   }

   private static List<Races.Effect> parse(String key, List<String> specs) {
      if (specs.isEmpty()) {
         return List.of();
      }

      return PARSED.computeIfAbsent(key, k -> {
         List<Races.Effect> out = new ArrayList<>();

         for (String raw : specs) {
            String[] parts = raw.trim().split(":");
            String ns = "minecraft";
            int i = 0;
            if (parts.length > 1 && !parts[1].chars().allMatch(Character::isDigit)) {
               ns = parts[0];
               i = 1;
            }

            Identifier id = Identifier.tryBuild(ns, parts[i]);
            Optional<? extends Holder<MobEffect>> effect = id == null ? Optional.empty() : BuiltInRegistries.MOB_EFFECT.get(id);
            if (effect.isEmpty()) {
               AnimeCombat.LOGGER.warn("Unknown mob effect '{}' in {}", raw, key);
            } else {
               int amp = parts.length > i + 1 ? Integer.parseInt(parts[i + 1]) : 0;
               out.add(new Races.Effect(effect.get(), Math.max(0, amp)));
            }
         }

         return List.copyOf(out);
      });
   }

   static void clearCache() {
      PARSED.clear();
   }

   private record Effect(Holder<MobEffect> effect, int amplifier) {
   }
}
