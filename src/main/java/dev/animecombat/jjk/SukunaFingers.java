package dev.animecombat.jjk;

import dev.animecombat.bridge.Ids;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.CombatServer;
import dev.animecombat.server.ServerActions;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetTitleTextPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;

public final class SukunaFingers {
   public static final ContentId POWER = ContentId.of("jjk", "king_of_curses");
   public static final int TOTAL = 20;

   private SukunaFingers() {
   }

   static void init() {
   }

   public static ContentId fingerAbility(int index) {
      return ContentId.of("jjk", "king_of_curses/finger_" + index);
   }

   public static int count(CharacterSlot slot) {
      int n = 0;

      for (int i = 1; i <= 20; i++) {
         if (slot.isUnlocked(ContentType.ABILITY, fingerAbility(i))) {
            n++;
         }
      }

      return n;
   }

   static boolean consume(ServerPlayer player, int index) {
      if (!CombatServer.running()) {
         return false;
      } else {
         ServerActions actions = CombatServer.get().actions();
         CharacterSlot slot = actions.activeSlot(player);
         if (slot.isUnlocked(ContentType.ABILITY, fingerAbility(index))) {
            player.sendSystemMessage(Component.translatable("jjk.finger.already").withStyle(ChatFormatting.GRAY));
            return false;
         } else {
            PowerDef power = CombatServer.engine().registry().power(POWER).orElse(null);
            if (power == null) {
               return false;
            } else {
               List<UnlockTarget> grant = new ArrayList<>();
               if (!slot.isUnlocked(power.target())) {
                  grant.add(power.target());
               }

               grant.add(UnlockTarget.ability(fingerAbility(index)));
               actions.grant(player, grant);
               int n = count(slot);
               List<UnlockTarget> restored = new ArrayList<>();

               for (AbilityDef a : power.abilities()) {
                  if (!a.tags().contains("animecombat:hidden") && !slot.isUnlocked(a.target())) {
                     int need = a.tags()
                        .stream()
                        .filter(t -> t.startsWith("jjk:fingers/"))
                        .mapToInt(t -> Integer.parseInt(t.substring("jjk:fingers/".length())))
                        .findFirst()
                        .orElse(20);
                     if (n >= need) {
                        restored.add(a.target());
                     }
                  }
               }

               if (!restored.isEmpty()) {
                  actions.grant(player, restored);
               }

               player.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 120, 0));
               player.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 600, Math.min(4, n / 5)));
               player.level().playSound(null, player.blockPosition(), SoundEvents.WARDEN_HEARTBEAT, SoundSource.PLAYERS, 2.0F, 0.6F);
               player.sendSystemMessage(
                  Component.translatable("jjk.finger.count", new Object[]{n, 20, Math.round((0.3 + 0.7 * n / 20.0) * 100.0)})
                     .withStyle(ChatFormatting.DARK_RED)
               );
               if (n == 20) {
                  player.connection
                     .send(
                        new ClientboundSetTitleTextPacket(
                           Component.translatable("jjk.finger.complete").withStyle(new ChatFormatting[]{ChatFormatting.DARK_RED, ChatFormatting.BOLD})
                        )
                     );
                  player.level().playSound(null, player.blockPosition(), SoundEvents.WITHER_SPAWN, SoundSource.PLAYERS, 1.0F, 0.7F);
               }

               JjkContent.questTrigger(player, "jjk:sukuna_finger");
               return true;
            }
         }
      }
   }

   static ContentId id(Identifier rl) {
      return Ids.toCore(rl);
   }

   static {
      AbilityExecutors.addDamageModifier((caster, ability) -> {
         if (!ability.powerId().equals(POWER)) {
            return 1.0;
         } else {
            int n;
            if (caster instanceof ServerPlayer p && CombatServer.running()) {
               n = count(CombatServer.get().actions().activeSlot(p));
            } else if (caster instanceof JjkMob m) {
               n = m.def().fingers() > 0 ? m.def().fingers() : 20;
            } else {
               n = 20;
            }

            return 0.3 + 0.7 * Math.min(n, 20) / 20.0;
         }
      });
   }
}
