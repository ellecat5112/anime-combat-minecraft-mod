package dev.animecombat.bridge;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.text.Display;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.core.text.TextRef;
import dev.animecombat.core.text.Feedback.Severity;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

public final class Texts {
   private static final ContentType[] LOOKUP_ORDER = new ContentType[]{
      ContentType.STAT,
      ContentType.RESOURCE,
      ContentType.POWER,
      ContentType.ABILITY,
      ContentType.MODE,
      ContentType.FIGHTING_STYLE,
      ContentType.WEAPON,
      ContentType.CATALYST,
      ContentType.QUEST,
      ContentType.QUESTLINE,
      ContentType.BOSS,
      ContentType.STRUCTURE,
      ContentType.CRAFT,
      ContentType.BUFF
   };

   private Texts() {
   }

   public static MutableComponent feedback(Feedback fb, ContentRegistry reg) {
      Object[] args = new Object[fb.args().size()];
      ContentType typeHint = null;

      for (int i = 0; i < args.length; i++) {
         Object a = fb.args().get(i);
         switch (a) {
            case ContentType t:
               typeHint = t;
               args[i] = Component.translatable(t.typeKey());
               break;
            case ContentId id:
               args[i] = name(reg, typeHint, id);
               break;
            case TextRef tx:
               args[i] = text(tx);
               break;
            case Number n:
               args[i] = n;
               break;
            case Component c:
               args[i] = c;
               break;
            default:
               args[i] = String.valueOf(a);
         }
      }

      return Component.translatable(fb.key(), args).withStyle(color(fb.severity()));
   }

   public static List<MutableComponent> feedback(List<Feedback> fb, ContentRegistry reg) {
      return fb.stream().map(f -> feedback(f, reg)).toList();
   }

   public static MutableComponent text(TextRef t) {
      return t.isLiteral() ? Component.literal(t.literal()) : Component.translatable(t.key());
   }

   public static MutableComponent name(ContentRegistry reg, ContentType typeHint, ContentId id) {
      if (typeHint != null) {
         Optional<Display> d = display(reg, typeHint, id);
         if (d.isPresent()) {
            return text(d.get().name());
         }
      }

      for (ContentType t : LOOKUP_ORDER) {
         Optional<Display> d = display(reg, t, id);
         if (d.isPresent()) {
            return text(d.get().name());
         }
      }

      return Component.literal(id.toString());
   }

   public static Optional<Display> display(ContentRegistry reg, ContentType type, ContentId id) {
      return switch (type) {
         case STAT -> reg.stat(id).map(s -> s.display());
         case POWER -> reg.power(id).map(p -> p.display());
         case ABILITY -> reg.ability(id).map(a -> a.display());
         case FIGHTING_STYLE -> reg.style(id).map(s -> s.display());
         case WEAPON -> reg.weapon(id).map(w -> w.display());
         case CATALYST -> reg.catalyst(id).map(c -> c.display());
         case QUEST -> reg.quest(id).map(q -> q.display());
         case BUFF -> reg.buff(id).map(b -> b.display());
         case RESOURCE -> reg.resource(id).map(r -> r.display());
         case MODE -> reg.mode(id).map(m -> m.display());
         case QUESTLINE -> reg.questline(id).map(q -> q.display());
         case BOSS -> reg.boss(id).map(b -> b.display());
         case STRUCTURE -> reg.structure(id).map(x -> x.display());
         case CRAFT -> reg.craft(id).map(x -> x.display());
         case BALANCE -> Optional.empty();
         case RACE -> reg.race(id).map(x -> x.display());
      };
   }

   public static ChatFormatting color(Severity s) {
      return switch (s) {
         case INFO -> ChatFormatting.GRAY;
         case SUCCESS -> ChatFormatting.GREEN;
         case WARNING -> ChatFormatting.GOLD;
         case ERROR -> ChatFormatting.RED;
      };
   }
}
