package dev.animecombat.jjk;

import dev.animecombat.server.WorldEffects;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.core.UUIDUtil;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.Goal.Flag;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import org.jspecify.annotations.Nullable;

public class ShikigamiEntity extends PathfinderMob implements JjkMob {
   private final CharacterDef def;
   private final CharacterBrain brain;
   private final ServerBossEvent bossBar;
   @Nullable
   private UUID owner;
   @Nullable
   private UUID trialFor;
   private boolean berserk;

   public ShikigamiEntity(EntityType<? extends ShikigamiEntity> type, Level level) {
      super(type, level);
      this.def = CharacterMobs.def(type);
      this.brain = new CharacterBrain(this, this.def);
      this.bossBar = CharacterMobs.bossBar(this, this.def);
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

   public void setOwner(LivingEntity owner) {
      this.owner = owner.getUUID();
   }

   public void setTrialFor(Player player) {
      this.trialFor = player.getUUID();
      this.setPersistenceRequired();
   }

   public void setBerserk(boolean berserk) {
      this.berserk = berserk;
   }

   @Nullable
   public LivingEntity owner() {
      UUID id = this.owner != null ? this.owner : WorldEffects.ownerOf(this).orElse(null);
      if (id != null && this.level() instanceof ServerLevel sl) {
         return sl.getEntity(id) instanceof LivingEntity le ? le : null;
      } else {
         return null;
      }
   }

   public boolean sidesWithCurses() {
      if (!this.berserk && this.trialFor == null) {
         LivingEntity o = this.owner();
         return o instanceof HostileCharacter;
      } else {
         return true;
      }
   }

   protected void registerGoals() {
      CharacterMobs.movementGoals(this, this.goalSelector);
      this.goalSelector.addGoal(5, new ShikigamiEntity.FollowOwnerGoal());
      this.targetSelector.addGoal(1, new HurtByTargetGoal(this, new Class[0]));
      this.targetSelector.addGoal(2, new ShikigamiEntity.SummonTargetGoal());
   }

   protected PathNavigation createNavigation(Level level) {
      return CharacterMobs.navigation(this, level, super.createNavigation(level));
   }

   protected boolean considersEntityAsAlly(Entity other) {
      if (this.berserk) {
         return false;
      } else {
         LivingEntity o = this.owner();
         if (o == null || other != o && !other.getUUID().equals(this.owner)) {
            if (other instanceof ShikigamiEntity s && s.owner != null && s.owner.equals(this.owner)) {
               return true;
            } else {
               return this.sidesWithCurses()
                  ? other instanceof HostileCharacter
                  : other instanceof AllyCharacter || o instanceof Player && other instanceof Player;
            }
         } else {
            return true;
         }
      }
   }

   public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
      LivingEntity o = this.owner();
      return !this.berserk && o != null && source.getEntity() == o ? false : super.hurtServer(level, source, this.brain.adapt(source, amount));
   }

   public void die(DamageSource source) {
      if (this.trialFor != null && source.getEntity() instanceof ServerPlayer p && p.getUUID().equals(this.trialFor)) {
         JjkContent.completeContract(p, this.def);
      }

      super.die(source);
   }

   protected void customServerAiStep(ServerLevel level) {
      super.customServerAiStep(level);
      this.brain.tick();
      CharacterMobs.tickBossBar(this, this.bossBar);
      if (this.trialFor != null && this.tickCount > 6000 && this.getTarget() == null) {
         this.discard();
      }
   }

   public void startSeenByPlayer(ServerPlayer player) {
      super.startSeenByPlayer(player);
      CharacterMobs.seen(this.bossBar, player, true);
   }

   public void stopSeenByPlayer(ServerPlayer player) {
      super.stopSeenByPlayer(player);
      CharacterMobs.seen(this.bossBar, player, false);
   }

   protected void addAdditionalSaveData(ValueOutput out) {
      super.addAdditionalSaveData(out);
      if (this.trialFor != null) {
         out.store("jjk_trial_for", UUIDUtil.CODEC, this.trialFor);
      }

      if (this.berserk) {
         out.putBoolean("jjk_berserk", true);
      }
   }

