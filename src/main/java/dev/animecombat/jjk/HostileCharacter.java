package dev.animecombat.jjk;

import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.animal.golem.IronGolem;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.npc.villager.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import org.jspecify.annotations.Nullable;

public class HostileCharacter extends Monster implements JjkMob {
   private final CharacterDef def;
   private final CharacterBrain brain;
   private final ServerBossEvent bossBar;

   public HostileCharacter(EntityType<? extends HostileCharacter> type, Level level) {
      super(type, level);
      this.def = CharacterMobs.def(type);
      this.brain = new CharacterBrain(this, this.def);
      this.bossBar = CharacterMobs.bossBar(this, this.def);
      this.xpReward = 5 + this.def.grade() * 5 + (this.def.boss() ? 40 : 0);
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
      this.targetSelector.addGoal(1, new HurtByTargetGoal(this, new Class[]{HostileCharacter.class}).setAlertOthers(new Class[]{HostileCharacter.class}));
      this.targetSelector.addGoal(2, new NearestAttackableTargetGoal(this, Player.class, true));
      this.targetSelector.addGoal(3, new NearestAttackableTargetGoal(this, AllyCharacter.class, true));
      this.targetSelector
         .addGoal(
            4,
            new NearestAttackableTargetGoal(this, ShikigamiEntity.class, 10, true, false, (t, lvl) -> t instanceof ShikigamiEntity s && !s.sidesWithCurses())
         );
      this.targetSelector.addGoal(5, new NearestAttackableTargetGoal(this, IronGolem.class, true));
      this.targetSelector.addGoal(6, new NearestAttackableTargetGoal(this, AbstractVillager.class, false));
   }

   protected PathNavigation createNavigation(Level level) {
      return CharacterMobs.navigation(this, level, super.createNavigation(level));
   }

   protected boolean considersEntityAsAlly(Entity other) {
      return CharacterMobs.hostileAllies(other) || super.considersEntityAsAlly(other);
   }

   public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
      return source.getEntity() instanceof HostileCharacter && source.getEntity() != this
         ? false
         : super.hurtServer(level, source, this.brain.adapt(source, amount));
   }

   protected void customServerAiStep(ServerLevel level) {
      super.customServerAiStep(level);
      this.brain.tick();
      CharacterMobs.tickBossBar(this, this.bossBar);
      if (this.def.evolveInto() != null && this.tickCount > this.def.evolveAfter()) {
         this.evolve(level);
      }
   }

   private void evolve(ServerLevel level) {
      EntityType<? extends Mob> type = JjkContent.type(this.def.evolveInto());
      if (type != null && type.create(level, EntitySpawnReason.CONVERSION) instanceof Mob born) {
         born.snapTo(this.getX(), this.getY(), this.getZ(), this.getYRot(), 0.0F);
         born.finalizeSpawn(level, level.getCurrentDifficultyAt(this.blockPosition()), EntitySpawnReason.CONVERSION, null);
         if (this.isPersistenceRequired()) {
            born.setPersistenceRequired();
         }

         level.addFreshEntity(born);
         level.playSound(null, this.blockPosition(), SoundEvents.SNIFFER_EGG_HATCH, this.getSoundSource(), 2.0F, 0.5F);
      }

      this.discard();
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

   public boolean removeWhenFarAway(double distSqr) {
      return !this.def.boss() && super.removeWhenFarAway(distSqr);
   }

   public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource source) {
      return !this.def.flying() && this.def.grade() < 5 && super.causeFallDamage(fallDistance, damageModifier, source);
   }
}
