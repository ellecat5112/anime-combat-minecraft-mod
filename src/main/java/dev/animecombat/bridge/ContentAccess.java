package dev.animecombat.bridge;

import dev.animecombat.core.registry.ContentRegistry;

public final class ContentAccess {
   private static volatile ContentRegistry current = ContentRegistry.EMPTY;

   private ContentAccess() {
   }

   public static ContentRegistry get() {
      return current;
   }

   public static void set(ContentRegistry registry) {
      current = registry;
   }
}
