package dev.animecombat.naruto;

import java.util.Locale;

public record ToolSpec(String id, ToolSpec.Archetype archetype, int tier, String element, boolean canon) {
   public double tierMultiplier() {
      return switch (this.tier) {
         case 2 -> 1.35;
         case 3 -> 1.75;
         default -> 1.0;
      };
   }

   public int durability() {
      return switch (this.tier) {
         case 2 -> 900;
         case 3 -> 2400;
         default -> 300;
      };
   }

   public boolean stackable() {
      return this.archetype == ToolSpec.Archetype.KUNAI
         || this.archetype == ToolSpec.Archetype.SHURIKEN
         || this.archetype == ToolSpec.Archetype.SENBON
         || this.archetype == ToolSpec.Archetype.EXPLOSIVE
         || this.archetype == ToolSpec.Archetype.PILL;
   }

   public static enum Archetype {
      KATANA(ToolSpec.Kind.MELEE, 5.0, -2.2, 0.0, 0.0),
      DAGGER(ToolSpec.Kind.MELEE, 3.5, -1.6, 0.0, 0.0),
      GREATSWORD(ToolSpec.Kind.MELEE, 8.0, -3.0, 0.5, 0.0),
      AXE(ToolSpec.Kind.MELEE, 7.5, -3.0, 0.0, 0.0),
      HAMMER(ToolSpec.Kind.MELEE, 8.0, -3.2, 0.0, 0.0),
      STAFF(ToolSpec.Kind.MELEE, 4.0, -2.0, 1.0, 0.0),
      SPEAR(ToolSpec.Kind.MELEE, 5.5, -2.6, 1.5, 0.0),
      SCYTHE(ToolSpec.Kind.MELEE, 6.5, -2.8, 1.0, 0.0),
      FAN(ToolSpec.Kind.MELEE, 4.0, -2.0, 0.0, 0.0),
      CLAWS(ToolSpec.Kind.MELEE, 4.0, -1.2, 0.0, 0.0),
      CHAIN(ToolSpec.Kind.MELEE, 4.5, -2.4, 2.5, 0.0),
      KUNAI(ToolSpec.Kind.THROWN, 3.0, -1.6, 0.0, 5.0),
      SHURIKEN(ToolSpec.Kind.THROWN, 0.5, -1.0, 0.0, 4.0),
      SENBON(ToolSpec.Kind.THROWN, 0.5, -1.0, 0.0, 3.0),
      FUMA(ToolSpec.Kind.THROWN, 4.0, -2.6, 0.0, 9.0),
      EXPLOSIVE(ToolSpec.Kind.THROWN, 0.0, 0.0, 0.0, 2.0),
      BOW(ToolSpec.Kind.BOW, 0.0, 0.0, 0.0, 3.0),
      GUN(ToolSpec.Kind.GUN, 0.0, 0.0, 0.0, 7.0),
      PILL(ToolSpec.Kind.PILL, 0.0, 0.0, 0.0, 0.0);

      public final ToolSpec.Kind kind;
      public final double damage;
      public final double speed;
      public final double reach;
      public final double thrown;

      private Archetype(ToolSpec.Kind kind, double damage, double speed, double reach, double thrown) {
         this.kind = kind;
         this.damage = damage;
         this.speed = speed;
         this.reach = reach;
         this.thrown = thrown;
      }

      public static ToolSpec.Archetype parse(String s) {
         return valueOf(s.toUpperCase(Locale.ROOT));
      }

      public String key() {
         return this.name().toLowerCase(Locale.ROOT);
      }
   }

   public static enum Kind {
      MELEE,
      THROWN,
      BOW,
      GUN,
      PILL;
   }
}
