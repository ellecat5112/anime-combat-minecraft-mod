package dev.animecombat.mecha;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.CombatServer;
import dev.animecombat.server.PlayerDataManager;
import java.util.Optional;
import java.util.Set;
import java.util.function.Predicate;
import org.jspecify.annotations.Nullable;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityReference;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/**
 * A rideable, fightable machine. The first passenger is the pilot: they steer with the movement
 * keys, look to aim, Space to jump (or climb, for a frame with a Float System), Sprint to descend,
 * the Dash key to boost the landspinners, left click to strike and the four ability keys to fire
 * the frame's weapons. Everything else aboard rides along.
 *
 * Movement is simulated by the pilot's client, like a horse or a boat. The server owns health,
 * energy, cooldowns and weapons.
 */
public class MechEntity extends Mob implements OwnableEntity {
   private static final EntityDataAccessor<Float> ENERGY = SynchedEntityData.defineId(MechEntity.class, EntityDataSerializers.FLOAT);
   private static final EntityDataAccessor<Integer> BOOST = SynchedEntityData.defineId(MechEntity.class, EntityDataSerializers.INT);
   private static final EntityDataAccessor<String> COOLDOWNS = SynchedEntityData.defineId(MechEntity.class, EntityDataSerializers.STRING);
   private static final Identifier REACH_ID = Identifier.fromNamespaceAndPath("animecombat", "mech_reach");
   /** Whether the pilot holds "up" (jump) / "down" (sprint). The client replaces these with its own key state. */
   public static Predicate<Player> ASCEND = p -> p instanceof ServerPlayer sp && sp.getLastClientInput().jump();
   public static Predicate<Player> DESCEND = p -> p instanceof ServerPlayer sp && sp.getLastClientInput().sprint();

   private final MechDef def;
   @Nullable
   private EntityReference<LivingEntity> owner;
   private final int[] cooldowns = new int[4];
   private final int[] cooldownMax = new int[4];
   private int meleeCooldown;
   private boolean flying;
   private int lastBoost;
   private int idleTicks;

   public MechEntity(EntityType<? extends MechEntity> type, Level level) {
      super(type, level);
      this.def = MechContent.def(type);
      this.xpReward = 0;
      this.setPersistenceRequired();
   }

   public MechDef def() {
      return this.def;
   }

   @Override
   protected void defineSynchedData(SynchedEntityData.Builder builder) {
      super.defineSynchedData(builder);
      builder.define(ENERGY, 1000.0F);
      builder.define(BOOST, 0);
      builder.define(COOLDOWNS, "");
   }

   // ------------------------------------------------------------------ ownership

   public void setOwner(@Nullable LivingEntity o) {
      this.owner = o == null ? null : EntityReference.of(o);
   }

   @Nullable
   @Override
   public EntityReference<LivingEntity> getOwnerReference() {
      return this.owner;
   }

   public boolean ownedBy(Entity e) {
      return this.owner != null && this.owner.getUUID().equals(e.getUUID());
   }

   @Override
   protected boolean considersEntityAsAlly(Entity other) {
      if (this.hasPassenger(other) || this.ownedBy(other)) {
         return true;
      }
      LivingEntity o = this.getOwner();
      if (o != null && o != this && (other == o || o.isAlliedTo(other))) {
         return true;
      }
      if (other instanceof MechEntity m && this.owner != null && m.owner != null && m.owner.getUUID().equals(this.owner.getUUID())) {
         return true;
      }
      return super.considersEntityAsAlly(other);
   }

   // ------------------------------------------------------------------ energy & state

   public float energy() {
      return this.entityData.get(ENERGY);
   }

   public void setEnergy(float e) {
      this.entityData.set(ENERGY, (float)Math.max(0.0, Math.min(this.def.energy(), e)));
   }

   public float energyFraction() {
      return (float)(this.energy() / Math.max(1.0, this.def.energy()));
   }

   public boolean boosting() {
      return this.entityData.get(BOOST) > 0;
   }

   public boolean flying() {
      return this.flying;
   }

