package dev.animecombat.client.screen;

import com.mojang.blaze3d.Blaze3D;
import dev.animecombat.client.jjk.SkinFolder;
import dev.animecombat.jjk.CharacterDef;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

public final class SkinsScreen extends Screen {
   private static final int TOP = 44;
   private static final int PAD = 10;
   private static final int ROW = 20;
   private static String selected;
   private final Screen parent;
   private int scroll;
   private String filter = "";
   private String creditDraft;
   private Component status = Component.empty();

   public SkinsScreen(Screen parent) {
      super(Component.literal("Character Skins"));
      this.parent = parent;
   }

   private int listWidth() {
      return Math.min(220, this.width / 2 - 10);
   }

   private int bottom() {
      return this.height - 34;
   }

   private List<CharacterDef> shown() {
      String f = this.filter.toLowerCase(Locale.ROOT).strip();
      List<CharacterDef> out = new ArrayList<>();

      for (CharacterDef c : SkinFolder.people().values()) {
         if (f.isEmpty() || c.name().toLowerCase(Locale.ROOT).contains(f) || c.id().contains(f)) {
            out.add(c);
         }
      }

      return out;
   }

   protected void init() {
      EditBox search = new EditBox(this.font, 10, 22, this.listWidth(), 18, Component.literal("Search"));
      search.setHint(Component.literal("Search characters..."));
      search.setValue(this.filter);
      search.setResponder(v -> {
         if (!v.equals(this.filter)) {
            this.filter = v;
            this.scroll = 0;
            this.rebuildWidgets();
         }
      });
      this.addRenderableWidget(search);
      this.setInitialFocus(search);
      List<CharacterDef> list = this.shown();
      int y = 44 - this.scroll;

      for (CharacterDef c : list) {
         if (y >= 44 && y + 20 - 2 <= this.bottom()) {
            SkinFolder.Skin s = SkinFolder.skin(c.id());
            Component label = Component.literal(c.name()).append(s != null ? Component.literal("  ✔").withStyle(ChatFormatting.GREEN) : Component.empty());
            if (c.id().equals(selected)) {
               label = label.copy().withStyle(new ChatFormatting[]{ChatFormatting.YELLOW, ChatFormatting.UNDERLINE});
            }

            this.addRenderableWidget(Button.builder(label, b -> {
               selected = c.id();
               this.creditDraft = null;
               this.rebuildWidgets();
            }).bounds(10, y, this.listWidth(), 18).build());
         }

         y += 20;
      }

      int rx = 20 + this.listWidth();
      int rw = this.width - rx - 10;
      if (selected != null && SkinFolder.people().containsKey(selected)) {
         SkinFolder.Skin s = SkinFolder.skin(selected);
         int by = 102;
         if (s != null) {
            this.addRenderableWidget(
               Button.builder(
                     Component.literal("Arms: " + (s.slim() ? "Slim (Alex)" : "Classic (Steve)")),
                     b -> this.status = msg(SkinFolder.install(s.file(), selected, !s.slim()), "Arm width switched.")
                  )
                  .bounds(rx, by, Math.min(150, rw / 2 - 2), 18)
                  .build()
            );
            this.addRenderableWidget(
               Button.builder(
                     Component.literal("Remove custom skin"),
                     b -> this.status = msg(SkinFolder.remove(selected), "Removed - the built-in skin is back (the file is in old/).")
                  )
                  .bounds(rx + Math.min(150, rw / 2 - 2) + 4, by, Math.min(150, rw / 2 - 2), 18)
                  .build()
            );
         }

         by += 34;
         if (this.creditDraft == null) {
            this.creditDraft = SkinFolder.credit(selected);
         }

         EditBox credit = new EditBox(this.font, rx, by, Math.max(80, rw - 64), 18, Component.literal("Credit"));
         credit.setMaxLength(200);
         credit.setHint(Component.literal("Creator - link"));
         credit.setValue(this.creditDraft);
         credit.setResponder(v -> this.creditDraft = v);
         this.addRenderableWidget(credit);
         this.addRenderableWidget(Button.builder(Component.literal("Save"), b -> {
            SkinFolder.setCredit(selected, this.creditDraft);
            this.status = Component.literal("Credit saved to credits.txt.").withStyle(ChatFormatting.GREEN);
         }).bounds(rx + Math.max(80, rw - 64) + 4, by, 60, 18).build());
      }

      this.addRenderableWidget(
         Button.builder(Component.literal("Open Skins Folder"), b -> Blaze3D.openPath(SkinFolder.dir())).bounds(10, this.height - 26, 130, 20).build()
      );
      this.addRenderableWidget(Button.builder(Component.literal("Done"), b -> this.onClose()).bounds(this.width - 10 - 100, this.height - 26, 100, 20).build());
   }

   private static Component msg(String error, String ok) {
      return error == null ? Component.literal(ok).withStyle(ChatFormatting.GREEN) : Component.literal(error).withStyle(ChatFormatting.RED);
   }

