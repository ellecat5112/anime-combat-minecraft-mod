package dev.animecombat.bridge;

import dev.animecombat.core.id.ContentId;
import net.minecraft.resources.Identifier;

public final class Ids {
   private Ids() {
   }

   public static Identifier toMc(ContentId id) {
      return Identifier.fromNamespaceAndPath(id.namespace(), id.path());
   }

   public static ContentId toCore(Identifier id) {
      return ContentId.of(id.getNamespace(), id.getPath());
   }
}
