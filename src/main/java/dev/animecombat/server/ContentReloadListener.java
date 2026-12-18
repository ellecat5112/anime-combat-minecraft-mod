package dev.animecombat.server;

import com.google.gson.JsonElement;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.bridge.Ids;
import dev.animecombat.core.data.ContentLoader;
import dev.animecombat.core.data.ContentLoader.RawContent;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.registry.ValidationIssue;
import dev.animecombat.core.registry.ContentRegistry.BuildResult;
import dev.animecombat.core.registry.ValidationIssue.Severity;
import java.io.IOException;
import java.io.Reader;
import java.util.Map.Entry;
import net.minecraft.resources.FileToIdConverter;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;

public final class ContentReloadListener extends SimplePreparableReloadListener<RawContent> {
   protected RawContent prepare(ResourceManager manager, ProfilerFiller profiler) {
      RawContent raw = new RawContent();

      for (ContentType type : ContentType.values()) {
         if (type.directory() != null) {
            FileToIdConverter files = FileToIdConverter.json("animecombat/" + type.directory());

            for (Entry<Identifier, Resource> e : files.listMatchingResources(manager).entrySet()) {
               Identifier id = files.fileToId(e.getKey());

               try (Reader reader = e.getValue().openAsReader()) {
                  JsonElement json = JsonParser.parseReader(reader);
                  raw.put(type, Ids.toCore(id), json);
               } catch (JsonParseException | IllegalArgumentException | IOException var17) {
                  AnimeCombat.LOGGER
                     .error("Could not read {} {} from {}: {}", new Object[]{type.serialName(), id, e.getValue().sourcePackId(), var17.getMessage()});
               }
            }
         }
      }

      return raw;
   }

   protected void apply(RawContent raw, ResourceManager manager, ProfilerFiller profiler) {
      BuildResult result = ContentLoader.load(raw);

      for (ValidationIssue issue : result.issues()) {
         if (issue.severity() == Severity.ERROR) {
            AnimeCombat.LOGGER.error("Content: {}", issue);
         } else {
            AnimeCombat.LOGGER.warn("Content: {}", issue);
         }
      }

      ContentRegistry reg = result.registry();
      AnimeCombat.LOGGER
         .info(
            "Loaded content: {} powers, {} abilities, {} mode stages, {} styles, {} weapons, {} catalysts, {} quests, {} questlines, {} bosses, {} structures, {} crafts, {} buffs, {} resources ({} issues)",
            new Object[]{
               reg.powers().size(),
               reg.abilities().size(),
               reg.modes().size(),
               reg.styles().size(),
               reg.weapons().size(),
               reg.catalysts().size(),
               reg.quests().size(),
               reg.questlines().size(),
               reg.bosses().size(),
               reg.structures().size(),
               reg.crafts().size(),
               reg.buffs().size(),
               reg.resources().size(),
               result.issues().size()
            }
         );
      CombatServer.setContent(raw, reg);
   }
}
