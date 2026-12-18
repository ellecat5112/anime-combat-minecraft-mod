package dev.animecombat.client.hud;

import dev.animecombat.bridge.Texts;
import dev.animecombat.client.ClientState;
import dev.animecombat.client.KeyBindings;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.network.Payloads;
import java.util.List;
import java.util.Optional;
import java.util.Map.Entry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElement;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

public final class CombatHud implements HudElement {
   private static final int BOX_W = 64;
   private static final int BOX_H = 26;
   private static final int BAR_W = 92;
   private static final int BAR_H = 5;

   public void extractRenderState(GuiGraphicsExtractor g) {
      Minecraft mc = Minecraft.getInstance();
      if (mc.player != null) {
         Optional<CharacterSlot> slot = ClientState.slot();
         if (!slot.isEmpty()) {
            boolean transformed = ClientState.mode().isPresent();
            if (ClientState.combatMode() || transformed) {
               Font font = mc.font;
               this.drawBars(g, font, transformed);
               if (ClientState.combatMode()) {
                  this.drawAbilityBar(g, font, slot.get());
               }
            }
         }
      }
   }

   private void drawBars(GuiGraphicsExtractor g, Font font, boolean transformed) {
      int x = 6;
      int y = g.guiHeight() - 8;
      List<Payloads.Bar> bars = ClientState.bars();

      for (int i = bars.size() - 1; i >= 0; i--) {
         Payloads.Bar bar = bars.get(i);
         y -= 16;
         drawBar(g, font, bar, x, y);
      }

      y -= 12;
      Optional<ClientState.ActiveMode> mode = ClientState.mode();
      if (mode.isPresent()) {
         Optional<ModeStageDef> stage = ClientState.registry().power(mode.get().power()).flatMap(p -> p.modeStage(mode.get().stage()));
         Component name = stage.<Component>map(s -> Texts.text(s.display().name())).orElse(Component.literal("?"));
         int pulse = (int)(180.0 + 75.0 * Math.sin(System.currentTimeMillis() / 180.0));
         g.text(font, Component.translatable("animecombat.hud.mode_stage", new Object[]{mode.get().stage(), name}), x, y, pulse << 24 | 13073919);
      } else if (ClientState.modeLockout() > 0) {
         g.text(
            font, Component.translatable("animecombat.hud.mode_lockout", new Object[]{String.format("%.1f", ClientState.modeLockout() / 20.0)}), x, y, -7704664
         );
      } else if (ClientState.combatMode()) {
         g.text(font, Component.translatable("animecombat.hud.combat_mode"), x, y, -43691);
      }
   }

   private static void drawBar(GuiGraphicsExtractor g, Font font, Payloads.Bar bar, int x, int y) {
      Component name = ContentId.tryParse(bar.id()).map(id -> Texts.name(ClientState.registry(), ContentType.RESOURCE, id)).orElse(Component.literal(bar.id()));
      String value = Math.round(bar.current()) + "/" + Math.round(bar.max());
      g.text(font, name, x, y, -1);
      g.text(font, value, x + 92 - font.width(value), y, -3355444);
      int top = y + 9;
      g.fill(x - 1, top - 1, x + 92 + 1, top + 5 + 1, -1073741824);
      double frac = bar.max() <= 0.0F ? 0.0 : Math.clamp((double)(bar.current() / bar.max()), 0.0, 1.0);
      int w = (int)Math.round(92.0 * frac);
      int color = bar.color() == 0 ? -1 : bar.color() | 0xFF000000;
      g.fill(x, top, x + w, top + 5, color);
      g.fill(x, top, x + w, top + 1, brighten(color));
   }

   private static int brighten(int argb) {
      int r = Math.min(255, (argb >> 16 & 0xFF) + 60);
      int gg = Math.min(255, (argb >> 8 & 0xFF) + 60);
      int b = Math.min(255, (argb & 0xFF) + 60);
      return 0xFF000000 | r << 16 | gg << 8 | b;
   }

   private void drawAbilityBar(GuiGraphicsExtractor g, Font font, CharacterSlot slot) {
      int total = 264;
      int x0 = (g.guiWidth() - total) / 2;
      int y0 = g.guiHeight() - 22 - 18 - 26 - 14;
      int activeStage = ClientState.mode().map(ClientState.ActiveMode::stage).orElse(0);

      for (int i = 0; i < 4; i++) {
         int x = x0 + i * 66;
         g.fill(x, y0, x + 64, y0 + 26, -1610612736);
         Optional<ContentId> abilityId = slot.loadout().abilityAt(i);
         String keyLabel = KeyBindings.ABILITIES[i].getTranslatedKeyMessage().getString();
         g.text(font, keyLabel, x + 2, y0 + 2, -10496);
         Optional<AbilityDef> ability = abilityId.flatMap(ClientState.registry()::ability);
         if (ability.isEmpty()) {
            g.text(font, "-", x + 2, y0 + 12, -8947849);
         } else {
            AbilityDef a = ability.get();
            boolean stageLocked = a.isModeSkill() && activeStage < a.modeStage();
            boolean affordable = a.costs()
               .amounts()
               .entrySet()
               .stream()
               .allMatch(e -> ClientState.bar(e.getKey()).map(b -> b.current() + 1.0E-6 >= e.getValue()).orElse(false));
            String name = Texts.name(ClientState.registry(), ContentType.ABILITY, a.id()).getString();
            int nameColor = stageLocked ? -7704664 : (affordable ? -1 : -7829368);
            g.text(font, font.plainSubstrByWidth(name, 60), x + 2, y0 + 10, nameColor);
            drawCosts(g, font, a, x + 2, y0 + 18);
            if (stageLocked) {
               String need = "M" + a.modeStage();
               g.text(font, need, x + 64 - font.width(need) - 2, y0 + 2, -3703297);
            }

            int cd = ClientState.cooldown(a.id());
            if (cd > 0) {
               int full = Math.max(1, a.cooldownTicks());
               int h = (int)(26.0 * Math.min(1.0, (double)cd / full));
               g.fill(x, y0 + 26 - h, x + 64, y0 + 26, -1876942720);
               String secs = String.format("%.1f", cd / 20.0);
               g.text(font, secs, x + 64 - font.width(secs) - 2, y0 + 2, -5592321);
            }
         }
      }
   }

   private static void drawCosts(GuiGraphicsExtractor g, Font font, AbilityDef a, int x, int y) {
      for (Entry<ContentId, Double> e : a.costs().amounts().entrySet()) {
         int color = ClientState.registry().resource(e.getKey()).map(r -> r.color() | 0xFF000000).orElse(-1);
         String s = String.valueOf(Math.round(e.getValue()));
         g.text(font, s, x, y, color);
         x += font.width(s) + 4;
      }
   }
}
