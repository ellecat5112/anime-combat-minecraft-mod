package dev.animecombat.client.screen;

import dev.animecombat.bridge.Texts;
import dev.animecombat.client.ClientNetworking;
import dev.animecombat.client.ClientState;
import dev.animecombat.combat.CombatEngine;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.balance.DerivedStats;
import dev.animecombat.core.buff.ActiveBuff;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.BossDef;
import dev.animecombat.core.content.ContentTags;
import dev.animecombat.core.content.CraftDef;
import dev.animecombat.core.content.FightingStyleDef;
import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.MilestoneDef;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.QuestDef;
import dev.animecombat.core.content.QuestlineDef;
import dev.animecombat.core.content.Reward;
import dev.animecombat.core.content.StructureDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.content.FightingStyleDef.ComboDef;
import dev.animecombat.core.content.FightingStyleDef.Mobility;
import dev.animecombat.core.content.QuestDef.Objective;
import dev.animecombat.core.content.Reward.BaseStat;
import dev.animecombat.core.content.Reward.Custom;
import dev.animecombat.core.content.Reward.GrantBuff;
import dev.animecombat.core.content.Reward.GrantCatalyst;
import dev.animecombat.core.content.Reward.RestoreResource;
import dev.animecombat.core.content.Reward.StatPoints;
import dev.animecombat.core.content.Reward.Unlock;
import dev.animecombat.core.content.WeaponDef.Synergy;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.quest.QuestProgress;
import dev.animecombat.core.quest.QuestProgress.Status;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.resource.CoreResources;
import dev.animecombat.core.resource.ResourceCosts;
import dev.animecombat.core.resource.ResourceDef;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.PlayerProfile;
import dev.animecombat.core.stat.CoreStats;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.core.stat.StatDef;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.stat.StatModifier.Operation;
import dev.animecombat.core.text.Display;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.core.text.TextRef;
import dev.animecombat.core.unlock.LockStatus;
import dev.animecombat.core.unlock.LockStatus.StageStatus;
import dev.animecombat.network.Payloads;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.TreeMap;
import java.util.Map.Entry;
import java.util.function.Function;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.world.item.ItemStack;

public final class PlayerMenuScreen extends Screen {
   private static PlayerMenuScreen.Tab lastTab = PlayerMenuScreen.Tab.SLOTS;
   private static final int TOP_PLAIN = 32;
   private static final int TOP_FILTERED = 54;
   private static String search = "";
   private static boolean searchFocused;
   private static final EnumMap<PlayerMenuScreen.Tab, String> FILTER = new EnumMap<>(PlayerMenuScreen.Tab.class);
   private static final Set<String> EXPANDED = new HashSet<>();
   private static final Map<String, Boolean> GROUP_OPEN = new HashMap<>();
   private static final int PAD = 12;
   private PlayerMenuScreen.Tab tab = lastTab;
   private int scroll;
   private String confirmKey;
   private String newSlotName = "";
   private final List<PlayerMenuScreen.Row> rows = new ArrayList<>();
   private int contentHeight;
   private static final Map<String, String> CATEGORY_NAMES = Map.ofEntries(
      Map.entry("jjk/sorcerer", "Sorcerer techniques"),
      Map.entry("jjk/curse", "Cursed spirits"),
      Map.entry("jjk/curse_user", "Curse users"),
      Map.entry("jjk/shikigami", "Shikigami"),
      Map.entry("jjk/extra", "Extra techniques"),
      Map.entry("jjk/corpse", "Cursed corpses"),
      Map.entry("jjk/simurian", "Simurians"),
      Map.entry("naruto/jutsu", "Jutsu"),
      Map.entry("naruto/nature", "Nature transformations"),
      Map.entry("naruto/kekkei", "Kekkei Genkai"),
      Map.entry("naruto/dojutsu", "Dōjutsu"),
      Map.entry("naruto/clan", "Clan techniques"),
      Map.entry("naruto/beast", "Tailed beasts"),
      Map.entry("naruto/sage", "Sage arts"),
      Map.entry("naruto/fanon", "Fanon"),
      Map.entry("fma/homunculus", "Homunculi"),
      Map.entry("fma/alchemist", "Alchemists"),
      Map.entry("fma/military", "Amestrian military"),
      Map.entry("fma/alchemy", "Types of alchemy"),
      Map.entry("fma/deity", "Deities"),
      Map.entry("fma/chimera", "Chimeras"),
      Map.entry("fma/extra", "Contracts")
   );

   public PlayerMenuScreen() {
      super(Component.translatable("animecombat.menu.title"));
   }

   public void refresh() {
      this.rebuildWidgets();
   }

   public boolean isPauseScreen() {
      return false;
   }

   protected void init() {
      int x = 12;

      for (PlayerMenuScreen.Tab t : PlayerMenuScreen.Tab.values()) {
         Component label = Component.translatable("animecombat.menu.tab." + t.key);
         int w = this.font.width(label) + 14;
         Button b = Button.builder((Component)(t == this.tab ? label.copy().withStyle(ChatFormatting.UNDERLINE) : label), btn -> {
            this.tab = t;
            lastTab = t;
            this.scroll = 0;
            this.confirmKey = null;
            this.rebuildWidgets();
         }).bounds(x, 8, w, 18).build();
         b.active = t != this.tab;
         this.addRenderableWidget(b);
         x += w + 4;
      }

      Component skins = Component.literal("Skins");
      int sw = this.font.width(skins) + 14;
      this.addRenderableWidget(
         Button.builder(skins, btn -> this.minecraft.gui.setScreen(new SkinsScreen(this))).bounds(this.width - 12 - sw, 8, sw, 18).build()
      );
      this.filterBar();
      this.rows.clear();
      this.buildRows();
      this.contentHeight = this.rows.stream().mapToInt(rx -> rx.height(9 + 1)).sum();
      this.scroll = Math.max(0, Math.min(this.scroll, Math.max(0, this.contentHeight - this.viewHeight())));
      int y = this.top() - this.scroll;

      for (PlayerMenuScreen.Row r : this.rows) {
         int h = r.height(9 + 1);
         if (y >= this.top() && y + 18 <= this.bottom()) {
            int bx = this.width - 12;

            for (int i = r.buttons().size() - 1; i >= 0; i--) {
               PlayerMenuScreen.Btn spec = r.buttons().get(i);
               int w = this.font.width(spec.label()) + 10;
               bx -= w;
               Button b = Button.builder(spec.label(), btn -> spec.action().run()).bounds(bx, y, w, 16).build();
               b.active = spec.active();
               this.addRenderableWidget(b);
               bx -= 3;
            }
         }

         y += h;
      }

      if (this.tab == PlayerMenuScreen.Tab.SLOTS) {
         EditBox box = new EditBox(this.font, 12, this.height - 26, 160, 18, Component.translatable("animecombat.menu.slot.name"));
         box.setMaxLength(24);
         box.setValue(this.newSlotName);
         box.setHint(Component.translatable("animecombat.menu.slot.name"));
         box.setResponder(v -> this.newSlotName = v);
         this.addRenderableWidget(box);
         this.addRenderableWidget(Button.builder(Component.translatable("animecombat.menu.slot.create"), bxx -> {
            send(new Payloads.SlotAction(Payloads.SlotOp.CREATE, 0, this.newSlotName));
            this.newSlotName = "";
         }).bounds(178, this.height - 26, 90, 18).build());
      }
   }

   private int bottom() {
      return this.tab == PlayerMenuScreen.Tab.SLOTS ? this.height - 32 : this.height - 8;
   }

   private int viewHeight() {
      return this.bottom() - this.top();
   }

   public void extractRenderState(GuiGraphicsExtractor g) {
      super.extractRenderState(g);
      g.enableScissor(0, this.top(), this.width, this.bottom());
      int y = this.top() - this.scroll;
      int lineH = 9 + 1;

      for (PlayerMenuScreen.Row r : this.rows) {
         int h = r.height(lineH);
         if (y + h >= this.top() && y <= this.bottom()) {
            int ly = y + 3;

            for (Component line : r.lines()) {
               g.text(this.font, line, 12, ly, -1);
               ly += lineH;
            }
         }

         y += h;
      }

      g.disableScissor();
      if (this.contentHeight > this.viewHeight()) {
         int barH = Math.max(12, this.viewHeight() * this.viewHeight() / this.contentHeight);
         int barY = this.top() + (this.viewHeight() - barH) * this.scroll / Math.max(1, this.contentHeight - this.viewHeight());
         g.fill(this.width - 5, barY, this.width - 2, barY + barH, -2130706433);
      }
   }

