package dev.animecombat.jjk;

import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import org.jspecify.annotations.Nullable;

public class AllyCharacter extends PathfinderMob implements JjkMob {
   private final CharacterDef def;
   private final CharacterBrain brain;
   private final ServerBossEvent bossBar;

   public AllyCharacter(EntityType<? extends AllyCharacter> type, Level level) {
      super(type, level);
      this.def = CharacterMobs.def(type);
      this.brain = new CharacterBrain(this, this.def);
      this.bossBar = null;
      if (this.def.flying()) {
         this.setNoGravity(true);
         this.moveControl = new FlyingMoveControl(this, 20, true);
      }
   }

   @Override
   public CharacterDef def() {
      return this.def;
   }

   @Override
   public CharacterBrain brain() {
      return this.brain;
   }

   protected void registerGoals() {
      CharacterMobs.movementGoals(this, this.goalSelector);
      this.targetSelector.addGoal(1, new HurtByTargetGoal(this, new Class[]{AllyCharacter.class}));
      this.targetSelector.addGoal(1, new NearestAttackableTargetGoal(this, Player.class, 10, false, false, (t, lvl) -> this.brain.isAngryAt(t)));
      this.targetSelector
         .addGoal(
            2,
            new NearestAttackableTargetGoal(
               this,
               Mob.class,
               10,
               true,
               false,
               (t, lvl) -> t instanceof Enemy && !(t instanceof Creeper) && !(t instanceof ShikigamiEntity s && !s.sidesWithCurses())
            )
         );
   }

   public void setTarget(@Nullable LivingEntity target) {
      if (target instanceof Player p && this.brain != null && !this.brain.isAngryAt(p)) {
         target = null;
      }

      super.setTarget(target);
   }

   protected PathNavigation createNavigation(Level level) {
      return CharacterMobs.navigation(this, level, super.createNavigation(level));
   }

   protected boolean considersEntityAsAlly(Entity other) {
      if (other instanceof AllyCharacter) {
         return true;
      } else if (!(other instanceof Player p)) {
         return other instanceof ShikigamiEntity s ? !s.sidesWithCurses() : super.considersEntityAsAlly(other);
      } else {
         return !p.isSpectator() && !this.brain.isAngryAt(p);
      }
   }

   public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
      return source.getEntity() instanceof AllyCharacter && source.getEntity() != this
         ? false
         : super.hurtServer(level, source, this.brain.spar(source, this.brain.adapt(source, amount)));
   }

   protected void customServerAiStep(ServerLevel level) {
      super.customServerAiStep(level);
      this.brain.calmDown();
      this.brain.tick();
   }

   @Nullable
   public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, EntitySpawnReason reason, @Nullable SpawnGroupData data) {
      SpawnGroupData out = super.finalizeSpawn(level, difficulty, reason, data);
      CharacterMobs.finalizeSpawn(this, this.def, reason);
      return out;
   }

   protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean killedByPlayer) {
      super.dropCustomDeathLoot(level, source, killedByPlayer);
      CharacterMobs.drops(this, this.def, level, killedByPlayer);
   }

   public void startSeenByPlayer(ServerPlayer player) {
      super.startSeenByPlayer(player);
      CharacterMobs.seen(this.bossBar, player, true);
   }

   public void stopSeenByPlayer(ServerPlayer player) {
      super.stopSeenByPlayer(player);
      CharacterMobs.seen(this.bossBar, player, false);
   }

   public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource source) {
      return !this.def.flying() && super.causeFallDamage(fallDistance, damageModifier, source);
   }
}
