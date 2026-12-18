package dev.animecombat.core.id;

import java.util.Comparator;
import java.util.Objects;
import java.util.Optional;
import java.util.regex.Pattern;

public record ContentId(String namespace, String path) implements Comparable<ContentId> {
   public static final String DEFAULT_NAMESPACE = "animecombat";
   private static final Pattern NAMESPACE = Pattern.compile("[a-z0-9_.-]+");
   private static final Pattern PATH = Pattern.compile("[a-z0-9_./-]+");
   private static final Comparator<ContentId> ORDER = Comparator.comparing(ContentId::namespace).thenComparing(ContentId::path);

   public ContentId(String namespace, String path) {
      Objects.requireNonNull(namespace, "namespace");
      Objects.requireNonNull(path, "path");
      if (!NAMESPACE.matcher(namespace).matches()) {
         throw new IllegalArgumentException("Invalid namespace '" + namespace + "'");
      } else if (!PATH.matcher(path).matches()) {
         throw new IllegalArgumentException("Invalid path '" + path + "'");
      } else {
         this.namespace = namespace;
         this.path = path;
      }
   }

   public static ContentId of(String namespace, String path) {
      return new ContentId(namespace, path);
   }

   public static ContentId parse(String text) {
      return parse(text, "animecombat");
   }

   public static ContentId parse(String text, String defaultNamespace) {
      Objects.requireNonNull(text, "text");
      int colon = text.indexOf(58);
      return colon < 0 ? new ContentId(defaultNamespace, text) : new ContentId(text.substring(0, colon), text.substring(colon + 1));
   }

   public static Optional<ContentId> tryParse(String text) {
      try {
         return Optional.of(parse(text));
      } catch (NullPointerException | IllegalArgumentException var2) {
         return Optional.empty();
      }
   }

   public ContentId child(String subPath) {
      return new ContentId(this.namespace, this.path + "/" + subPath);
   }

   public String toKeySuffix() {
      return this.namespace + "." + this.path.replace('/', '.');
   }

   public int compareTo(ContentId o) {
      return ORDER.compare(this, o);
   }

   @Override
   public String toString() {
      return this.namespace + ":" + this.path;
   }
}