   public void onFilesDrop(List<Path> files) {
      List<Path> pngs = files.stream().filter(px -> px.getFileName().toString().toLowerCase(Locale.ROOT).endsWith(".png")).toList();
      if (pngs.isEmpty()) {
         this.status = Component.literal("Only .png skin files can be used.").withStyle(ChatFormatting.RED);
      } else {
         Map<String, CharacterDef> people = SkinFolder.people();
         if (selected != null && people.containsKey(selected) && pngs.size() == 1) {
            String err = SkinFolder.install(pngs.get(0), selected, null);
            this.status = msg(err, "Skin set for " + people.get(selected).name() + ". It shows in game within a moment.");
            this.rebuildWidgets();
         } else {
            int ok = 0;
            List<String> unknown = new ArrayList<>();

            for (Path p : pngs) {
               String name = p.getFileName().toString();
               if (SkinFolder.matchFile(name) == null) {
                  unknown.add(name);
               } else if (SkinFolder.installAsNamed(p) == null) {
                  ok++;
               }
            }

            this.status = unknown.isEmpty()
               ? Component.literal(ok + " skin(s) added, matched by file name.").withStyle(ChatFormatting.GREEN)
               : Component.literal(ok + " added. Not sure who " + String.join(", ", unknown) + " is: click a character first, then drop one file.")
                  .withStyle(ChatFormatting.GOLD);
            this.rebuildWidgets();
         }
      }
   }

   public void extractRenderState(GuiGraphicsExtractor g) {
      super.extractRenderState(g);
      int rx = 20 + this.listWidth();
      int rw = this.width - rx - 10;
      g.text(this.font, this.title.copy().withStyle(ChatFormatting.BOLD), rx, 8, -1);
      g.text(this.font, Component.literal("Click a character, then drag a skin .png onto this window.").withStyle(ChatFormatting.GRAY), rx, 20, -1);
      int y = 44;
      if (selected != null && SkinFolder.people().containsKey(selected)) {
         CharacterDef c = SkinFolder.people().get(selected);
         SkinFolder.Skin s = SkinFolder.skin(selected);
         g.text(this.font, Component.literal(c.name()).withStyle(ChatFormatting.YELLOW), rx, y, -1);
         g.text(this.font, Component.literal("id: " + c.id()).withStyle(ChatFormatting.DARK_GRAY), rx, y + 12, -1);
         g.text(
            this.font,
            s == null
               ? Component.literal("Using the built-in skin. Drop a .png here to replace it.").withStyle(ChatFormatting.GRAY)
               : Component.literal("Custom skin: " + s.file().getFileName()).withStyle(ChatFormatting.GREEN),
            rx,
            y + 28,
            -1
         );
         g.text(this.font, Component.literal("Skin creator (shown in credits.txt):").withStyle(ChatFormatting.GRAY), rx, y + 80, -1);
         y += 120;
      } else {
         g.text(this.font, Component.literal("No character picked: dropped files are matched by their name,").withStyle(ChatFormatting.GRAY), rx, y, -1);
         g.text(this.font, Component.literal("e.g. satoru_gojo.png, Satoru Gojo.png or gojo.png.").withStyle(ChatFormatting.GRAY), rx, y + 12, -1);
         y += 32;
      }

      for (FormattedCharSequence line : this.font.split(this.status, rw)) {
         g.text(this.font, line, rx, y, -1);
         y += 11;
      }

      y += 4;
      List<String> problems = SkinFolder.problems();
      if (!problems.isEmpty()) {
         g.text(this.font, Component.literal("Files that could not be used:").withStyle(ChatFormatting.GOLD), rx, y, -1);
         y += 12;

         for (String p : problems.subList(0, Math.min(4, problems.size()))) {
            String t = this.font.plainSubstrByWidth(p, rw);
            g.text(this.font, Component.literal(t).withStyle(ChatFormatting.RED), rx, y, -1);
            y += 11;
         }
      }

      int total = this.shown().size() * 20;
      int view = this.bottom() - 44;
      if (total > view) {
         int barH = Math.max(12, view * view / total);
         int barY = 44 + (view - barH) * this.scroll / Math.max(1, total - view);
         g.fill(10 + this.listWidth() + 2, barY, 10 + this.listWidth() + 5, barY + barH, -2130706433);
      }
   }

   public boolean mouseScrolled(double mouseX, double mouseY, double scrollX, double scrollY) {
      int max = Math.max(0, this.shown().size() * 20 - (this.bottom() - 44));
      int next = (int)Math.max(0.0, Math.min((double)max, this.scroll - scrollY * 20.0));
      if (next != this.scroll) {
         this.scroll = next;
         this.rebuildWidgets();
      }

      return true;
   }

   public boolean isPauseScreen() {
      return false;
   }

   public void onClose() {
      this.minecraft.gui.setScreen(this.parent);
   }
}
