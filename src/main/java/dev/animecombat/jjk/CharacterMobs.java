package dev.animecombat.jjk;

import dev.animecombat.server.WorldEffects;
import java.util.EnumSet;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent.BossBarColor;
import net.minecraft.world.BossEvent.BossBarOverlay;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.GoalSelector;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.Goal.Flag;
import net.minecraft.world.entity.ai.navigation.FlyingPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

final class CharacterMobs {
   private CharacterMobs() {
   }

   static CharacterDef def(EntityType<?> type) {
      return JjkContent.def(type);
   }

   static void movementGoals(PathfinderMob mob, GoalSelector goals) {
      goals.addGoal(0, new FloatGoal(mob));
      goals.addGoal(2, new CharacterMobs.CastTechniqueGoal((JjkMob)mob));
      goals.addGoal(3, new MeleeAttackGoal(mob, 1.15, true));
      goals.addGoal(6, new WaterAvoidingRandomStrollGoal(mob, 0.8));
      goals.addGoal(7, new LookAtPlayerGoal(mob, Player.class, 10.0F));
      goals.addGoal(8, new RandomLookAroundGoal(mob));
   }

   static PathNavigation navigation(Mob mob, Level level, PathNavigation ground) {
      if (!def(mob.getType()).flying()) {
         return ground;
      } else {
         FlyingPathNavigation nav = new FlyingPathNavigation(mob, level);
         nav.setCanOpenDoors(false);
         nav.setCanFloat(true);
         return nav;
      }
   }

   static void finalizeSpawn(Mob mob, CharacterDef def, EntitySpawnReason reason) {
      if (def.held() != null) {
         BuiltInRegistries.ITEM.getOptional(def.held()).ifPresent(item -> {
            mob.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(item));
            mob.setDropChance(EquipmentSlot.MAINHAND, 0.0F);
         });
      }

      if (def.boss() || reason == EntitySpawnReason.SPAWN_ITEM_USE || reason == EntitySpawnReason.COMMAND) {
         mob.setPersistenceRequired();
      }
   }

   static void drops(Mob mob, CharacterDef def, ServerLevel level, boolean killedByPlayer) {
      for (CharacterDef.Drop d : def.drops()) {
         if ((killedByPlayer || !(d.chance() < 1.0)) && !(mob.getRandom().nextDouble() >= d.chance())) {
            Identifier id = d.item();
            if (id.getPath().equals("sukuna_finger_random")) {
               id = Identifier.fromNamespaceAndPath(id.getNamespace(), "sukuna_finger_" + (1 + mob.getRandom().nextInt(20)));
            }

            BuiltInRegistries.ITEM.getOptional(id).ifPresent(item -> mob.spawnAtLocation(level, new ItemStack(item, d.count())));
         }
      }
   }

   static ServerBossEvent bossBar(Mob mob, CharacterDef def) {
      return !def.boss()
         ? null
         : new ServerBossEvent(mob.getUUID(), mob.getDisplayName(), def.hostile() ? BossBarColor.RED : BossBarColor.PURPLE, BossBarOverlay.NOTCHED_10);
   }

   static void tickBossBar(Mob mob, ServerBossEvent bar) {
      if (bar != null) {
         bar.setProgress(mob.getHealth() / mob.getMaxHealth());
      }
   }

   static void seen(ServerBossEvent bar, ServerPlayer player, boolean seen) {
      if (bar != null) {
         if (seen) {
            bar.addPlayer(player);
         } else {
            bar.removePlayer(player);
         }
      }
   }

   static boolean hostileAllies(Entity other) {
      if (other instanceof HostileCharacter) {
         return true;
      } else {
         return other instanceof ShikigamiEntity s ? s.sidesWithCurses() : false;
      }
   }

   static Component name(CharacterDef def) {
      return Component.translatable(def.langKey());
   }

   static boolean isSummon(Entity e) {
      return WorldEffects.ownerOf(e).isPresent();
   }

   static final class CastTechniqueGoal extends Goal {
      private final JjkMob mob;

      CastTechniqueGoal(JjkMob mob) {
         this.mob = mob;
         this.setFlags(EnumSet.noneOf(Flag.class));
      }

      public boolean canUse() {
         LivingEntity t = this.mob.self().getTarget();
         return t != null && t.isAlive();
      }

      public boolean requiresUpdateEveryTick() {
         return true;
      }

      public void tick() {
         LivingEntity t = this.mob.self().getTarget();
         if (t != null && this.mob.brain() != null) {
            this.mob.brain().tryCast(t);
         }
      }
   }
}
