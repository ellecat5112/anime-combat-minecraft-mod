package dev.animecombat.core.text;

import java.util.Objects;

public record TextRef(String key, String literal) {
   public TextRef(String key, String literal) {
      if (key == null == (literal == null)) {
         throw new IllegalArgumentException("Exactly one of key or literal must be set");
      } else {
         this.key = key;
         this.literal = literal;
      }
   }

   public static TextRef key(String key) {
      return new TextRef(Objects.requireNonNull(key), null);
   }

   public static TextRef literal(String literal) {
      return new TextRef(null, Objects.requireNonNull(literal));
   }

   public boolean isLiteral() {
      return this.literal != null;
   }

   @Override
   public String toString() {
      return this.isLiteral() ? "\"" + this.literal + "\"" : "{" + this.key + "}";
   }
}
