package dev.animecombat.server;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

public final class WorldEffects {
   public static final String SUMMON_TAG = "animecombat_summon";
   private static final int BLOCK_FLAGS = 2;
   private static final int MAX_TEMP_BLOCKS = 20000;
   private static final List<WorldEffects.Repeating> REPEATING = new ArrayList<>();
   private static final Map<BlockPos, WorldEffects.TempBlock> TEMP_BLOCKS = new HashMap<>();
   private static final Map<UUID, WorldEffects.Summon> SUMMONS = new HashMap<>();
   private static long now;

   private WorldEffects() {
   }

   public static void repeat(int duration, int interval, Runnable action) {
      action.run();
      if (duration > interval) {
         REPEATING.add(new WorldEffects.Repeating(now + duration, Math.max(1, interval), now, action));
      }
   }

   public static void later(int delay, Runnable action) {
      long start = now;
      boolean[] done = new boolean[]{false};
      REPEATING.add(new WorldEffects.Repeating(now + delay + 1L, Math.max(1, delay), start, () -> {
         if (!done[0] && now - start >= delay) {
            done[0] = true;
            action.run();
         }
      }));
   }

   public static boolean placeTemporary(ServerLevel level, BlockPos pos, BlockState state, int ticks) {
      if (TEMP_BLOCKS.size() < 20000 && !level.isOutsideBuildHeight(pos)) {
         BlockState current = level.getBlockState(pos);
         WorldEffects.TempBlock existing = TEMP_BLOCKS.get(pos);
         if (existing == null && !current.isAir() && !current.canBeReplaced()) {
            return false;
         } else if (existing != null && existing.level() != level.dimension()) {
            return false;
         } else if (!level.setBlock(pos, state, 2)) {
            return false;
         } else {
            TEMP_BLOCKS.put(pos.immutable(), new WorldEffects.TempBlock(level.dimension(), pos.immutable(), state, now + ticks));
            return true;
         }
      } else {
         return false;
      }
   }

   public static boolean breakTemporary(ServerLevel level, BlockPos pos) {
      WorldEffects.TempBlock b = TEMP_BLOCKS.get(pos);
      if (b != null && b.level() == level.dimension() && level.getBlockState(pos) == b.placed()) {
         TEMP_BLOCKS.remove(pos);
         level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);
         return true;
      } else {
         return false;
      }
   }

   public static void addSummon(Entity entity, Entity owner, int ticks) {
      entity.addTag("animecombat_summon");
      SUMMONS.put(entity.getUUID(), new WorldEffects.Summon(entity, owner.getUUID(), now + ticks));
   }

   public static boolean isSummonOf(Entity entity, Entity owner) {
      WorldEffects.Summon s = SUMMONS.get(entity.getUUID());
      return s != null && s.owner().equals(owner.getUUID());
   }

   public static Optional<UUID> ownerOf(Entity entity) {
      WorldEffects.Summon s = SUMMONS.get(entity.getUUID());
      return s == null ? Optional.empty() : Optional.of(s.owner());
   }

   public static long now() {
      return now;
   }

   public static void onEntityLoad(Entity entity) {
      if (entity.entityTags().contains("animecombat_summon") && !SUMMONS.containsKey(entity.getUUID())) {
         entity.discard();
      }
   }

   static void tick(MinecraftServer server) {
      now = server.getTickCount();
      List<WorldEffects.Repeating> due = new ArrayList<>();
      Iterator<WorldEffects.Repeating> it = REPEATING.iterator();

      while (it.hasNext()) {
         WorldEffects.Repeating r = it.next();
         if (now >= r.until()) {
            it.remove();
         } else if ((now - r.start()) % r.interval() == 0L) {
            due.add(r);
         }
      }

      due.forEach(r -> r.action().run());
      Iterator<WorldEffects.TempBlock> blocks = TEMP_BLOCKS.values().iterator();

      while (blocks.hasNext()) {
         WorldEffects.TempBlock b = blocks.next();
         if (now >= b.until()) {
            revert(server, b);
            blocks.remove();
         }
      }

      Iterator<WorldEffects.Summon> summons = SUMMONS.values().iterator();

      while (summons.hasNext()) {
         WorldEffects.Summon s = summons.next();
         if (now >= s.until() || !s.entity().isAlive()) {
            s.entity().discard();
            summons.remove();
         }
      }
   }

   static void clear(MinecraftServer server) {
      REPEATING.clear();
      Domains.clear();
      TEMP_BLOCKS.values().forEach(b -> revert(server, b));
      TEMP_BLOCKS.clear();
      SUMMONS.values().forEach(s -> s.entity().discard());
      SUMMONS.clear();
   }

   private static void revert(MinecraftServer server, WorldEffects.TempBlock b) {
      ServerLevel level = server.getLevel(b.level());
      if (level != null && level.getBlockState(b.pos()) == b.placed()) {
         level.setBlock(b.pos(), Blocks.AIR.defaultBlockState(), 2);
      }
   }

   private record Repeating(long until, int interval, long start, Runnable action) {
   }

   private record Summon(Entity entity, UUID owner, long until) {
   }

   private record TempBlock(ResourceKey<Level> level, BlockPos pos, BlockState placed, long until) {
   }
}
