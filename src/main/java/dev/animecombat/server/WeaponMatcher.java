package dev.animecombat.server;

import dev.animecombat.core.content.WeaponDef;
import dev.animecombat.core.registry.ContentRegistry;
import java.util.Optional;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

public final class WeaponMatcher {
   private WeaponMatcher() {
   }

   public static Optional<WeaponDef> match(ContentRegistry reg, ItemStack stack) {
      if (stack.isEmpty()) {
         return Optional.empty();
      } else {
         Holder<Item> holder = stack.typeHolder();

         for (WeaponDef w : reg.weapons()) {
            for (String m : w.items()) {
               if (matches(holder, m)) {
                  return Optional.of(w);
               }
            }
         }

         return Optional.empty();
      }
   }

   static boolean matches(Holder<Item> holder, String matcher) {
      if (matcher.startsWith("#")) {
         Identifier tag = Identifier.tryParse(matcher.substring(1));
         return tag != null && holder.is(TagKey.create(Registries.ITEM, tag));
      } else {
         Identifier id = Identifier.tryParse(matcher);
         return id != null && holder.is(id);
      }
   }
}