   public boolean mouseScrolled(double mouseX, double mouseY, double scrollX, double scrollY) {
      int max = Math.max(0, this.contentHeight - this.viewHeight());
      int next = (int)Math.max(0.0, Math.min((double)max, this.scroll - scrollY * 18.0));
      if (next != this.scroll) {
         this.scroll = next;
         this.rebuildWidgets();
      }

      return true;
   }

   private int top() {
      return this.filtered() ? 54 : 32;
   }

   private boolean filtered() {
      return this.tab == PlayerMenuScreen.Tab.POWERS
         || this.tab == PlayerMenuScreen.Tab.QUESTS
         || this.tab == PlayerMenuScreen.Tab.WEAPONS
         || this.tab == PlayerMenuScreen.Tab.RACES;
   }

   private static List<String> filters(PlayerMenuScreen.Tab t) {
      return switch (t) {
         case POWERS -> List.of("all", "unlocked", "locked", "styles");
         default -> List.of();
         case QUESTS -> List.of("active", "available", "questlines", "completed", "loop");
         case WEAPONS -> List.of("all", "unlocked", "locked");
         case RACES -> List.of("all", "transforming");
      };
   }

   private String filter() {
      String f = FILTER.get(this.tab);
      if (f != null) {
         return f;
      } else if (this.tab == PlayerMenuScreen.Tab.QUESTS) {
         boolean anyActive = ClientState.slot()
            .map(sl -> sl.quests().values().stream().anyMatch(q -> q.status() == Status.ACTIVE || q.status() == Status.READY))
            .orElse(false);
         return anyActive ? "active" : "available";
      } else {
         return "all";
      }
   }

   private void filterBar() {
      if (this.filtered()) {
         EditBox box = new EditBox(this.font, 12, 31, 140, 16, Component.translatable("animecombat.menu.search"));
         box.setHint(Component.translatable("animecombat.menu.search").withStyle(ChatFormatting.DARK_GRAY));
         box.setMaxLength(40);
         box.setValue(search);
         box.setResponder(v -> {
            if (!v.equals(search)) {
               search = v;
               searchFocused = true;
               this.scroll = 0;
               this.rebuildWidgets();
            }
         });
         this.addRenderableWidget(box);
         if (searchFocused) {
            this.setInitialFocus(box);
            searchFocused = false;
         }

         int x = 158;
         String cur = this.filter();

         for (String f : filters(this.tab)) {
            Component label = Component.translatable("animecombat.menu.filter." + f);
            int w = this.font.width(label) + 12;
            Button b = Button.builder((Component)(f.equals(cur) ? label.copy().withStyle(ChatFormatting.UNDERLINE) : label), btn -> {
               FILTER.put(this.tab, f);
               this.scroll = 0;
               this.rebuildWidgets();
            }).bounds(x, 31, w, 16).build();
            b.active = !f.equals(cur);
            this.addRenderableWidget(b);
            x += w + 3;
         }
      }
   }

   private static boolean matches(String... texts) {
      String q = search.strip().toLowerCase(Locale.ROOT);
      if (q.isEmpty()) {
         return true;
      } else {
         for (String t : texts) {
            if (t != null && t.toLowerCase(Locale.ROOT).contains(q)) {
               return true;
            }
         }

         return false;
      }
   }

   private static boolean searching() {
      return !search.isBlank();
   }

   private static String plain(TextRef t) {
      return Texts.text(t).getString();
   }

   private boolean group(String key, Component title, int count, boolean openByDefault) {
      boolean open = searching() || GROUP_OPEN.getOrDefault(key, openByDefault);
      MutableComponent line = Component.literal(open ? "▾ " : "▸ ").append(title).append(Component.literal("  (" + count + ")").withStyle(ChatFormatting.GRAY));
      this.rows
         .add(
            new PlayerMenuScreen.Row(
               List.of(line.withStyle(ChatFormatting.GOLD)),
               searching()
                  ? List.of()
                  : List.of(new PlayerMenuScreen.Btn(Component.translatable(open ? "animecombat.menu.collapse" : "animecombat.menu.expand"), () -> {
                     GROUP_OPEN.put(key, !open);
                     this.rebuildWidgets();
                  }, true))
            )
         );
      return open;
   }

   private PlayerMenuScreen.Btn detailsButton(String key) {
      boolean open = EXPANDED.contains(key);
      return new PlayerMenuScreen.Btn(Component.translatable(open ? "animecombat.menu.less" : "animecombat.menu.details"), () -> {
         if (!EXPANDED.remove(key)) {
            EXPANDED.add(key);
         }

         this.rebuildWidgets();
      }, true);
   }

   private static String packName(String namespace) {
      return switch (namespace) {
         case "jjk" -> "Jujutsu Kaisen";
         case "fma" -> "Fullmetal Alchemist";
         case "naruto" -> "Naruto";
         case "dragonball" -> "Dragon Ball";
         case "onepiece" -> "One Piece";
         case "sds" -> "Seven Deadly Sins";
         case "codegeass" -> "Code Geass";
         case "animecombat" -> "Core";
         default -> Character.toUpperCase(namespace.charAt(0)) + namespace.substring(1);
      };
   }

   private static String category(ContentId id, List<String> tags) {
      String pack = packName(id.namespace());

      for (String t : tags) {
         String name = CATEGORY_NAMES.get(t);
         if (name != null) {
            return pack + " · " + name;
         }
      }

      return pack;
   }

   private static <T> Map<String, List<T>> grouped(List<T> items, Function<T, String> key) {
      Map<String, List<T>> out = new TreeMap<>();

      for (T t : items) {
         out.computeIfAbsent(key.apply(t), k -> new ArrayList<>()).add(t);
      }

      return out;
   }

   private void buildRows() {
      Optional<PlayerProfile> profile = ClientState.profile();
      Optional<CharacterSlot> slot = ClientState.slot();
      if (!profile.isEmpty() && !slot.isEmpty()) {
         switch (this.tab) {
            case SLOTS:
               this.slotsTab(profile.get());
               break;
            case POWERS:
               this.powersTab(slot.get());
               break;
            case STATS:
               this.statsTab(slot.get());
               break;
            case QUESTS:
               this.questsTab(slot.get());
               break;
            case WEAPONS:
               this.weaponsTab(slot.get());
               break;
            case RACES:
               this.racesTab(slot.get());
         }
      } else {
         this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.waiting").withStyle(ChatFormatting.GRAY)), List.of()));
      }
   }

   private void slotsTab(PlayerProfile profile) {
      for (int i = 0; i < profile.slots().size(); i++) {
         CharacterSlot s = profile.slots().get(i);
         boolean active = i == profile.activeIndex();
         int idx = i;
         List<Component> lines = new ArrayList<>();
         MutableComponent title = Component.literal(i + 1 + ". " + s.name()).withStyle(ChatFormatting.BOLD);
         if (active) {
            title.append(Component.literal(" ").append(Component.translatable("animecombat.menu.slot.active")).withStyle(ChatFormatting.GREEN));
         }

         lines.add(title);
         lines.add(
            Component.translatable(
                  "animecombat.menu.slot.summary",
                  new Object[]{
                     s.unlocked(ContentType.POWER).size(),
                     s.unlocked(ContentType.ABILITY).size(),
                     s.unlocked(ContentType.FIGHTING_STYLE).size(),
                     s.unlocked(ContentType.WEAPON).size(),
                     s.unspentStatPoints()
                  }
               )
               .withStyle(ChatFormatting.GRAY)
         );
         List<PlayerMenuScreen.Btn> buttons = new ArrayList<>();
         buttons.add(
            new PlayerMenuScreen.Btn(
               Component.translatable("animecombat.menu.slot.switch"), () -> send(new Payloads.SlotAction(Payloads.SlotOp.SWITCH, idx, "")), !active
            )
         );
         buttons.add(
            this.confirmButton(
               "reset:" + i, Component.translatable("animecombat.menu.slot.reset"), () -> send(new Payloads.SlotAction(Payloads.SlotOp.RESET, idx, "")), true
            )
         );
         buttons.add(
            this.confirmButton(
               "delete:" + i,
               Component.translatable("animecombat.menu.slot.delete"),
               () -> send(new Payloads.SlotAction(Payloads.SlotOp.DELETE, idx, "")),
               profile.slots().size() > 1
            )
         );
         this.rows.add(new PlayerMenuScreen.Row(lines, buttons));
      }

      this.rows
         .add(
            new PlayerMenuScreen.Row(
               List.of(
                  Component.translatable("animecombat.menu.slot.limit", new Object[]{profile.slots().size(), engine().slots().rules().maxSlots()})
                     .withStyle(ChatFormatting.DARK_GRAY)
               ),
               List.of()
            )
         );
   }

