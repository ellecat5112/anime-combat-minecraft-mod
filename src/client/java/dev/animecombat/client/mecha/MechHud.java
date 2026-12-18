package dev.animecombat.client.mecha;

import dev.animecombat.client.KeyBindings;
import dev.animecombat.mecha.MechEntity;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElement;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

/** Cockpit display while piloting: frame name, armour, Energy Filler and the four weapon slots. */
public final class MechHud implements HudElement {
   @Override
   public void extractRenderState(GuiGraphicsExtractor g) {
      Minecraft mc = Minecraft.getInstance();
      if (mc.player == null || !(mc.player.getVehicle() instanceof MechEntity m) || m.getFirstPassenger() != mc.player) {
         return;
      }
      Font font = mc.font;
      int w = g.guiWidth();
      int x = w - 150;
      int y = 8;
      g.fill(x - 4, y - 4, w - 4, y + 34, 0x90000000);
      g.text(font, m.getDisplayName(), x, y, 0xFFFFD54A);
      bar(g, font, x, y + 11, 142, m.getHealth() / Math.max(1.0F, m.getMaxHealth()), 0xFFE04848, "ARMOR " + Math.round(m.getHealth()));
      bar(g, font, x, y + 22, 142, m.energyFraction(), m.energy() <= 0 ? 0xFF606060 : 0xFF48C8F0,
         "ENERGY " + Math.round(m.energyFraction() * 100) + "%" + (m.flying() ? "  FLOAT" : "") + (m.boosting() ? "  BOOST" : ""));
      int n = m.def().weaponNames().size();
      int total = 4 * 72;
      int x0 = (w - total) / 2;
      int y0 = g.guiHeight() - 22 - 18 - 26 - 14;
      for (int i = 0; i < 4; i++) {
         int bx = x0 + i * 72;
         g.fill(bx, y0, bx + 70, y0 + 26, 0xA0101820);
         String keyLabel = KeyBindings.ABILITIES[i].getTranslatedKeyMessage().getString();
         g.text(font, keyLabel, bx + 2, y0 + 2, 0xFFFFD700);
         if (i >= n) {
            g.text(font, "-", bx + 2, y0 + 13, 0xFF777777);
            continue;
         }
         g.text(font, font.plainSubstrByWidth(m.def().weaponNames().get(i), 66), bx + 2, y0 + 13, 0xFFE6F6FF);
         int cd = m.cooldown(i);
         if (cd > 0) {
            int h = (int)(26.0 * Math.min(1.0, (double)cd / m.cooldownMax(i)));
            g.fill(bx, y0 + 26 - h, bx + 70, y0 + 26, 0x900A3A6A);
            String secs = String.format("%.1f", cd / 20.0);
            g.text(font, secs, bx + 70 - font.width(secs) - 2, y0 + 2, 0xFFAAAAFF);
         }
      }
      Component hint = Component.translatable("animecombat.mech.hud_hint", KeyBindings.dash.getTranslatedKeyMessage(), KeyBindings.heavy.getTranslatedKeyMessage());
      g.text(font, hint, (w - font.width(hint)) / 2, y0 - 11, 0xC0C8D8E8);
   }

   private static void bar(GuiGraphicsExtractor g, Font font, int x, int y, int width, float frac, int color, String label) {
      g.fill(x - 1, y - 1, x + width + 1, y + 8, 0xC0000000);
      g.fill(x, y, x + (int)(width * Math.max(0.0F, Math.min(1.0F, frac))), y + 7, color);
      g.text(font, label, x + 2, y, 0xFFFFFFFF);
   }
}