   /** Remaining cooldown ticks of weapon i, as last synced (client) or current (server). */
   public int cooldown(int i) {
      if (!this.level().isClientSide()) {
         return i < 4 ? this.cooldowns[i] : 0;
      }
      String[] parts = this.entityData.get(COOLDOWNS).split(",");
      if (i * 2 + 1 >= parts.length) {
         return 0;
      }
      try {
         return Integer.parseInt(parts[i * 2]);
      } catch (NumberFormatException ex) {
         return 0;
      }
   }

   public int cooldownMax(int i) {
      if (!this.level().isClientSide()) {
         return i < 4 ? this.cooldownMax[i] : 1;
      }
      String[] parts = this.entityData.get(COOLDOWNS).split(",");
      if (i * 2 + 1 >= parts.length) {
         return 1;
      }
      try {
         return Math.max(1, Integer.parseInt(parts[i * 2 + 1]));
      } catch (NumberFormatException ex) {
         return 1;
      }
   }

   private void syncCooldowns() {
      StringBuilder b = new StringBuilder();
      for (int i = 0; i < 4; i++) {
         if (i > 0) {
            b.append(',');
         }
         b.append(this.cooldowns[i]).append(',').append(Math.max(1, this.cooldownMax[i]));
      }
      this.entityData.set(COOLDOWNS, b.toString());
   }

   @Nullable
   public Player pilot() {
      return this.getFirstPassenger() instanceof Player p ? p : null;
   }

   // ------------------------------------------------------------------ riding

   @Nullable
   @Override
   public LivingEntity getControllingPassenger() {
      return this.getFirstPassenger() instanceof Player p ? p : null;
   }

   @Override
   protected boolean canAddPassenger(Entity passenger) {
      return this.getPassengers().size() < 1 + Math.max(0, this.def.passengers());
   }