   private void powersTab(CharacterSlot slot) {
      if (this.filter().equals("styles")) {
         this.stylesSection(slot);
      } else {
         ContentRegistry reg = reg();
         StatBlock eff = engine().stats().effective(slot);
         String f = this.filter();
         List<PowerDef> shown = new ArrayList<>();

         for (PowerDef p : reg.powers()) {
            boolean unlocked = slot.isUnlocked(p.target());
            if ((!f.equals("unlocked") || unlocked) && (!f.equals("locked") || !unlocked)) {
               boolean abilityHit = p.abilities().stream().anyMatch(a -> matches(plain(a.display().name())));
               if (matches(plain(p.display().name()), p.id().toString()) || abilityHit) {
                  shown.add(p);
               }
            }
         }

         Optional<PowerDef> equipped = slot.loadout().power().flatMap(reg::power);
         if (equipped.isPresent() && shown.contains(equipped.get())) {
            this.header("animecombat.menu.section.equipped");
            this.powerEntry(slot, equipped.get(), eff, true);
         }

         if (shown.isEmpty()) {
            this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.none").withStyle(ChatFormatting.GRAY)), List.of()));
         } else {
            Comparator<PowerDef> order = Comparator.<PowerDef, Boolean>comparing(px -> !slot.isUnlocked(px.target()))
               .thenComparing(px -> plain(px.display().name()));
            grouped(shown, px -> category(px.id(), px.tags()))
               .forEach(
                  (cat, list) -> {
                     list.sort(order);
                     long mine = list.stream().filter(px -> slot.isUnlocked(px.target())).count();
                     Component title = Component.literal(cat)
                        .append(mine > 0L ? Component.literal("  " + mine + " unlocked").withStyle(ChatFormatting.GREEN) : Component.empty());
                     if (this.group("power:" + cat, title, list.size(), mine > 0L || !f.equals("all"))) {
                        for (PowerDef px : list) {
                           if (!equipped.isPresent() || equipped.get() != px) {
                              this.powerEntry(slot, px, eff, false);
                           }
                        }
                     }
                  }
               );
         }
      }
   }

   private void powerEntry(CharacterSlot slot, PowerDef p, StatBlock eff, boolean equippedSection) {
      boolean equipped = slot.loadout().power().map(p.id()::equals).orElse(false);
      boolean unlocked = slot.isUnlocked(p.target());
      GateResult status = engine().gate().status(slot, p.target());
      String key = "power:" + p.id();
      boolean open = EXPANDED.contains(key) || searching() && !matches(plain(p.display().name()));
      long visible = p.abilities().stream().filter(ax -> !ContentTags.has(ax.tags(), "animecombat:hidden")).count();
      List<Component> lines = new ArrayList<>();
      MutableComponent title = Texts.text(p.display().name()).withStyle(ChatFormatting.BOLD);
      if (equipped) {
         title.append(Component.literal(" ").append(Component.translatable("animecombat.menu.equipped")).withStyle(ChatFormatting.GREEN));
      } else if (unlocked) {
         title.append(Component.literal(" ").append(Component.translatable("animecombat.menu.unlocked")).withStyle(ChatFormatting.DARK_GREEN));
      }

      lines.add(title);
      MutableComponent summary = Component.translatable("animecombat.menu.power.summary", new Object[]{visible, p.modes().size()});
      if (!unlocked) {
         summary.append(Component.literal("  ")).append(this.lockLines(slot, p.target()).get(0));
      }

      lines.add(indent(summary.withStyle(ChatFormatting.GRAY)));
      List<PlayerMenuScreen.Btn> buttons = new ArrayList<>();
      buttons.add(this.detailsButton(key));
      buttons.add(
         equipped
            ? new PlayerMenuScreen.Btn(
               Component.translatable("animecombat.menu.unequip"), () -> send(new Payloads.LoadoutAction(Payloads.LoadoutOp.UNEQUIP_POWER, "", 0)), true
            )
            : new PlayerMenuScreen.Btn(
               Component.translatable("animecombat.menu.equip"),
               () -> send(new Payloads.LoadoutAction(Payloads.LoadoutOp.EQUIP_POWER, p.id().toString(), 0)),
               status.allowed()
            )
      );
      this.rows.add(new PlayerMenuScreen.Row(lines, buttons));
      if (open) {
         List<Component> detail = new ArrayList<>();
         this.description(p.display()).ifPresent(d -> detail.add(indent(d)));
         this.lockLines(slot, p.target()).forEach(l -> detail.add(indent(l)));
         detail.add(indent(this.requirementLine(p.requirements(), eff)));
         this.rows.add(new PlayerMenuScreen.Row(detail, List.of()));

         for (ModeStageDef m : p.modes()) {
            this.rows.add(new PlayerMenuScreen.Row(this.modeLines(slot, p, m, eff), List.of()));
         }

         for (AbilityDef a : p.abilities()) {
            if (!ContentTags.has(a.tags(), "animecombat:hidden")) {
               List<Component> al = new ArrayList<>();
               MutableComponent name = Component.literal("   ↳ ").append(Texts.text(a.display().name()));
               int bound = slot.loadout().abilityBar().indexOf(a.id());
               if (bound >= 0) {
                  name.append(Component.literal(" [" + (bound + 1) + "]").withStyle(ChatFormatting.YELLOW));
               }

               if (a.isModeSkill()) {
                  name.append(Component.literal("  "))
                     .append(Component.translatable("animecombat.menu.mode_skill", new Object[]{a.modeStage()}).withStyle(ChatFormatting.LIGHT_PURPLE));
               }

               if (ContentTags.has(a.tags(), "animecombat:passive")) {
                  name.append(Component.literal("  ")).append(Component.translatable("animecombat.menu.passive").withStyle(ChatFormatting.AQUA));
               } else if (ContentTags.has(a.tags(), "animecombat:ultimate")) {
                  name.append(Component.literal("  ")).append(Component.translatable("animecombat.menu.ultimate").withStyle(ChatFormatting.GOLD));
               }

               al.add(name);
               this.lockLines(slot, a.target()).forEach(l -> al.add(indent(l)));
               al.add(indent(this.requirementLine(p.requirements().and(a.requirements()), eff)));
               al.add(
                  indent(
                     this.costLine("animecombat.menu.cost", a.costs())
                        .append(Component.literal("  "))
                        .append(
                           Component.translatable("animecombat.menu.cooldown", new Object[]{String.format("%.1f", a.cooldownTicks() / 20.0)})
                              .withStyle(ChatFormatting.DARK_GRAY)
                        )
                  )
               );
               List<PlayerMenuScreen.Btn> bind = new ArrayList<>();
               boolean canBind = (equipped || ContentTags.has(p.tags(), "animecombat:universal")) && slot.isUnlocked(a.target()) && !ContentTags.unbindable(a);

               for (int i = 0; i < 4; i++) {
                  int idx = i;
                  bind.add(
                     new PlayerMenuScreen.Btn(
                        Component.literal(String.valueOf(i + 1)),
                        () -> send(new Payloads.LoadoutAction(Payloads.LoadoutOp.BIND_ABILITY, a.id().toString(), idx)),
                        canBind && bound != i
                     )
                  );
               }

               this.rows.add(new PlayerMenuScreen.Row(al, bind));
            }
         }
      }
   }

