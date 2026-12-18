package dev.animecombat.client.vfx;

import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.Ids;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.vfx.VfxDef;
import dev.animecombat.vfx.VfxParser;
import java.io.Reader;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Map.Entry;
import net.minecraft.resources.FileToIdConverter;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

public final class VfxRegistry extends SimplePreparableReloadListener<Map<ContentId, VfxDef>> {
   private static final FileToIdConverter FILES = FileToIdConverter.json("animecombat_vfx");
   private static volatile Map<ContentId, VfxDef> defs = Map.of();

   public static Optional<VfxDef> get(ContentId id) {
      return Optional.ofNullable(defs.get(id));
   }

   protected Map<ContentId, VfxDef> prepare(ResourceManager manager, ProfilerFiller profiler) {
      Map<ContentId, VfxDef> out = new HashMap<>();

      for (Entry<Identifier, Resource> e : FILES.listMatchingResources(manager).entrySet()) {
         ContentId id = Ids.toCore(FILES.fileToId(e.getKey()));

         try (Reader r = e.getValue().openAsReader()) {
            out.put(id, VfxParser.parse(id, JsonParser.parseReader(r).getAsJsonObject()));
         } catch (Exception var12) {
            AnimeCombat.LOGGER.error("Invalid VFX {}: {}", id, var12.getMessage());
         }
      }

      return out;
   }

   protected void apply(Map<ContentId, VfxDef> loaded, ResourceManager manager, ProfilerFiller profiler) {
      defs = Map.copyOf(loaded);
      AnimeCombat.LOGGER.info("Loaded {} VFX definitions", loaded.size());
   }
}
