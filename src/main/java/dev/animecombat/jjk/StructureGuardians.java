package dev.animecombat.jjk;

import dev.animecombat.AnimeCombat;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.ServerStopped;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.EndTick;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.storage.LevelResource;

public final class StructureGuardians {
   private static final int INTERVAL = 40;
   private static final Set<String> DONE = new HashSet<>();
   private static Path file;

   private StructureGuardians() {
   }

   static void init() {
      List<CharacterDef> guardians = guardians();
      if (!guardians.isEmpty()) {
         ServerLifecycleEvents.SERVER_STARTED.register(StructureGuardians::load);
         ServerLifecycleEvents.SERVER_STOPPED.register((ServerStopped)s -> {
            DONE.clear();
            file = null;
         });
         ServerTickEvents.END_SERVER_TICK.register((EndTick)server -> {
            if (server.getTickCount() % 40 == 0) {
               for (ServerPlayer p : server.getPlayerList().getPlayers()) {
                  if (!p.isSpectator()) {
                     check(p);
                  }
               }
            }
         });
      }
   }

   private static List<CharacterDef> guardians() {
      List<CharacterDef> out = new ArrayList<>();

      for (CharacterDef d : JjkContent.characters().values()) {
         if (d.structure() != null) {
            out.add(d);
         }
      }

      return out;
   }

   private static void load(MinecraftServer server) {
      DONE.clear();
      file = server.getWorldPath(LevelResource.ROOT).resolve("animecombat_guardians.txt");

      try {
         if (Files.exists(file)) {
            DONE.addAll(Files.readAllLines(file, StandardCharsets.UTF_8));
         }
      } catch (IOException var2) {
         AnimeCombat.LOGGER.warn("Cannot read {}: {}", file, var2.toString());
      }
   }

   private static void check(ServerPlayer p) {
      ServerLevel level = p.level();
      Registry<Structure> structures = level.registryAccess().lookupOrThrow(Registries.STRUCTURE);

      for (CharacterDef def : guardians()) {
         Structure structure = (Structure)structures.getValue(Identifier.parse(def.structure()));
         if (structure != null) {
            BlockPos at = p.blockPosition();
            StructureStart start = level.structureManager().getStructureWithPieceAt(at.getX(), at.getY(), at.getZ(), structure);
            if (start != null && !start.getPieces().isEmpty()) {
               String key = level.dimension().identifier()
                  + " "
                  + def.structure()
                  + " "
                  + start.getChunkPos().x()
                  + " "
                  + start.getChunkPos().z()
                  + " "
                  + def.id();
               if (!DONE.contains(key) && manifest(level, p, def)) {
                  remember(key);
               }
            }
         }
      }
   }

   private static boolean manifest(ServerLevel level, ServerPlayer p, CharacterDef def) {
      EntityType<? extends Mob> type = JjkContent.type(def.id());
      if (type != null && type.create(level, EntitySpawnReason.STRUCTURE) instanceof Mob mob) {
         BlockPos var9 = spot(level, p.blockPosition(), (int)Math.ceil(def.height()), level.getRandom());
         mob.snapTo(var9.getX() + 0.5, var9.getY(), var9.getZ() + 0.5, level.getRandom().nextFloat() * 360.0F, 0.0F);
         mob.setPersistenceRequired();
         if (def.boss()) {
            mob.addTag("animecombat_boss");
         }

         level.addFreshEntity(mob);
         level.playSound(null, var9, SoundEvents.WARDEN_EMERGE, SoundSource.HOSTILE, 2.0F, 0.6F);
         level.playSound(null, var9, SoundEvents.BEACON_ACTIVATE, SoundSource.HOSTILE, 2.0F, 0.5F);
         Component msg = Component.translatable(def.ns() + ".guardian.manifest", new Object[]{Component.translatable(def.langKey())})
            .withStyle(new ChatFormatting[]{ChatFormatting.GOLD, ChatFormatting.BOLD});

         for (ServerPlayer near : level.players()) {
            if (near.distanceToSqr(p) < 4096.0) {
               near.sendSystemMessage(msg);
            }
         }

         return true;
      } else {
         return false;
      }
   }

   private static BlockPos spot(ServerLevel level, BlockPos origin, int height, RandomSource r) {
      for (int tries = 0; tries < 40; tries++) {
         double ang = r.nextDouble() * Math.PI * 2.0;
         int dist = 5 + r.nextInt(8);
         BlockPos base = origin.offset((int)Math.round(Math.cos(ang) * dist), 0, (int)Math.round(Math.sin(ang) * dist));

         for (int dy = 4; dy >= -4; dy--) {
            BlockPos pos = base.above(dy);
            if (level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP)) {
               boolean clear = true;

               for (int h = 0; h < Math.max(2, height); h++) {
                  if (!level.getBlockState(pos.above(h)).getCollisionShape(level, pos.above(h)).isEmpty()) {
                     clear = false;
                     break;
                  }
               }

               if (clear) {
                  return pos;
               }
            }
         }
      }

      return origin;
   }

   private static void remember(String key) {
      DONE.add(key);
      if (file != null) {
         try {
            Files.writeString(file, key + "\n", StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
         } catch (IOException var2) {
            AnimeCombat.LOGGER.warn("Cannot write {}: {}", file, var2.toString());
         }
      }
   }
}