   // ------------------------------------------------------------------ races
   private void racesTab(CharacterSlot slot) {
      ContentRegistry reg = reg();
      StatBlock eff = engine().stats().effective(slot);
      dev.animecombat.core.content.RaceDef mine = slot.race().flatMap(reg::race).orElse(null);
      if (reg.races().isEmpty()) {
         this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.race.none_loaded").withStyle(ChatFormatting.GRAY)), List.of()));
         return;
      }

      if (mine == null) {
         this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.race.pick").withStyle(ChatFormatting.YELLOW)), List.of()));
      } else if (!searching()) {
         this.header("animecombat.menu.race.yours");
         this.raceEntry(slot, mine, true);
         this.header("animecombat.menu.race.transformations");
         this.rows
            .add(
               new PlayerMenuScreen.Row(
                  List.of(
                     Component.translatable(
                           "animecombat.menu.race.transform_hint",
                           new Object[]{dev.animecombat.client.KeyBindings.transform.getTranslatedKeyMessage(), dev.animecombat.client.KeyBindings.modeExit.getTranslatedKeyMessage()}
                        )
                        .withStyle(ChatFormatting.GRAY)
                  ),
                  List.of()
               )
            );
         if (mine.transformations().isEmpty()) {
            this.rows.add(new PlayerMenuScreen.Row(List.of(indent(Component.translatable("animecombat.menu.race.no_forms").withStyle(ChatFormatting.DARK_GRAY))), List.of()));
         }

         for (ContentId lineId : mine.transformations()) {
            reg.power(lineId).ifPresent(line -> this.transformationEntry(slot, line, eff));
         }
      }

      boolean onlyForms = "transforming".equals(this.filter());
      this.header("animecombat.menu.race.all");
      Map<String, List<dev.animecombat.core.content.RaceDef>> groups = grouped(
         reg.races()
            .stream()
            .filter(r -> !r.hidden())
            .filter(r -> !onlyForms || !r.transformations().isEmpty())
            .filter(r -> matches(plain(r.display().name()), r.group(), String.join(" ", r.traits())))
            .sorted(Comparator.comparing((dev.animecombat.core.content.RaceDef r) -> plain(r.display().name())))
            .toList(),
         r -> r.group().isEmpty() ? packName(r.id().namespace()) : r.group()
      );
      groups.forEach((group, list) -> {
         boolean hasMine = mine != null && list.contains(mine);
         if (this.group("race:" + group, Component.literal(group), list.size(), hasMine || groups.size() <= 2)) {
            for (dev.animecombat.core.content.RaceDef r : list) {
               this.raceEntry(slot, r, false);
            }
         }
      });
   }

   private void raceEntry(CharacterSlot slot, dev.animecombat.core.content.RaceDef r, boolean yours) {
      ContentRegistry reg = reg();
      boolean chosen = slot.race().map(r.id()::equals).orElse(false);
      String key = "race:" + r.id();
      boolean open = yours || EXPANDED.contains(key);
      List<Component> lines = new ArrayList<>();
      MutableComponent title = Texts.text(r.display().name()).withStyle(ChatFormatting.BOLD).withColor(r.color());
      if (chosen) {
         title.append(Component.literal(" ").append(Component.translatable("animecombat.menu.race.chosen")).withStyle(ChatFormatting.GREEN));
      }

      lines.add(title);
      lines.add(
         indent(
            Component.translatable("animecombat.menu.race.summary", new Object[]{r.transformations().size(), r.powers().size(), r.traits().size()})
               .withStyle(ChatFormatting.GRAY)
         )
      );
      List<PlayerMenuScreen.Btn> buttons = new ArrayList<>();
      if (!yours) {
         buttons.add(this.detailsButton(key));
      }

      if (!chosen) {
         Runnable choose = () -> send(new Payloads.RaceAction(Payloads.RaceOp.CHOOSE, r.id().toString()));
         buttons.add(
            slot.race().isPresent()
               ? this.confirmButton("race:" + r.id(), Component.translatable("animecombat.menu.race.choose"), choose, true)
               : new PlayerMenuScreen.Btn(Component.translatable("animecombat.menu.race.choose"), choose, true)
         );
      }

      this.rows.add(new PlayerMenuScreen.Row(lines, buttons));
      if (open) {
         List<Component> detail = new ArrayList<>();
         this.description(r.display()).ifPresent(d -> wrap(d.getString(), 100).forEach(l -> detail.add(indent(Component.literal(l).withStyle(ChatFormatting.ITALIC, ChatFormatting.GRAY)))));
         if (!r.modifiers().isEmpty()) {
            detail.add(indent(Component.translatable("animecombat.menu.race.bonuses").append(this.modifiers(r.modifiers())).withStyle(ChatFormatting.DARK_AQUA)));
         }

         for (String t : r.traits()) {
            wrap("• " + t, 100).forEach(l -> detail.add(indent(Component.literal(l).withStyle(ChatFormatting.AQUA))));
         }

         if (!r.powers().isEmpty()) {
            MutableComponent pw = Component.translatable("animecombat.menu.race.powers");
            for (int i = 0; i < r.powers().size(); i++) {
               pw.append(i == 0 ? " " : ", ").append(Texts.name(reg, ContentType.POWER, r.powers().get(i)));
            }

            detail.add(indent(pw.withStyle(ChatFormatting.LIGHT_PURPLE)));
         }

         if (!r.transformations().isEmpty() && !yours) {
            StringBuilder sb = new StringBuilder();
            for (ContentId t : r.transformations()) {
               reg.power(t).ifPresent(p -> {
                  StringBuilder chain = new StringBuilder();
                  p.modes().forEach(m -> chain.append(chain.isEmpty() ? "" : " > ").append(plain(m.display().name())));
                  sb.append(sb.isEmpty() ? "" : " | ").append(plain(p.display().name())).append(p.modes().size() > 1 ? ": " + chain : "");
               });
            }

            wrap(Component.translatable("animecombat.menu.race.forms").getString() + " " + sb, 100)
               .forEach(l -> detail.add(indent(Component.literal(l).withStyle(ChatFormatting.GOLD))));
         }

         if (!detail.isEmpty()) {
            this.rows.add(new PlayerMenuScreen.Row(detail, List.of()));
         }
      }
   }

   private void transformationEntry(CharacterSlot slot, PowerDef line, StatBlock eff) {
      boolean selected = slot.transformation().map(line.id()::equals).orElse(false);
      long unlocked = line.modes().stream().filter(m -> slot.isUnlocked(m.target())).count();
      String key = "form:" + line.id();
      boolean open = EXPANDED.contains(key) || selected;
      List<Component> lines = new ArrayList<>();
      MutableComponent title = Component.literal("◆ ").append(Texts.text(line.display().name())).withStyle(ChatFormatting.BOLD);
      if (selected) {
         title.append(Component.literal(" ").append(Component.translatable("animecombat.menu.race.selected")).withStyle(ChatFormatting.GREEN));
      }

      lines.add(title);
      lines.add(indent(Component.translatable("animecombat.menu.race.form_summary", new Object[]{unlocked, line.modes().size()}).withStyle(ChatFormatting.GRAY)));
      List<PlayerMenuScreen.Btn> buttons = new ArrayList<>();
      if (!selected) {
         buttons.add(this.detailsButton(key));
      }

      buttons.add(
         selected
            ? new PlayerMenuScreen.Btn(Component.translatable("animecombat.menu.race.deselect"), () -> send(new Payloads.RaceAction(Payloads.RaceOp.SELECT_FORM, "")), true)
            : new PlayerMenuScreen.Btn(
               Component.translatable("animecombat.menu.race.select"), () -> send(new Payloads.RaceAction(Payloads.RaceOp.SELECT_FORM, line.id().toString())), true
            )
      );
      this.rows.add(new PlayerMenuScreen.Row(lines, buttons));
      if (open) {
         this.description(line.display()).ifPresent(d -> {
            List<Component> dl = new ArrayList<>();
            wrap(d.getString(), 100).forEach(l -> dl.add(indent(Component.literal(l).withStyle(ChatFormatting.ITALIC, ChatFormatting.GRAY))));
            this.rows.add(new PlayerMenuScreen.Row(dl, List.of()));
         });

         for (ModeStageDef m : line.modes()) {
            this.rows.add(new PlayerMenuScreen.Row(this.modeLines(slot, line, m, eff), List.of()));
         }
      }
   }

   private static List<String> wrap(String text, int width) {
      List<String> out = new ArrayList<>();
      StringBuilder cur = new StringBuilder();

      for (String word : text.split(" ")) {
         if (cur.length() + word.length() + 1 > width && !cur.isEmpty()) {
            out.add(cur.toString());
            cur.setLength(0);
         }

         cur.append(cur.isEmpty() ? "" : " ").append(word);
      }

      if (!cur.isEmpty()) {
         out.add(cur.toString());
      }

      return out;
   }

