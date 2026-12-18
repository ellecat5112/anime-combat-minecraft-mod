package dev.animecombat.server;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParser;
import dev.animecombat.AnimeCombat;
import dev.animecombat.core.save.ProfileCodec;
import dev.animecombat.core.slot.PlayerProfile;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.storage.LevelResource;

public final class ProfileStore {
   private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
   private final Path dir;

   public ProfileStore(MinecraftServer server) {
      this(server.getWorldPath(new LevelResource("animecombat")).resolve("profiles"));
   }

   public ProfileStore(Path dir) {
      this.dir = dir;
   }

   public Optional<PlayerProfile> load(UUID player) {
      Path file = this.dir.resolve(player + ".json");
      if (!Files.exists(file)) {
         return Optional.empty();
      } else {
         try {
            String text = Files.readString(file, StandardCharsets.UTF_8);
            return Optional.of(ProfileCodec.decode(JsonParser.parseString(text).getAsJsonObject()));
         } catch (Exception var7) {
            Path aside = this.dir.resolve(player + ".corrupt-" + System.currentTimeMillis() + ".json");
            AnimeCombat.LOGGER
               .error("Profile {} is unreadable ({}); moving it to {} and starting fresh", new Object[]{player, var7.getMessage(), aside.getFileName()});

            try {
               Files.move(file, aside);
            } catch (IOException var6) {
               AnimeCombat.LOGGER.error("Could not move corrupt profile aside", var6);
            }

            return Optional.empty();
         }
      }
   }

   public void save(PlayerProfile profile) {
      try {
         Files.createDirectories(this.dir);
         Path file = this.dir.resolve(profile.owner() + ".json");
         Path tmp = this.dir.resolve(profile.owner() + ".json.tmp");
         Files.writeString(tmp, GSON.toJson(ProfileCodec.encode(profile)), StandardCharsets.UTF_8);

         try {
            Files.move(tmp, file, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
         } catch (AtomicMoveNotSupportedException var5) {
            Files.move(tmp, file, StandardCopyOption.REPLACE_EXISTING);
         }
      } catch (IOException var6) {
         AnimeCombat.LOGGER.error("Could not save profile {}", profile.owner(), var6);
      }
   }
}