   protected void readAdditionalSaveData(ValueInput in) {
      super.readAdditionalSaveData(in);
      this.trialFor = (UUID)in.read("jjk_trial_for", UUIDUtil.CODEC).orElse(null);
      this.berserk = in.getBooleanOr("jjk_berserk", false);
   }

   public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource source) {
      return !this.def.flying() && super.causeFallDamage(fallDistance, damageModifier, source);
   }

   public boolean removeWhenFarAway(double distSqr) {
      return false;
   }

   private final class FollowOwnerGoal extends Goal {
      FollowOwnerGoal() {
         Objects.requireNonNull(ShikigamiEntity.this);
         super();
         this.setFlags(EnumSet.of(Flag.MOVE));
      }

      public boolean canUse() {
         LivingEntity o = ShikigamiEntity.this.owner();
         return !ShikigamiEntity.this.berserk
            && ShikigamiEntity.this.trialFor == null
            && o != null
            && ShikigamiEntity.this.getTarget() == null
            && ShikigamiEntity.this.distanceToSqr(o) > 64.0;
      }

      public void tick() {
         LivingEntity o = ShikigamiEntity.this.owner();
         if (o != null) {
            if (ShikigamiEntity.this.distanceToSqr(o) > 576.0) {
               ShikigamiEntity.this.teleportTo(o.getX(), o.getY() + 0.5, o.getZ());
            } else {
               ShikigamiEntity.this.getNavigation().moveTo(o, 1.2);
            }
         }
      }
   }

   private final class SummonTargetGoal extends Goal {
      SummonTargetGoal() {
         Objects.requireNonNull(ShikigamiEntity.this);
         super();
         this.setFlags(EnumSet.of(Flag.TARGET));
      }

      public boolean canUse() {
         if (ShikigamiEntity.this.tickCount % 10 != 0) {
            return false;
         } else {
            LivingEntity pick = this.choose();
            if (pick != null && pick != ShikigamiEntity.this.getTarget()) {
               ShikigamiEntity.this.setTarget(pick);
               return false;
            } else {
               return false;
            }
         }
      }

      @Nullable
      private LivingEntity choose() {
         if (ShikigamiEntity.this.level() instanceof ServerLevel sl) {
            if (ShikigamiEntity.this.trialFor == null) {
               if (ShikigamiEntity.this.berserk) {
                  return sl.getEntitiesOfClass(
                        LivingEntity.class,
                        ShikigamiEntity.this.getBoundingBox().inflate(16.0),
                        e -> e != ShikigamiEntity.this && e.isAlive() && !(e instanceof Player p && (p.isCreative() || p.isSpectator()))
                     )
                     .stream()
                     .min(Comparator.comparingDouble(e -> e.distanceToSqr(ShikigamiEntity.this)))
                     .orElse(null);
               } else {
                  LivingEntity o = ShikigamiEntity.this.owner();
                  if (o == null) {
                     return null;
                  } else if (o instanceof Mob m && m.getTarget() != null) {
                     return m.getTarget();
                  } else if (o.getLastHurtMob() != null && o.tickCount - o.getLastHurtMobTimestamp() < 200 && o.getLastHurtMob().isAlive()) {
                     return o.getLastHurtMob();
                  } else if (o.getLastHurtByMob() != null && o.getLastHurtByMob().isAlive()) {
                     return o.getLastHurtByMob();
                  } else {
                     return ShikigamiEntity.this.sidesWithCurses()
                        ? null
                        : sl.getEntitiesOfClass(
                              Mob.class,
                              ShikigamiEntity.this.getBoundingBox().inflate(12.0),
                              e -> e instanceof Enemy && e.isAlive() && !(e instanceof ShikigamiEntity s && !s.sidesWithCurses())
                           )
                           .stream()
                           .min(Comparator.comparingDouble(e -> e.distanceToSqr(ShikigamiEntity.this)))
                           .orElse(null);
                  }
               }
            } else {
               Player p = sl.getPlayerByUUID(ShikigamiEntity.this.trialFor);
               return p != null && p.isAlive() && !p.isCreative() && !p.isSpectator() && p.distanceToSqr(ShikigamiEntity.this) < 2304.0 ? p : null;
            }
         } else {
            return null;
         }
      }
   }
}