   private void stylesSection(CharacterSlot slot) {
      StatBlock eff = engine().stats().effective(slot);
      ContentRegistry reg = reg();
      this.header("animecombat.menu.section.styles");
      StatBlock effNoStyle = engine().stats().effectiveWithoutStyle(slot);

      for (FightingStyleDef s : reg.styles()) {
         if (matches(plain(s.display().name()))) {
            boolean equipped = slot.loadout().style().map(s.id()::equals).orElse(false);
            GateResult status = engine().gate().status(slot, s.target());
            List<Component> lines = this.entryLines(slot, s, s.requirements(), effNoStyle, equipped);
            Mobility m = s.mobility();
            lines.add(
               indent(
                  Component.translatable(
                        "animecombat.menu.style.mobility",
                        new Object[]{
                           pct(m.dashDistanceMultiplier()),
                           pct(m.dashCooldownMultiplier()),
                           pct(m.dashCostMultiplier()),
                           m.airDashes(),
                           m.extraJumps(),
                           pct(m.guardDamageReduction())
                        }
                     )
                     .withStyle(ChatFormatting.DARK_AQUA)
               )
            );
            if (!s.passives().isEmpty()) {
               lines.add(indent(Component.translatable("animecombat.menu.passives").append(this.modifiers(s.passives())).withStyle(ChatFormatting.DARK_AQUA)));
            }

            for (ComboDef c : s.combos()) {
               StringBuilder seq = new StringBuilder();
               c.steps().forEach(st -> seq.append(seq.isEmpty() ? "" : " → ").append(st.input().name().charAt(0)));
               MutableComponent line = Component.literal("• " + c.key() + ": " + seq).withStyle(ChatFormatting.GRAY);
               if (!c.requirements().isEmpty()) {
                  line.append(Component.literal("  ")).append(this.requirementLine(c.requirements(), eff));
               }

               lines.add(indent(line));
            }

            List<PlayerMenuScreen.Btn> buttons = List.of(
               equipped
                  ? new PlayerMenuScreen.Btn(
                     Component.translatable("animecombat.menu.unequip"), () -> send(new Payloads.LoadoutAction(Payloads.LoadoutOp.UNEQUIP_STYLE, "", 0)), true
                  )
                  : new PlayerMenuScreen.Btn(
                     Component.translatable("animecombat.menu.equip"),
                     () -> send(new Payloads.LoadoutAction(Payloads.LoadoutOp.EQUIP_STYLE, s.id().toString(), 0)),
                     status.allowed()
                  )
            );
            this.rows.add(new PlayerMenuScreen.Row(lines, buttons));
         }
      }
   }

   private List<Component> modeLines(CharacterSlot slot, PowerDef p, ModeStageDef m, StatBlock eff) {
      List<Component> out = new ArrayList<>();
      boolean active = ClientState.mode().map(am -> am.power().equals(p.id()) && am.stage() == m.stage()).orElse(false);
      MutableComponent title = Component.literal("   ◆ ")
         .append(Component.translatable("animecombat.menu.mode.stage", new Object[]{m.stage(), Texts.text(m.display().name())}))
         .withStyle(ChatFormatting.LIGHT_PURPLE);
      if (active) {
         title.append(Component.literal(" ")).append(Component.translatable("animecombat.menu.mode.active").withStyle(ChatFormatting.GOLD));
      }

      out.add(title);
      this.lockLines(slot, m.target()).forEach(l -> out.add(indent(indent(l))));
      out.add(indent(indent(this.requirementLine(m.requirements(), eff))));
      out.add(
         indent(
            indent(
               this.costLine("animecombat.menu.mode.enter", ResourceCosts.of(CoreResources.MODE, m.entryCost()))
                  .append(Component.literal("  "))
                  .append(Component.translatable("animecombat.menu.mode.drain", new Object[]{String.format("%.1f", m.drainPerSecond())}).withColor(modeColor()))
            )
         )
      );
      if (!m.modifiers().isEmpty()) {
         out.add(
            indent(indent(Component.translatable("animecombat.menu.mode.grants").append(this.modifiers(m.modifiers())).withStyle(ChatFormatting.DARK_AQUA)))
         );
      }

      return out;
   }

   private static int modeColor() {
      return reg().resource(CoreResources.MODE).map(r -> r.color() & 16777215).orElse(10636799);
   }

   private void statsTab(CharacterSlot slot) {
      StatBlock base = engine().stats().base(slot);
      StatBlock eff = engine().stats().effective(slot);
      int points = slot.unspentStatPoints();
      this.rows
         .add(
            new PlayerMenuScreen.Row(
               List.of(
                  Component.translatable("animecombat.menu.stat.points", new Object[]{points})
                     .withStyle(points > 0 ? ChatFormatting.GOLD : ChatFormatting.GRAY)
               ),
               List.of()
            )
         );

      for (StatDef def : reg().stats()) {
         int b = base.get(def.id());
         int e = eff.get(def.id());
         MutableComponent line = Texts.text(def.display().name())
            .withStyle(ChatFormatting.BOLD)
            .append(Component.literal(": " + b).withStyle(ChatFormatting.WHITE));
         if (e != b) {
            line.append(Component.literal(" → " + e + " (" + (e > b ? "+" : "") + (e - b) + ")").withStyle(e > b ? ChatFormatting.GREEN : ChatFormatting.RED));
         }

         line.append(Component.literal("  / " + def.max()).withStyle(ChatFormatting.DARK_GRAY));
         String id = def.id().toString();
         this.rows
            .add(
               new PlayerMenuScreen.Row(
                  List.of(line),
                  List.of(
                     new PlayerMenuScreen.Btn(Component.literal("+1"), () -> send(new Payloads.AllocateStat(id, 1)), points >= 1 && b < def.max()),
                     new PlayerMenuScreen.Btn(Component.literal("+5"), () -> send(new Payloads.AllocateStat(id, 5)), points >= 1 && b < def.max())
                  )
               )
            );
      }

      this.header("animecombat.menu.section.resources");

      for (ResourceDef r : reg().resources()) {
         double max = r.max(eff);
         double cur = ClientState.bar(r.id()).map(b -> (double)b.current()).orElse(engine().resources().current(slot, r.id(), eff));
         MutableComponent line = Texts.text(r.display().name())
            .withColor(r.color() & 16777215)
            .append(Component.literal(String.format(": %.0f / %.0f", cur, max)).withStyle(ChatFormatting.WHITE));
         line.append(Component.literal("  "))
            .append(
               Component.translatable(
                     "animecombat.menu.resource.scaling",
                     new Object[]{
                        Texts.name(reg(), ContentType.STAT, r.stat()), String.format("%.1f", r.perPoint()), String.format("%.1f", r.regenPerSecond())
                     }
                  )
                  .withStyle(ChatFormatting.DARK_GRAY)
            );
         this.rows.add(new PlayerMenuScreen.Row(List.of(line), List.of()));
      }

      this.header("animecombat.menu.section.derived");
      DerivedStats derived = engine().derived();
      int defense = eff.get(CoreStats.DEFENSE);
      this.rows
         .add(
            new PlayerMenuScreen.Row(
               List.of(
                  Component.translatable("animecombat.menu.derived.health", new Object[]{String.format("%+.0f", derived.bonusHealth(eff))})
                     .withStyle(ChatFormatting.RED),
                  Component.translatable(
                        "animecombat.menu.derived.defense",
                        new Object[]{String.format("%.1f", defense * derived.balance().defenseFlatPerPoint()), pct(derived.defenseReductionFraction(defense))}
                     )
                     .withStyle(ChatFormatting.AQUA),
                  Component.translatable(
                        "animecombat.menu.derived.movement",
                        new Object[]{
                           String.format("%.0f", combat().movement().dashCost(slot).get(CoreResources.STAMINA)), combat().movement().maxAirJumps(slot)
                        }
                     )
                     .withStyle(ChatFormatting.GOLD)
               ),
               List.of()
            )
         );
      this.header("animecombat.menu.section.buffs");
      if (slot.buffs().isEmpty()) {
         this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.none").withStyle(ChatFormatting.GRAY)), List.of()));
      }

      for (ActiveBuff a : slot.buffs()) {
         MutableComponent line = Texts.name(reg(), ContentType.BUFF, a.buffId()).withStyle(ChatFormatting.LIGHT_PURPLE);
         if (a.stacks() > 1) {
            line.append(Component.literal(" ×" + a.stacks()));
         }

         line.append(Component.literal("  "))
            .append(
               a.permanent()
                  ? Component.translatable("animecombat.menu.buff.permanent")
                  : Component.translatable("animecombat.menu.buff.remaining", new Object[]{String.format("%.0f", a.remainingTicks() / 20.0)})
            )
            .withStyle(ChatFormatting.GRAY);
         List<Component> lines = new ArrayList<>(List.of(line));
         reg().buff(a.buffId()).ifPresent(d -> lines.add(indent(this.modifiers(d.modifiers()).withStyle(ChatFormatting.DARK_AQUA))));
         this.rows.add(new PlayerMenuScreen.Row(lines, List.of()));
      }
   }

