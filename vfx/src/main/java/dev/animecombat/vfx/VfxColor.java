package dev.animecombat.vfx;

import java.util.Map;

/** Colour helpers for the emitter, plus a glow colour for every vanilla particle the packs use. */
public final class VfxColor {
   public static final int WHITE = 0xFFFFFFFF;
   private static final Map<String, Integer> PARTICLE_GLOW = Map.ofEntries(
      Map.entry("flame", 0xFFFF8A2A),
      Map.entry("small_flame", 0xFFFF9A3A),
      Map.entry("lava", 0xFFFF6A1A),
      Map.entry("dripping_lava", 0xFFFF6A1A),
      Map.entry("falling_lava", 0xFFFF6A1A),
      Map.entry("copper_fire_flame", 0xFF4AFFB0),
      Map.entry("soul_fire_flame", 0xFF4FE3FF),
      Map.entry("soul", 0xFF6FD8FF),
      Map.entry("electric_spark", 0xFF9FE8FF),
      Map.entry("wax_off", 0xFFE0F4FF),
      Map.entry("wax_on", 0xFFFFC040),
      Map.entry("scrape", 0xFF7FE0FF),
      Map.entry("enchant", 0xFFB070FF),
      Map.entry("portal", 0xFFA040FF),
      Map.entry("reverse_portal", 0xFFC060FF),
      Map.entry("end_rod", 0xFFF4F0FF),
      Map.entry("crit", 0xFFFFF0B0),
      Map.entry("enchanted_hit", 0xFF8FD0FF),
      Map.entry("sweep_attack", 0xFFF8F8FF),
      Map.entry("cloud", 0xFFE0E0E8),
      Map.entry("poof", 0xFFE0E0E8),
      Map.entry("white_smoke", 0xFFF0F0F0),
      Map.entry("smoke", 0xFF8A8A90),
      Map.entry("large_smoke", 0xFF6A6A70),
      Map.entry("campfire_cosy_smoke", 0xFFB0B0B0),
      Map.entry("campfire_signal_smoke", 0xFFB0B0B0),
      Map.entry("snowflake", 0xFFCFF4FF),
      Map.entry("item_snowball", 0xFFCFF4FF),
      Map.entry("dragon_breath", 0xFFE040FF),
      Map.entry("witch", 0xFFB050D0),
      Map.entry("effect", 0xFFE0D0FF),
      Map.entry("instant_effect", 0xFFFFFFFF),
      Map.entry("glow", 0xFF60FFD0),
      Map.entry("sculk_soul", 0xFF30D8E8),
      Map.entry("sculk_charge_pop", 0xFF30D8E8),
      Map.entry("heart", 0xFFFF4060),
      Map.entry("damage_indicator", 0xFFFF2030),
      Map.entry("angry_villager", 0xFFFF3020),
      Map.entry("totem_of_undying", 0xFFFFE050),
      Map.entry("bubble", 0xFF70C0FF),
      Map.entry("bubble_pop", 0xFF70C0FF),
      Map.entry("splash", 0xFF60B0FF),
      Map.entry("underwater", 0xFF60B0FF),
      Map.entry("dripping_water", 0xFF60B0FF),
      Map.entry("falling_water", 0xFF60B0FF),
      Map.entry("rain", 0xFF60B0FF),
      Map.entry("dolphin", 0xFF60B0FF),
      Map.entry("nautilus", 0xFF80E0FF),
      Map.entry("happy_villager", 0xFF70FF70),
      Map.entry("composter", 0xFF90E060),
      Map.entry("spore_blossom_air", 0xFF90FF90),
      Map.entry("cherry_leaves", 0xFFFFB0D0),
      Map.entry("pale_oak_leaves", 0xFFE8E8E0),
      Map.entry("ash", 0xFF707070),
      Map.entry("white_ash", 0xFFD0D0D0),
      Map.entry("crimson_spore", 0xFFFF4040),
      Map.entry("warped_spore", 0xFF30E0C0),
      Map.entry("squid_ink", 0xFF302848),
      Map.entry("glow_squid_ink", 0xFF40FFE0),
      Map.entry("sonic_boom", 0xFF40E0FF),
      Map.entry("explosion", 0xFFFFC060),
      Map.entry("explosion_emitter", 0xFFFFC060),
      Map.entry("flash", 0xFFFFFFFF),
      Map.entry("firework", 0xFFFFF0C0),
      Map.entry("note", 0xFFFF70C0),
      Map.entry("shriek", 0xFF40D0E0),
      Map.entry("gust", 0xFFE8F4FF),
      Map.entry("small_gust", 0xFFE8F4FF),
      Map.entry("trial_omen", 0xFF40C0FF),
      Map.entry("raid_omen", 0xFFE04040),
      Map.entry("ominous_spawning", 0xFF40C0FF),
      Map.entry("vault_connection", 0xFFFFA040),
      Map.entry("firefly", 0xFFFFF060),
      Map.entry("dust_plume", 0xFFC8B090),
      Map.entry("mycelium", 0xFFA080A0),
      Map.entry("spit", 0xFFE0E0D0),
      Map.entry("sneeze", 0xFF90E070),
      Map.entry("item_slime", 0xFF70E070),
      Map.entry("infested", 0xFFA0A0A0),
      Map.entry("noxious_gas", 0xFF90C040),
      Map.entry("noxious_gas_cloud", 0xFF90C040),
      Map.entry("sulfur_bubbles", 0xFFE0E040),
      Map.entry("trail", 0xFFFFFFFF)
   );

