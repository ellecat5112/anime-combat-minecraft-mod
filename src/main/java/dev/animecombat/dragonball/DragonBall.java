package dev.animecombat.dragonball;

import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Rarity;

/** Item kinds of the Dragon Ball pack (animecombat/dragonball.json): healing food and wish-granting Dragon Balls. */
public final class DragonBall {
   public static final String NS = "dragonball";

   private DragonBall() {
   }

   /** Creates an item of a Dragon Ball kind, or null if the kind is not one of this pack's. */
   public static Item create(String kind, JsonObject o, Properties props) {
      Rarity rarity = o.has("rarity") ? Rarity.valueOf(o.get("rarity").getAsString().toUpperCase(Locale.ROOT)) : Rarity.RARE;
      return switch (kind) {
         case "senzu" -> {
            List<String> effects = new ArrayList<>();
            if (o.has("effects")) {
               o.getAsJsonArray("effects").forEach(e -> effects.add(e.getAsString()));
            }
            yield new SenzuItem(props.stacksTo(16).rarity(rarity), o.has("heal") ? o.get("heal").getAsFloat() : 1.0F,
               o.has("restore") ? o.get("restore").getAsDouble() : 1000.0, effects);
         }
         case "dragon_ball" -> new DragonBallItem(props.stacksTo(1).rarity(rarity).fireResistant(), o.get("set").getAsString(),
            o.get("star").getAsInt(), o.get("count").getAsInt(), o.get("dragon").getAsString(), o.has("points") ? o.get("points").getAsInt() : 10);
         default -> null;
      };
   }

   static List<MobEffectInstance> effects(List<String> specs, int duration) {
      List<MobEffectInstance> out = new ArrayList<>();
      for (String s : specs) {
         String[] p = s.split(":");
         if (p.length < 2) {
            continue;
         }
         Identifier id = Identifier.tryParse(p[0] + ":" + p[1]);
         int amp = p.length > 2 ? Integer.parseInt(p[2]) : 0;
         if (id == null) {
            continue;
         }
         BuiltInRegistries.MOB_EFFECT.get(id).ifPresent(h -> out.add(new MobEffectInstance((Holder<MobEffect>)h, duration, amp)));
      }
      return out;
   }
}