   private void questsTab(CharacterSlot slot) {
      String f = this.filter();
      if (f.equals("loop")) {
         this.milestoneSection(slot);
      } else {
         Map<ContentId, QuestlineDef> lineOf = new HashMap<>();

         for (QuestlineDef line : reg().questlines()) {
            for (ContentId step : line.steps()) {
               lineOf.putIfAbsent(step, line);
            }
         }

         if (f.equals("questlines")) {
            this.questlines(slot);
         } else {
            List<QuestDef> shown = new ArrayList<>();

            for (QuestDef q : reg().quests()) {
               QuestProgress p = slot.quests().get(q.id());
               Status st = p == null ? null : p.status();

               boolean keep = switch (f) {
                  case "active" -> st == Status.ACTIVE || st == Status.READY;
                  case "completed" -> st == Status.COMPLETED || p != null && p.completions() > 0;
                  default -> (st == null || st == Status.COMPLETED && q.repeatable())
                     && engine().quests().acceptBlockers(slot, q.id()).isEmpty()
                     && reg().questAllowedForRace(q.id(), slot.race().orElse(null));
               };
               QuestlineDef line = lineOf.get(q.id());
               if (keep && matches(plain(q.display().name()), line == null ? null : plain(line.display().name()))) {
                  shown.add(q);
               }
            }

            if (shown.isEmpty()) {
               this.rows
                  .add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.quest.none_" + f).withStyle(ChatFormatting.GRAY)), List.of()));
               if (f.equals("active")) {
                  this.rows
                     .add(
                        new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.quest.hint").withStyle(ChatFormatting.DARK_GRAY)), List.of())
                     );
               }
            } else if (f.equals("active")) {
               shown.sort(Comparator.comparing(q -> slot.quests().get(q.id()).status() != Status.READY));

               for (QuestDef q : shown) {
                  QuestlineDef line = lineOf.get(q.id());
                  this.questRow(
                     slot,
                     q,
                     line == null ? Component.empty() : Texts.text(line.display().name()).withStyle(ChatFormatting.DARK_GRAY).append(Component.literal(" › ")),
                     false
                  );
               }
            } else {
               grouped(
                     shown,
                     q -> {
                        QuestlineDef linex = lineOf.get(q.id());
                        return linex != null
                           ? packName(linex.id().namespace()) + " · " + plain(linex.display().name())
                           : packName(q.id().namespace()) + " · " + Language.getInstance().getOrDefault("animecombat.menu.quest.side", "Side quests");
                     }
                  )
                  .forEach((g, list) -> {
                     if (this.group("quest:" + f + ":" + g, Component.literal(g), list.size(), list.size() <= 6)) {
                        for (QuestDef q : list) {
                           this.questRow(slot, q, Component.literal("   "), true);
                        }
                     }
                  });
            }
         }
      }
   }

   private void questlines(CharacterSlot slot) {
      StatBlock eff = engine().stats().effective(slot);
      List<QuestlineDef> lines = reg().questlines().stream().filter(l -> matches(plain(l.display().name()))).toList();
      if (lines.isEmpty()) {
         this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.none").withStyle(ChatFormatting.GRAY)), List.of()));
      } else {
         grouped(new ArrayList<>(lines), l -> packName(l.id().namespace()))
            .forEach(
               (pack, list) -> {
                  list.sort(
                     Comparator.<QuestlineDef, Boolean>comparing(l -> slot.milestones().has(l.milestone()))
                        .thenComparing(l -> -((int)l.steps().stream().filter(q -> completions(slot, q) > 0).count()))
                        .thenComparing(l -> plain(l.display().name()))
                  );
                  if (this.group("questline:" + pack, Component.literal(pack), list.size(), true)) {
                     for (QuestlineDef line : list) {
                        int done = (int)line.steps().stream().filter(q -> completions(slot, q) > 0).count();
                        boolean complete = slot.milestones().has(line.milestone());
                        String key = "questline:" + line.id();
                        MutableComponent title = Texts.text(line.display().name())
                           .withStyle(ChatFormatting.BOLD)
                           .append(
                              Component.literal("  " + bar(done, line.steps().size()) + " " + done + "/" + line.steps().size())
                                 .withStyle(complete ? ChatFormatting.GREEN : (done > 0 ? ChatFormatting.YELLOW : ChatFormatting.GRAY))
                           );
                        List<Component> out = new ArrayList<>(List.of(title));
                        if (EXPANDED.contains(key)) {
                           this.description(line.display()).ifPresent(d -> out.add(indent(d)));
                           if (!line.requirements().isEmpty()) {
                              out.add(indent(this.requirementLine(line.requirements(), eff)));
                           }

                           if (!line.rewards().isEmpty()) {
                              out.add(
                                 indent(
                                    Component.translatable("animecombat.menu.questline.rewards")
                                       .append(this.rewards(line.rewards()))
                                       .withStyle(ChatFormatting.GOLD)
                                 )
                              );
                           }
                        }

                        this.rows.add(new PlayerMenuScreen.Row(out, List.of(this.detailsButton(key))));
                        if (EXPANDED.contains(key)) {
                           for (int i = 0; i < line.steps().size(); i++) {
                              int n = i + 1;
                              reg().quest(line.steps().get(i)).ifPresent(q -> this.questRow(slot, q, Component.literal("   " + n + ". "), true));
                           }
                        }
                     }
                  }
               }
            );
      }
   }

   private static String bar(int done, int total) {
      int n = 10;
      int fill = total == 0 ? 0 : Math.round((float)(n * done) / total);
      return "█".repeat(fill) + "░".repeat(n - fill);
   }

   private static int completions(CharacterSlot slot, ContentId quest) {
      QuestProgress p = slot.quests().get(quest);
      return p == null ? 0 : p.completions();
   }

   private void questRow(CharacterSlot slot, QuestDef q, Component prefix, boolean compact) {
      QuestProgress p = slot.quests().get(q.id());
      Status status = p == null ? null : p.status();
      List<Component> lines = new ArrayList<>();
      MutableComponent title = Component.empty().append(prefix).append(Texts.text(q.display().name()).withStyle(ChatFormatting.BOLD));
      title.append(Component.literal("  ")).append(this.questStatus(status, q, p));
      lines.add(title);
      String key = "quest:" + q.id();
      boolean full = !compact || EXPANDED.contains(key);
      if (full) {
         this.description(q.display()).ifPresent(d -> lines.add(indent(d)));
      }

      if (full) {
         for (Objective o : q.objectives()) {
            int cur = p != null && status != Status.COMPLETED ? p.progress(o.key()) : 0;
            boolean done = cur >= o.count();
            lines.add(
               indent(
                  Component.literal(done ? "✔ " : "• ")
                     .append(Texts.text(o.description()))
                     .append(Component.literal(" " + cur + "/" + o.count()))
                     .withStyle(done ? ChatFormatting.GREEN : ChatFormatting.GRAY)
               )
            );
         }
      }

      if (!full && !q.objectives().isEmpty()) {
         Objective o = q.objectives().get(0);
         lines.add(
            indent(
               Component.literal("• ")
                  .append(Texts.text(o.description()))
                  .append(Component.literal(q.objectives().size() > 1 ? " (+" + (q.objectives().size() - 1) + ")" : ""))
                  .withStyle(ChatFormatting.DARK_GRAY)
            )
         );
      }

      if (full && !q.rewards().isEmpty()) {
         lines.add(indent(Component.translatable("animecombat.menu.quest.rewards").append(this.rewards(q.rewards())).withStyle(ChatFormatting.GOLD)));
      }

      List<Component> blockers = Texts.feedback(engine().quests().acceptBlockers(slot, q.id()), reg()).stream().map(c -> (Component)c).toList();
      boolean canAccept = blockers.isEmpty();
      if (full && (status == null || status == Status.COMPLETED)) {
         blockers.forEach(b -> lines.add(indent(b)));
      }

      List<PlayerMenuScreen.Btn> buttons = new ArrayList<>();
      if (compact) {
         buttons.add(this.detailsButton(key));
      }

      String id = q.id().toString();
      if (status == Status.READY) {
         buttons.add(
            new PlayerMenuScreen.Btn(
               Component.translatable("animecombat.menu.quest.claim"), () -> send(new Payloads.QuestAction(Payloads.QuestOp.CLAIM, id)), true
            )
         );
      }

      if (status == Status.ACTIVE || status == Status.READY) {
         buttons.add(
            this.confirmButton(
               "abandon:" + id,
               Component.translatable("animecombat.menu.quest.abandon"),
               () -> send(new Payloads.QuestAction(Payloads.QuestOp.ABANDON, id)),
               true
            )
         );
      } else if (status == null || q.repeatable()) {
         buttons.add(
            new PlayerMenuScreen.Btn(
               Component.translatable("animecombat.menu.quest.accept"), () -> send(new Payloads.QuestAction(Payloads.QuestOp.ACCEPT, id)), canAccept
            )
         );
      }

      this.rows.add(new PlayerMenuScreen.Row(lines, buttons));
   }

