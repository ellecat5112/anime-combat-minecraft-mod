package dev.animecombat.item;

import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.Ids;
import dev.animecombat.core.id.ContentId;
import java.util.function.Function;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Item.Properties;

public final class ModItems {
   public static final DataComponentType<Identifier> CATALYST = (DataComponentType<Identifier>)Registry.register(
      BuiltInRegistries.DATA_COMPONENT_TYPE,
      AnimeCombat.id("catalyst"),
      DataComponentType.<Identifier>builder().persistent(Identifier.CODEC).networkSynchronized(Identifier.STREAM_CODEC).build()
   );
   public static final Item UNLOCK_CATALYST = register("unlock_catalyst", UnlockCatalystItem::new, new Properties().stacksTo(16));

   private ModItems() {
   }

   public static void init() {
   }

   public static ItemStack catalystStack(ContentId catalyst, int count) {
      ItemStack stack = new ItemStack(UNLOCK_CATALYST, count);
      stack.set(CATALYST, Ids.toMc(catalyst));
      return stack;
   }

   private static Item register(String path, Function<Properties, Item> factory, Properties props) {
      ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, AnimeCombat.id(path));
      return (Item)Registry.register(BuiltInRegistries.ITEM, key, factory.apply(props.setId(key)));
   }
}
