package dev.animecombat.client.vfx;

import dev.animecombat.client.ClientState;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.vfx.VfxCue;
import dev.animecombat.vfx.VfxDef;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Optional;
import java.util.Map.Entry;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;

public final class ModeAuras {
   private static final Map<Integer, ModeAuras.Attached> AURAS = new HashMap<>();

   private ModeAuras() {
   }

   public static void set(int entityId, String power, int stage) {
      if (stage <= 0) {
         AURAS.remove(entityId);
      } else {
         ContentId.tryParse(power).ifPresent(p -> AURAS.put(entityId, new ModeAuras.Attached(p, stage, entityId)));
      }
   }

   public static Optional<ModeStageDef> stageOf(int entityId) {
      ModeAuras.Attached a = AURAS.get(entityId);
      return a == null ? Optional.empty() : ClientState.registry().power(a.power).flatMap(p -> p.modeStage(a.stage));
   }

   public static String lookKey(int entityId) {
      ModeAuras.Attached a = AURAS.get(entityId);
      return a == null ? null : a.power + "#" + a.stage;
   }

   static void tick(Minecraft mc) {
      if (mc.level != null) {
         Iterator<Entry<Integer, ModeAuras.Attached>> it = AURAS.entrySet().iterator();

         while (it.hasNext()) {
            Entry<Integer, ModeAuras.Attached> e = it.next();
            Entity entity = mc.level.getEntity(e.getKey());
            if (entity != null) {
               if (!entity.isAlive()) {
                  it.remove();
               } else {
                  ModeAuras.Attached a = e.getValue();
                  if (--a.countdown <= 0) {
                     Optional<ContentId> vfx = stageOf(e.getKey()).map(ModeStageDef::auraVfx);
                     Optional<VfxDef> def = vfx.flatMap(VfxRegistry::get);
                     if (def.isEmpty()) {
                        a.countdown = 20;
                     } else {
                        a.countdown = def.get().loop() ? def.get().totalTicks() : Integer.MAX_VALUE;
                        VfxDispatcher.play(
                           new VfxCue(vfx.get(), entity.getX(), entity.getY(), entity.getZ(), 0.0, 0.0, 1.0, entity.getId(), -1, a.seed++, 1.0F)
                        );
                     }
                  }
               }
            }
         }
      }
   }

   public static void clear() {
      AURAS.clear();
   }

   private static final class Attached {
      final ContentId power;
      final int stage;
      int countdown;
      long seed;

      Attached(ContentId power, int stage, int entityId) {
         this.power = power;
         this.stage = stage;
         this.seed = entityId * 31L + stage;
      }
   }
}