   @Override
   protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
      int i = Math.max(0, this.getPassengers().indexOf(passenger));
      float x = this.def.seatX();
      float y = this.def.seatY();
      float z = this.def.seatZ();
      if (i > 0) {
         // extra seats: rows behind the pilot
         x = (i % 2 == 0 ? 0.6F : -0.6F);
         z = this.def.seatZ() + 0.9F * ((i + 1) / 2);
      }
      return new Vec3(x, y, z).yRot(-this.getYRot() * (float)(Math.PI / 180.0));
   }

   @Override
   protected InteractionResult mobInteract(Player player, InteractionHand hand) {
      if (player.isSecondaryUseActive() || this.hasPassenger(player)) {
         return InteractionResult.PASS;
      }
      if (player.getItemInHand(hand).getItem() instanceof EnergyFillerItem) {
         return InteractionResult.PASS;
      }
      if (!this.level().isClientSide()) {
         boolean mayPilot = this.owner == null || this.ownedBy(player) || player.isCreative();
         if (this.getPassengers().isEmpty() && !mayPilot) {
            player.sendSystemMessage(Component.translatable("animecombat.mech.locked", this.getDisplayName()).withStyle(ChatFormatting.RED));
            return InteractionResult.FAIL;
         }
         if (!player.startRiding(this)) {
            return InteractionResult.FAIL;
         }
         if (this.pilot() == player) {
            this.playSound(SoundEvents.BEACON_ACTIVATE, 1.0F, 1.6F);
            player.sendOverlayMessage(Component.translatable("animecombat.mech.boarded", this.getDisplayName()).withStyle(ChatFormatting.AQUA));
         }
      }
      return InteractionResult.SUCCESS;
   }

   @Override
   protected void addPassenger(Entity passenger) {
      super.addPassenger(passenger);
      if (!this.level().isClientSide() && passenger instanceof Player p && this.getFirstPassenger() == p) {
         AttributeInstance reach = p.getAttribute(Attributes.ENTITY_INTERACTION_RANGE);
         if (reach != null) {
            reach.removeModifier(REACH_ID);
            reach.addTransientModifier(new AttributeModifier(REACH_ID, this.def.meleeReach() + this.def.width() * 0.5, AttributeModifier.Operation.ADD_VALUE));
         }
      }
   }

   @Override
   protected void removePassenger(Entity passenger) {
      super.removePassenger(passenger);
      if (passenger instanceof Player p) {
         AttributeInstance reach = p.getAttribute(Attributes.ENTITY_INTERACTION_RANGE);
         if (reach != null) {
            reach.removeModifier(REACH_ID);
         }
      }
   }

   @Override
   protected void tickRidden(Player controller, Vec3 input) {
      super.tickRidden(controller, input);
      this.setRot(controller.getYRot(), controller.getXRot() * 0.5F);
      this.yRotO = this.yBodyRot = this.yHeadRot = this.getYRot();
      if (this.isLocalInstanceAuthoritative()) {
         boolean up = ASCEND.test(controller);
         boolean down = DESCEND.test(controller);
         Vec3 v = this.getDeltaMovement();
         if (this.def.flight() && this.energy() > 0.0F) {
            if (up && !this.flying) {
               this.flying = true;
            }
            if (this.flying) {
               double vy = up ? Math.min(v.y + 0.1, 0.5) : (down ? Math.max(v.y - 0.12, -0.7) : v.y * 0.55);
               this.setDeltaMovement(v.x, vy, v.z);
               if (this.onGround() && !up) {
                  this.flying = false;
               }
            }
         } else {
            this.flying = false;
            if (up && this.onGround() && this.def.jump() > 0.0) {
               this.setDeltaMovement(v.x, this.def.jump(), v.z);
            }
         }
         this.setNoGravity(this.flying);
         int boost = this.entityData.get(BOOST);
         if (boost > 0 && this.lastBoost == 0) {
            Vec3 dir = Vec3.directionFromRotation(this.flying ? controller.getXRot() : 0.0F, this.getYRot());
            this.addDeltaMovement(dir.scale(this.flying ? 1.4 : 1.1));
         }
         this.lastBoost = boost;
      }
   }

   @Override
   protected Vec3 getRiddenInput(Player controller, Vec3 selfInput) {
      float side = controller.xxa * 0.7F;
      float forward = controller.zza;
      if (forward < 0.0F) {
         forward *= 0.5F;
      }
      return new Vec3(side, 0.0, forward);
   }

   @Override
   protected float getRiddenSpeed(Player controller) {
      double s = this.getAttributeValue(Attributes.MOVEMENT_SPEED);
      if (this.boosting()) {
         s *= this.def.boost();
      }
      if (this.energy() <= 0.0F) {
         s *= 0.35;
      }
      if (this.def.naval() && !this.flying && !this.isInWater()) {
         s *= 0.2;      // a hull on dry land barely moves
      }
      return (float)s;
   }

   @Override
   protected float getFlyingSpeed() {
      if (this.getControllingPassenger() instanceof Player && this.flying) {
         return this.getSpeed() * (float)(this.def.flySpeed() / Math.max(0.05, this.def.speed())) * 0.3F;
      }
      return super.getFlyingSpeed();
   }

   // ------------------------------------------------------------------ server tick

   @Override
   public void tick() {
      super.tick();
      if (this.def.naval() && !this.flying && (this.isLocalInstanceAuthoritative() || this.level() instanceof ServerLevel && this.getControllingPassenger() == null)) {
         this.floatOnWater();
      }
      if (this.level() instanceof ServerLevel level) {
         this.serverTick(level);
      }
   }

   /**
    * Ships, boats and submarines ride the surface: buoyancy lifts the hull until it sits at its draft.
    * A piloted submarine dives with Sprint and surfaces with Jump, and hangs still in between.
    */
   private void floatOnWater() {
      double depth = this.getFluidHeight(FluidTags.WATER);
      if (depth <= 0.0) {
         return;
      }
      Vec3 v = this.getDeltaMovement();
      boolean sub = "submarine".equals(this.def.kind());
      if (sub && this.getControllingPassenger() instanceof Player p && (DESCEND.test(p) || depth > this.def.height() * 0.6)) {
         double vy = ASCEND.test(p) ? 0.12 : (DESCEND.test(p) ? -0.1 : v.y * 0.5);
         this.setDeltaMovement(v.x, vy, v.z);
         return;
      }
      double draft = Math.min(1.2, Math.max(0.3, this.def.height() * 0.25));
      if (depth > draft) {
         this.setDeltaMovement(v.x, Math.min(0.3, Math.max(v.y, 0.0) * 0.7 + 0.06 * (depth - draft) + 0.04), v.z);
      } else {
         this.setDeltaMovement(v.x, v.y * 0.5, v.z);
      }
      this.resetFallDistance();
   }

   @Override
   public boolean canBreatheUnderwater() {
      return true;
   }

   private void serverTick(ServerLevel level) {
      boolean changed = false;
      for (int i = 0; i < 4; i++) {
         if (this.cooldowns[i] > 0) {
            this.cooldowns[i]--;
            changed |= this.cooldowns[i] % 5 == 0;
         }
      }
      if (changed) {
         this.syncCooldowns();
      }
      if (this.meleeCooldown > 0) {
         this.meleeCooldown--;
      }
      int boost = this.entityData.get(BOOST);
      if (boost > 0) {
         this.entityData.set(BOOST, boost - 1);
      }
      Player pilot = this.pilot();
      boolean moving = false;
      if (pilot instanceof ServerPlayer sp) {
         var in = sp.getLastClientInput();
         moving = in.forward() || in.backward() || in.left() || in.right() || in.jump();
      }
      if (moving) {
         this.idleTicks = 0;
         double drain = this.def.drain() * (this.boosting() ? 3.0 : 1.0) * (!this.onGround() && this.def.flight() ? 1.8 : 1.0);
         this.setEnergy((float)(this.energy() - drain));
         if (this.energy() <= 0.0F && this.tickCount % 60 == 0) {
            pilot.sendOverlayMessage(Component.translatable("animecombat.mech.no_energy").withStyle(ChatFormatting.GOLD));
         }
         if (this.def.walker() && this.onGround() && this.tickCount % 3 == 0) {
            level.sendParticles(ParticleTypes.SMOKE, this.getX(), this.getY() + 0.1, this.getZ(), 2, this.def.width() * 0.3, 0.05,
               this.def.width() * 0.3, 0.01);
         }
      } else if (++this.idleTicks > 40) {
         this.setEnergy((float)(this.energy() + this.def.energy() * 0.0015));
      }
      if (pilot != null && this.def.hidePilot()) {
         pilot.setAirSupply(pilot.getMaxAirSupply());
      }
   }

   // ------------------------------------------------------------------ controls (server)

   public void boost() {
      if (this.entityData.get(BOOST) > 0 || this.energy() < 30.0F) {
         return;
      }
      this.setEnergy(this.energy() - 30.0F);
      this.entityData.set(BOOST, 16);
      this.playSound(SoundEvents.FIREWORK_ROCKET_LAUNCH, 1.2F, 0.6F);
      if (this.level() instanceof ServerLevel level) {
         level.sendParticles(ParticleTypes.CLOUD, this.getX(), this.getY() + 0.3, this.getZ(), 12, this.def.width() * 0.5, 0.1,
            this.def.width() * 0.5, 0.05);
      }
   }

   /** Fires weapon slot `index` (0-3). Returns true if the pilot's key was used up by the mech. */
   public boolean fire(ServerPlayer pilot, int index) {
      if (index < 0 || index >= this.def.weapons().size()) {
         pilot.sendOverlayMessage(Component.translatable("animecombat.mech.no_weapon", index + 1).withStyle(ChatFormatting.GRAY));
         return true;
      }
      if (this.cooldowns[index] > 0) {
         return true;
      }
      Identifier wid = this.def.weapons().get(index);
      Optional<AbilityDef> ability = CombatServer.running() ? CombatServer.engine().registry().ability(ContentId.parse(wid.toString())) : Optional.empty();
      if (ability.isEmpty()) {
         pilot.sendOverlayMessage(Component.literal("Unknown mech weapon " + wid).withStyle(ChatFormatting.RED));
         return true;
      }
      AbilityDef a = ability.get();
      float cost = (float)(10.0 + a.costs().amounts().values().stream().mapToDouble(Double::doubleValue).sum() * 1.2);
      if (this.energy() < cost) {
         pilot.sendOverlayMessage(Component.translatable("animecombat.mech.no_energy").withStyle(ChatFormatting.GOLD));
         this.playSound(SoundEvents.DISPENSER_FAIL, 1.0F, 0.6F);
         return true;
      }
      this.setEnergy(this.energy() - cost);
      float xr = this.getXRot();
      this.setXRot(pilot.getXRot());
      this.setYRot(pilot.getYRot());
      this.yHeadRot = this.yBodyRot = pilot.getYRot();
      StatBlock stats = StatBlock.EMPTY;
      try {
         PlayerDataManager.PlayerData d = CombatServer.get().players().get(pilot);
         stats = CombatServer.engine().effective(d.slot(), d.session());
      } catch (RuntimeException ignored) {
      }
      this.swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true);
      AbilityExecutors.execute(this, a, stats);
      this.setXRot(xr);
      this.cooldowns[index] = this.cooldownMax[index] = Math.max(10, a.cooldownTicks());
      this.syncCooldowns();
      CombatServer.get().actions().questEvent(pilot, new QuestEvent(ObjectiveTypes.USE_ABILITY, a.id().toString(), Set.of(), 1));
      return true;
   }

   /** Left click while piloting: the frame strikes with its own melee damage. */
   public void melee(ServerPlayer pilot, Entity target) {
      if (this.meleeCooldown > 0 || !(target instanceof LivingEntity t) || this.isAlliedTo(t)) {
         return;
      }
      this.meleeCooldown = 10;
      this.swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true);
      DamageSource src = MechControl.source(this);
      float dmg = (float)this.getAttributeValue(Attributes.ATTACK_DAMAGE) * (this.boosting() ? 1.5F : 1.0F);
      if (t.hurtServer((ServerLevel)this.level(), src, dmg)) {
         Vec3 push = t.position().subtract(this.position()).multiply(1.0, 0.0, 1.0);
         if (push.lengthSqr() > 1.0E-4) {
            t.knockback(0.8 + this.def.width() * 0.2, -push.x, -push.z, src, 1.0F);
         }
         this.playSound(SoundEvents.ANVIL_LAND, 0.5F, 1.4F);
      }
   }

   // ------------------------------------------------------------------ damage & death

   @Override
   public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
      Entity attacker = source.getEntity();
      if (attacker != null && (this.hasPassenger(attacker) || (this.ownedBy(attacker) && !attacker.isShiftKeyDown()))) {
         return false;
      }
      return super.hurtServer(level, source, amount);
   }

   @Override
   public boolean causeFallDamage(double fallDistance, float damageModifier, DamageSource source) {
      return false;
   }

   @Override
   public void die(DamageSource source) {
      if (this.level() instanceof ServerLevel level && !this.isRemoved()) {
         level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, this.getX(), this.getY() + this.def.height() * 0.5, this.getZ(), 1, 0, 0, 0, 0);
         level.sendParticles(ParticleTypes.LARGE_SMOKE, this.getX(), this.getY() + this.def.height() * 0.5, this.getZ(), 40,
            this.def.width() * 0.5, this.def.height() * 0.4, this.def.width() * 0.5, 0.05);
         level.playSound(null, this.getX(), this.getY(), this.getZ(), SoundEvents.GENERIC_EXPLODE.value(), SoundSource.NEUTRAL, 2.0F, 0.8F);
         for (Entity p : this.getPassengers()) {
            p.stopRiding();
            p.setDeltaMovement(this.random.nextGaussian() * 0.2, 1.3, this.random.nextGaussian() * 0.2);
            p.needsSync = true;
            if (p instanceof LivingEntity le) {
               le.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 160, 0));
            }
            if (p instanceof ServerPlayer sp) {
               sp.sendSystemMessage(Component.translatable("animecombat.mech.ejected", this.getDisplayName()).withStyle(ChatFormatting.RED));
            }
         }
         MechKeyItem.onDestroyed(this);
      }
      super.die(source);
   }

   @Override
   protected void dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean killedByPlayer) {
   }

   @Override
   public boolean removeWhenFarAway(double distSqr) {
      return false;
   }

   @Override
   public boolean requiresCustomPersistence() {
      return true;
   }

   @Override
   public boolean canBeLeashed() {
      return false;
   }

   @Override
   public boolean isPushable() {
      return !this.isVehicle();
   }

   // ------------------------------------------------------------------ save data

   @Override
   protected void addAdditionalSaveData(ValueOutput out) {
      super.addAdditionalSaveData(out);
      if (this.owner != null) {
         this.owner.store(out, "MechOwner");
      }
      out.putFloat("MechEnergy", this.energy());
   }

   @Override
   protected void readAdditionalSaveData(ValueInput in) {
      super.readAdditionalSaveData(in);
      this.owner = EntityReference.read(in, "MechOwner");
      this.setEnergy(in.getFloatOr("MechEnergy", (float)this.def.energy()));
   }
}