   private void milestoneSection(CharacterSlot slot) {
      List<MilestoneDef> defs = reg().milestoneDefs().stream().filter(dx -> !(dx instanceof QuestlineDef)).toList();
      if (!defs.isEmpty()) {
         this.header("animecombat.menu.section.milestones");

         for (MilestoneDef d : defs) {
            Milestone m = d.milestone();
            int count = slot.milestones().count(m);
            MutableComponent line = Component.translatable(m.kind().contentType().typeKey())
               .withStyle(ChatFormatting.DARK_GRAY)
               .append(Component.literal(": "))
               .append(Texts.text(displayOf(d)).withStyle(count > 0 ? ChatFormatting.GREEN : ChatFormatting.WHITE))
               .append(Component.literal("  "))
               .append(
                  Component.translatable(count > 0 ? "animecombat.menu.milestone.done" : "animecombat.menu.milestone.not_yet", new Object[]{count})
                     .withStyle(count > 0 ? ChatFormatting.GREEN : ChatFormatting.GRAY)
               );
            List<Component> lines = new ArrayList<>(List.of(line));
            List<UnlockTarget> opens = engine().unlockLoop().unlockedBy(m);
            if (!opens.isEmpty()) {
               MutableComponent o = Component.translatable("animecombat.menu.milestone.advances");

               for (int i = 0; i < opens.size(); i++) {
                  o.append(Component.literal(i == 0 ? " " : ", ")).append(Texts.name(reg(), opens.get(i).type(), opens.get(i).id()));
               }

               lines.add(indent(o.withStyle(ChatFormatting.LIGHT_PURPLE)));
            }

            if (!d.rewards().isEmpty()) {
               lines.add(indent(Component.translatable("animecombat.menu.quest.rewards").append(this.rewards(d.rewards())).withStyle(ChatFormatting.GOLD)));
            }

            this.rows.add(new PlayerMenuScreen.Row(lines, List.of()));
         }
      }
   }

   private static TextRef displayOf(MilestoneDef d) {
      return switch (d) {
         case QuestlineDef q -> q.display().name();
         case BossDef b -> b.display().name();
         case StructureDef st -> st.display().name();
         case CraftDef c -> c.display().name();
         default -> throw new MatchException(null, null);
      };
   }

   private void weaponsTab(CharacterSlot slot) {
      StatBlock eff = engine().stats().effective(slot);
      ItemStack held = this.minecraft.player == null ? null : this.minecraft.player.getMainHandItem();
      String f = this.filter();
      List<WeaponDef> shown = new ArrayList<>();

      for (WeaponDef w : reg().weapons()) {
         boolean unlocked = slot.isUnlocked(w.target());
         if ((!f.equals("unlocked") || unlocked) && (!f.equals("locked") || !unlocked) && matches(plain(w.display().name()), String.join(" ", w.items()))) {
            shown.add(w);
         }
      }

      if (shown.isEmpty()) {
         this.rows.add(new PlayerMenuScreen.Row(List.of(Component.translatable("animecombat.menu.none").withStyle(ChatFormatting.GRAY)), List.of()));
      }

      grouped(shown, wx -> packName(wx.id().namespace()))
         .forEach(
            (pack, list) -> {
               list.sort(Comparator.<WeaponDef, Boolean>comparing(wxx -> !slot.isUnlocked(wxx.target())).thenComparing(wxx -> plain(wxx.display().name())));
               long mine = list.stream().filter(wxx -> slot.isUnlocked(wxx.target())).count();
               Component title = Component.literal(pack)
                  .append(mine > 0L ? Component.literal("  " + mine + " unlocked").withStyle(ChatFormatting.GREEN) : Component.empty());
               if (this.group("weapon:" + pack, title, list.size(), true)) {
                  for (WeaponDef wx : list) {
                     String key = "weapon:" + wx.id();
                     boolean unlockedx = slot.isUnlocked(wx.target());
                     List<Component> lines = new ArrayList<>();
                     MutableComponent t = Texts.text(wx.display().name()).withStyle(ChatFormatting.BOLD);
                     t.append(Component.literal("  "))
                        .append(
                           (Component)(unlockedx
                              ? Component.translatable("animecombat.menu.unlocked").withStyle(ChatFormatting.GREEN)
                              : this.lockLines(slot, wx.target()).get(0))
                        );
                     if (wx.damageBonus() != 0.0) {
                        t.append(Component.literal("  "))
                           .append(
                              Component.translatable("animecombat.menu.weapon.damage", new Object[]{String.format("%+.1f", wx.damageBonus())})
                                 .withStyle(ChatFormatting.DARK_AQUA)
                           );
                     }

                     lines.add(t);
                     if (EXPANDED.contains(key)) {
                        this.description(wx.display()).ifPresent(d -> lines.add(indent(d)));
                        if (!unlockedx) {
                           this.lockLines(slot, wx.target()).stream().skip(1L).forEach(l -> lines.add(indent(l)));
                        }

                        lines.add(indent(this.requirementLine(wx.requirements(), eff)));
                        lines.add(
                           indent(
                              Component.translatable("animecombat.menu.weapon.items", new Object[]{String.join(", ", wx.items())})
                                 .withStyle(ChatFormatting.DARK_GRAY)
                           )
                        );
                        List<Synergy> active = combat().gate().activeSynergies(slot, wx.id());

                        for (Synergy sy : wx.synergies()) {
                           boolean on = active.contains(sy);
                           MutableComponent line = Component.literal(on ? "★ " : "☆ ")
                              .append(
                                 Component.translatable(
                                    "animecombat.menu.weapon.synergy",
                                    new Object[]{Texts.name(reg(), sy.with().type(), sy.with().id()), pct(sy.damageMultiplier() - 1.0)}
                                 )
                              );
                           if (!sy.statBonus().isEmpty()) {
                              line.append(Component.literal(" ")).append(this.modifiers(sy.statBonus()));
                           }

                           lines.add(indent(line.withStyle(on ? ChatFormatting.GOLD : ChatFormatting.GRAY)));
                        }
                     }

                     this.rows.add(new PlayerMenuScreen.Row(lines, List.of(this.detailsButton(key))));
                  }
               }
            }
         );
      if (held != null && !held.isEmpty()) {
         this.rows
            .add(
               new PlayerMenuScreen.Row(
                  List.of(Component.translatable("animecombat.menu.weapon.held", new Object[]{held.getHoverName()}).withStyle(ChatFormatting.DARK_GRAY)),
                  List.of()
               )
            );
      }
   }

   private List<Component> entryLines(CharacterSlot slot, Lockable entry, StatRequirements req, StatBlock eff, boolean equipped) {
      List<Component> lines = new ArrayList<>();
      MutableComponent title = Texts.text(entry.display().name()).withStyle(ChatFormatting.BOLD);
      if (equipped) {
         title.append(Component.literal(" ").append(Component.translatable("animecombat.menu.equipped")).withStyle(ChatFormatting.GREEN));
      }

      lines.add(title);
      this.description(entry.display()).ifPresent(d -> lines.add(indent(d)));
      this.lockLines(slot, entry.target()).forEach(l -> lines.add(indent(l)));
      lines.add(indent(this.requirementLine(req, eff)));
      return lines;
   }