   private VfxColor() {
   }

   /** The glow colour that goes with a vanilla particle id ("minecraft:flame" or "flame"). */
   public static int ofParticle(String particle) {
      if (particle == null) {
         return WHITE;
      } else {
         int colon = particle.indexOf(58);
         String path = colon >= 0 ? particle.substring(colon + 1) : particle;
         return PARTICLE_GLOW.getOrDefault(path, WHITE);
      }
   }

   /** Whether this vanilla particle reads as smoke or dust rather than light. */
   public static boolean isSmoky(String particle) {
      if (particle == null) {
         return false;
      } else {
         return particle.endsWith("smoke") || particle.endsWith("cloud") || particle.endsWith("poof") || particle.endsWith("ash") || particle.endsWith("squid_ink");
      }
   }

   public static int or(int color, String particle) {
      return color != 0 ? color : ofParticle(particle);
   }

   public static int lerp(int a, int b, double t) {
      t = Math.max(0.0, Math.min(1.0, t));
      int r = (int)Math.round((a >> 16 & 0xFF) + ((b >> 16 & 0xFF) - (a >> 16 & 0xFF)) * t);
      int g = (int)Math.round((a >> 8 & 0xFF) + ((b >> 8 & 0xFF) - (a >> 8 & 0xFF)) * t);
      int bl = (int)Math.round((a & 0xFF) + ((b & 0xFF) - (a & 0xFF)) * t);
      return 0xFF000000 | r << 16 | g << 8 | bl;
   }

   /** Push a colour toward white: the white-hot centre of an energy effect. */
   public static int hot(int color, double t) {
      return lerp(color, WHITE, t);
   }

   /** Darken a colour toward black. */
   public static int shade(int color, double t) {
      return lerp(color, 0xFF000000, t);
   }

   /** Desaturate toward grey of equal brightness: used for dust and smoke tinted by an effect. */
   public static int dust(int color, double t) {
      int r = color >> 16 & 0xFF;
      int g = color >> 8 & 0xFF;
      int b = color & 0xFF;
      int grey = (r * 3 + g * 6 + b) / 10;
      grey = Math.max(70, Math.min(170, grey));
      return lerp(color, 0xFF000000 | grey << 16 | grey << 8 | grey, t);
   }
}