   private List<Component> lockLines(CharacterSlot slot, UnlockTarget target) {
      LockStatus ls = engine().unlocks().lockStatus(slot, target);
      List<Component> out = new ArrayList<>();
      if (ls.unlocked()) {
         out.add(Component.translatable("animecombat.menu.unlocked").withStyle(ChatFormatting.GREEN));
         return out;
      } else {
         if (ls.stages().isEmpty()) {
            out.add(Component.translatable("animecombat.menu.locked").withStyle(ChatFormatting.RED));
         } else {
            out.add(Component.translatable("animecombat.menu.lock_stage", new Object[]{ls.stagesDone(), ls.stages().size()}).withStyle(ChatFormatting.RED));
            int cur = ls.currentStage();

            for (int i = 0; i < ls.stages().size(); i++) {
               StageStatus st = ls.stages().get(i);
               Milestone m = st.stage().milestone();
               String mark = st.done() ? "✔ " : (i == cur ? "▶ " : "• ");
               ChatFormatting color = st.done() ? ChatFormatting.GREEN : (i == cur ? ChatFormatting.YELLOW : ChatFormatting.DARK_GRAY);
               MutableComponent line = Component.literal(mark)
                  .append(Component.translatable(m.kind().contentType().typeKey()))
                  .append(": ")
                  .append(Texts.name(reg(), m.kind().contentType(), m.id()))
                  .append(Component.literal(" " + st.progress() + "/" + st.stage().count()));
               out.add(indent(line.withStyle(color)));
               if (i == cur && st.stage().hint() != null) {
                  out.add(indent(indent(Texts.text(st.stage().hint()).withStyle(new ChatFormatting[]{ChatFormatting.ITALIC, ChatFormatting.GRAY}))));
               }
            }
         }

         for (Feedback f : ls.hints()) {
            if (!f.key().equals("animecombat.feedback.unlock.path_stage")
               && !f.key().equals("animecombat.feedback.locked.hint_text")
               && (ls.stages().isEmpty() || !f.key().equals("animecombat.feedback.locked.no_source"))) {
               out.add(Texts.feedback(f, reg()).withStyle(ChatFormatting.DARK_PURPLE));
            }
         }

         return out;
      }
   }

   private MutableComponent costLine(String key, ResourceCosts costs) {
      MutableComponent c = Component.translatable(key).withStyle(ChatFormatting.GRAY);
      if (costs.isEmpty()) {
         return c.append(Component.literal(" ")).append(Component.translatable("animecombat.menu.free"));
      } else {
         boolean first = true;

         for (Entry<ContentId, Double> e : costs.amounts().entrySet()) {
            int color = reg().resource(e.getKey()).map(r -> r.color() & 16777215).orElse(16777215);
            boolean canPay = ClientState.bar(e.getKey()).map(b -> b.current() + 1.0E-6 >= e.getValue()).orElse(true);
            c.append(Component.literal(first ? " " : ", "));
            MutableComponent part = Component.literal(String.format("%.0f ", e.getValue()))
               .append(Texts.name(reg(), ContentType.RESOURCE, e.getKey()))
               .withColor(color);
            if (!canPay) {
               part.append(Component.literal(" ✗").withStyle(ChatFormatting.RED));
            }

            c.append(part);
            first = false;
         }

         return c;
      }
   }

   private Component requirementLine(StatRequirements req, StatBlock eff) {
      if (req.isEmpty()) {
         return Component.translatable("animecombat.menu.no_requirements").withStyle(ChatFormatting.DARK_GRAY);
      } else {
         MutableComponent c = Component.translatable("animecombat.menu.requires").withStyle(ChatFormatting.GRAY);
         boolean first = true;

         for (Entry<ContentId, Integer> e : req.minimums().entrySet()) {
            int have = eff.get(e.getKey());
            boolean ok = have >= e.getValue();
            c.append(Component.literal(first ? " " : ", "));
            MutableComponent part = Texts.name(reg(), ContentType.STAT, e.getKey()).append(" " + e.getValue());
            if (!ok) {
               part.append(Component.translatable("animecombat.menu.you_have", new Object[]{have}));
            }

            c.append(part.withStyle(ok ? ChatFormatting.GREEN : ChatFormatting.RED));
            first = false;
         }

         return c;
      }
   }

   private MutableComponent modifiers(List<StatModifier> mods) {
      MutableComponent c = Component.empty();
      boolean first = true;

      for (StatModifier m : mods) {
         if (!first) {
            c.append(", ");
         }

         String amount = m.operation() == Operation.ADD ? String.format("%+.0f", m.amount()) : String.format("%+.0f%%", m.amount() * 100.0);
         c.append(Texts.name(reg(), ContentType.STAT, m.stat()).append(" " + amount));
         first = false;
      }

      return c;
   }

   private Component questStatus(Status status, QuestDef q, QuestProgress p) {
      if (status == null) {
         return Component.translatable("animecombat.menu.quest.available").withStyle(ChatFormatting.GRAY);
      } else {
         return switch (status) {
            case ACTIVE -> Component.translatable("animecombat.menu.quest.active").withStyle(ChatFormatting.YELLOW);
            case READY -> Component.translatable("animecombat.menu.quest.ready").withStyle(ChatFormatting.GREEN);
            case COMPLETED -> Component.translatable(
                  q.repeatable() ? "animecombat.menu.quest.completed_times" : "animecombat.menu.quest.completed", new Object[]{p.completions()}
               )
               .withStyle(ChatFormatting.DARK_GREEN);
         };
      }
   }

   private MutableComponent rewards(List<Reward> rewards) {
      MutableComponent c = Component.empty();
      boolean first = true;

      for (Reward r : rewards) {
         Component part = switch (r) {
            case StatPoints sp -> Component.translatable("animecombat.menu.reward.points", new Object[]{sp.amount()});
            case BaseStat bs -> Texts.name(reg(), ContentType.STAT, bs.stat()).append(" +" + bs.amount());
            case GrantBuff gb -> Texts.name(reg(), ContentType.BUFF, gb.buff());
            case GrantCatalyst gc -> Texts.name(reg(), ContentType.CATALYST, gc.catalyst()).append(gc.count() > 1 ? " ×" + gc.count() : "");
            case Unlock u -> Component.translatable("animecombat.menu.reward.unlock", new Object[]{Texts.name(reg(), u.target().type(), u.target().id())});
            case RestoreResource rr -> Texts.name(reg(), ContentType.RESOURCE, rr.resource()).append(String.format(" +%.0f", rr.amount()));
            case Custom cu -> Component.literal(cu.type().toString());
            default -> throw new MatchException(null, null);
         };
         c.append(Component.literal(first ? " " : ", ")).append(part);
         first = false;
      }

      return c;
   }

   private Optional<Component> description(Display d) {
      TextRef t = d.description();
      return t != null && (t.isLiteral() || Language.getInstance().has(t.key()))
         ? Optional.of(Texts.text(t).withStyle(new ChatFormatting[]{ChatFormatting.ITALIC, ChatFormatting.GRAY}))
         : Optional.empty();
   }

   private void header(String key) {
      this.rows
         .add(
            new PlayerMenuScreen.Row(
               List.of(Component.translatable(key).withStyle(new ChatFormatting[]{ChatFormatting.GOLD, ChatFormatting.UNDERLINE})), List.of()
            )
         );
   }

   private PlayerMenuScreen.Btn confirmButton(String key, Component label, Runnable action, boolean active) {
      boolean armed = key.equals(this.confirmKey);
      return new PlayerMenuScreen.Btn((Component)(armed ? Component.translatable("animecombat.menu.confirm").withStyle(ChatFormatting.RED) : label), () -> {
         if (armed) {
            this.confirmKey = null;
            action.run();
         } else {
            this.confirmKey = key;
            this.rebuildWidgets();
         }
      }, active);
   }

   private static Component indent(Component c) {
      return Component.literal("   ").append(c);
   }

   private static String pct(double v) {
      return String.format("%.0f%%", v * 100.0);
   }

   private static ProgressionEngine engine() {
      return ClientState.progression();
   }

   private static CombatEngine combat() {
      return ClientState.engine();
   }

   private static ContentRegistry reg() {
      return ClientState.registry();
   }

   private static void send(CustomPacketPayload p) {
      ClientNetworking.send(p);
   }

   private record Btn(Component label, Runnable action, boolean active) {
   }

   private record Row(List<Component> lines, List<PlayerMenuScreen.Btn> buttons) {
      int height(int lineH) {
         return Math.max(this.lines.size() * lineH, this.buttons.isEmpty() ? 0 : 18) + 6;
      }
   }

   public static enum Tab {
      SLOTS("slots"),
      POWERS("powers"),
      STATS("stats"),
      QUESTS("quests"),
      WEAPONS("weapons"),
      RACES("races");

      final String key;

      private Tab(String key) {
         this.key = key;
      }
   }
}
