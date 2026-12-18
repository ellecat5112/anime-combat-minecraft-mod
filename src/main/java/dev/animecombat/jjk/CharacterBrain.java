package dev.animecombat.jjk;

import dev.animecombat.bridge.Ids;
import dev.animecombat.bridge.Texts;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.ContentTags;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.CombatServer;
import dev.animecombat.server.HitEffects;
import dev.animecombat.server.SignatureExecutors;
import dev.animecombat.server.VfxSender;
import dev.animecombat.server.WorldEffects;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.player.Player;

public final class CharacterBrain {
   private static final Identifier STAGE_BONUS = Identifier.fromNamespaceAndPath("jjk", "mode_stage");
   private final Mob mob;
   private final CharacterDef def;
   private final Map<ContentId, Long> cooldowns = new HashMap<>();
   private final Map<String, Integer> adaptation = new HashMap<>();
   private long nextCast;
   private long burntOutUntil;
   private long lastUltimate = -4611686018427387904L;
   private long combatSince = -1L;
   private int stage;
   private final Map<UUID, Long> angryAt = new HashMap<>();
   private final Set<UUID> sparWon = new HashSet<>();
   public static final int ANGER_TICKS = 600;
   public static final double ALERT_RANGE = 16.0;

   public CharacterBrain(Mob mob, CharacterDef def) {
      this.mob = mob;
      this.def = def;
   }

   public CharacterDef def() {
      return this.def;
   }

   public int stage() {
      return this.stage;
   }

   public Optional<PowerDef> power() {
      return this.def.power() != null && CombatServer.running() ? CombatServer.engine().registry().power(Ids.toCore(this.def.power())) : Optional.empty();
   }

   private long now() {
      return this.mob.level().getGameTime();
   }

   public boolean burntOut() {
      return this.now() < this.burntOutUntil;
   }

   public void burnout(int ticks) {
      this.burntOutUntil = this.now() + ticks;
   }

   public void tick() {
      if (this.mob.getTarget() == null) {
         this.combatSince = -1L;
      } else if (this.combatSince < 0L) {
         this.combatSince = this.now();
      }

      if (this.mob.tickCount % 100 == 7) {
         this.power().ifPresent(p -> p.abilities().stream().filter(a -> a.tags().contains("animecombat:passive")).forEach(a -> HitEffects.onSelf(this.mob, a)));
      }

      if (this.mob.tickCount % 10 == 3) {
         this.updateStage();
      }
   }

   private void updateStage() {
      PowerDef p = this.power().orElse(null);
      if (p != null && !p.modes().isEmpty()) {
         int n = p.modes().size();
         float frac = this.mob.getHealth() / this.mob.getMaxHealth();
         int want = this.mob.getTarget() == null ? 0 : Math.min(n, (int)Math.floor((1.0F - frac) * (n + 1) + 0.15));
         if (want > this.stage) {
            this.stage = want;
            AttributeInstance attr = this.mob.getAttribute(Attributes.ATTACK_DAMAGE);
            if (attr != null) {
               attr.removeModifier(STAGE_BONUS);
               attr.addTransientModifier(new AttributeModifier(STAGE_BONUS, 0.25 * this.stage, Operation.ADD_MULTIPLIED_BASE));
            }

            AttributeInstance speed = this.mob.getAttribute(Attributes.MOVEMENT_SPEED);
            if (speed != null) {
               speed.removeModifier(STAGE_BONUS);
               speed.addTransientModifier(new AttributeModifier(STAGE_BONUS, 0.08 * this.stage, Operation.ADD_MULTIPLIED_BASE));
            }

            ModeStageDef m = p.modes().get(this.stage - 1);
            VfxSender.send(this.mob, m.enterVfx(), this.mob.position(), this.mob.getLookAngle(), null);
            VfxSender.sendAuraFor(this.mob, p.id(), this.stage);
            this.announce(
               Component.translatable("jjk.mob.stage", new Object[]{this.mob.getDisplayName(), Texts.text(m.display().name())})
                  .withStyle(ChatFormatting.LIGHT_PURPLE)
            );
         }
      }
   }

   public void tryCast(LivingEntity target) {
      if (CombatServer.running() && !this.burntOut() && this.now() >= this.nextCast && this.mob.hasLineOfSight(target)) {
         PowerDef p = this.power().orElse(null);
         if (p != null) {
            double dist = this.mob.distanceTo(target);
            float hp = this.mob.getHealth() / this.mob.getMaxHealth();
            long fighting = this.combatSince < 0L ? 0L : this.now() - this.combatSince;
            List<AbilityDef> pick = new ArrayList<>();
            AbilityDef ultimate = null;

            for (AbilityDef a : p.abilities()) {
               if (!ContentTags.unbindable(a) && (!a.isModeSkill() || a.modeStage() <= this.stage) && this.cooldowns.getOrDefault(a.id(), 0L) <= this.now()) {
                  if (!a.tags().contains("animecombat:ultimate")) {
                     if (this.inRange(a, dist, hp)) {
                        pick.add(a);
                     }
                  } else {
                     boolean pressed = hp < 0.6F || fighting > 600L || this.def.boss() && fighting > 300L;
                     if (pressed && this.now() - this.lastUltimate > 1800L && this.inRange(a, dist, hp)) {
                        ultimate = a;
                     }
                  }
               }
            }

            AbilityDef chosen = ultimate;
            if (ultimate == null) {
               if (pick.isEmpty()) {
                  return;
               }

               chosen = pick.get(this.mob.getRandom().nextInt(pick.size()));
            }

            this.cast(chosen, target);
         }
      }
   }

   private void cast(AbilityDef a, LivingEntity target) {
      this.mob.lookAt(target, 360.0F, 360.0F);
      this.mob.setYHeadRot(this.mob.getYRot());
      this.mob.setYBodyRot(this.mob.getYRot());
      AbilityExecutors.execute(this.mob, a, StatBlock.EMPTY);
      long cd = Math.max(40L, (long)(a.cooldownTicks() * (this.def.boss() ? 1.2 : 1.6)));
      this.cooldowns.put(a.id(), this.now() + cd);
      this.nextCast = this.now() + (this.def.boss() ? 20 : 35) + this.mob.getRandom().nextInt(20);
      if (a.tags().contains("animecombat:ultimate")) {
         this.lastUltimate = this.now();
         this.announce(
            Component.translatable(
                  a.behavior().equals(AbilityExecutors.DOMAIN) ? "jjk.mob.domain" : "jjk.mob.ultimate",
                  new Object[]{this.mob.getDisplayName(), Texts.text(a.display().name())}
               )
               .withStyle(new ChatFormatting[]{ChatFormatting.DARK_RED, ChatFormatting.BOLD})
         );
      }
   }

   private boolean inRange(AbilityDef a, double dist, float hp) {
      String beh = a.behavior().path();

      return switch (beh) {
         case "projectile", "beam", "barrage" -> dist >= 2.5 && dist <= a.param("range", 24.0);
         case "cone" -> dist <= a.param("range", 7.0);
         case "area_burst", "pull" -> dist <= a.param("radius", 4.0) + 1.0;
         case "eruption", "field" -> dist <= a.param("range", 16.0) && dist >= 2.0;
         case "dash" -> dist >= 3.0 && dist <= a.param("distance", 8.0) + 2.0;
         case "blink" -> dist >= 5.0 && dist <= a.param("distance", 10.0) + 4.0;
         case "construct" -> {
            String var8 = a.option("shape", "wall");
            switch (var8) {
               case "prison":
               case "pillar":
               case "spikes":
                  yield dist <= a.param("range", 16.0);
               default:
                  yield dist <= 8.0;
            }
         }
         case "self" -> hp < 0.8F || this.mob.getRandom().nextInt(4) == 0;
         case "strike" -> dist <= a.param("range", 4.0) + 1.0;
         case "swap" -> dist >= 3.0 && dist <= a.param("range", 24.0);
         case "freeze_frame" -> dist >= 2.5 && dist <= a.param("range", 16.0);
         case "vortex", "repulse", "mark" -> dist >= 3.0 && dist <= a.param("range", 20.0);
         case "slash" -> dist <= a.param("range", 20.0);
         case "command" -> dist <= a.param("range", 10.0);
         case "resonance" -> SignatureExecutors.hasMarks(this.mob);
         case "slam" -> dist >= 3.0 && dist <= a.param("distance", 10.0) + 3.0;
         case "gamble", "infinity" -> hp < 0.85F || this.mob.getRandom().nextInt(5) == 0;
         case "summon" -> dist <= 24.0;
         case "domain" -> dist <= a.param("radius", 9.0) * 0.8;
         default -> dist <= 10.0;
      };
   }

   public float adapt(DamageSource source, float amount) {
      if (!this.def.adapts()) {
         return amount;
      } else {
         String key = source.type().msgId() + (source.getDirectEntity() == null ? "" : "/" + source.getDirectEntity().getType());
         int n = this.adaptation.merge(key, 1, Integer::sum) - 1;
         if (n > 0 && n <= 4) {
            this.mob.level().playSound(null, this.mob.blockPosition(), SoundEvents.BELL_BLOCK, SoundSource.HOSTILE, 1.5F, 0.6F + 0.1F * n);
            if (n == 4) {
               this.announce(Component.translatable("jjk.mob.adapted", new Object[]{this.mob.getDisplayName()}).withStyle(ChatFormatting.GOLD));
            }
         }

         return amount * Math.max(0.1F, 1.0F - 0.22F * n);
      }
   }

   public float spar(DamageSource source, float amount) {
      if (this.def.ally() && source.getEntity() instanceof ServerPlayer player && (!player.isCreative() || !(amount <= 0.0F))) {
         this.provoke(player, true);
         boolean crosses = this.mob.getHealth() > this.mob.getMaxHealth() * 0.2F && this.mob.getHealth() - amount <= this.mob.getMaxHealth() * 0.2F;
         if (crosses && this.mob.getHealth() - amount > 0.0F && this.sparWon.add(player.getUUID())) {
            player.sendSystemMessage(Component.translatable("jjk.mob.spar_won", new Object[]{this.mob.getDisplayName()}).withStyle(ChatFormatting.GOLD));
            JjkContent.questTrigger(player, this.def.ns() + ":spar/" + this.def.id());
            JjkContent.questTrigger(player, this.def.ns() + ":spar");
         }

         return amount;
      } else {
         return amount;
      }
   }

   public void provoke(Player player, boolean alert) {
      if (!player.isSpectator()) {
         boolean was = this.isAngryAt(player);
         this.angryAt.put(player.getUUID(), this.now() + 600L + this.mob.getRandom().nextInt(200));
         if (!was || this.mob.getTarget() == null) {
            this.mob.setTarget(player);
         }

         if (alert && this.mob.level() instanceof ServerLevel) {
            for (Mob other : this.mob
               .level()
               .getEntitiesOfClass(
                  Mob.class, this.mob.getBoundingBox().inflate(16.0), m -> m != this.mob && m instanceof JjkMob j && j.def().ally() && m.isAlive()
               )) {
               ((JjkMob)other).brain().provoke(player, false);
            }
         }
      }
   }

   public boolean isAngryAt(Entity e) {
      if (e instanceof Player p && !p.isSpectator()) {
         Long until = this.angryAt.get(p.getUUID());
         return until != null && until > this.now();
      } else {
         return false;
      }
   }

   public void calmDown() {
      if (!this.angryAt.isEmpty()) {
         long t = this.now();
         this.angryAt.entrySet().removeIf(e -> {
            if (e.getValue() > t) {
               return false;
            } else {
               this.sparWon.remove(e.getKey());
               if (this.mob.getTarget() instanceof Player px && px.getUUID().equals(e.getKey())) {
                  this.mob.setTarget(null);
               }

               return true;
            }
         });
         if (this.mob.getTarget() instanceof Player p && (p.isRemoved() || !p.isAlive())) {
            this.angryAt.remove(p.getUUID());
            this.mob.setTarget(null);
         }
      }
   }

   private void announce(Component msg) {
      if (this.mob.level() instanceof ServerLevel level) {
         for (ServerPlayer p : level.players()) {
            if (p.distanceToSqr(this.mob) < 2304.0) {
               p.sendSystemMessage(msg);
            }
         }
      }
   }

   public long summonsAlive() {
      return WorldEffects.now() < 0L
         ? 0L
         : this.mob.level().getEntities(this.mob, this.mob.getBoundingBox().inflate(32.0), e -> WorldEffects.isSummonOf(e, this.mob)).size();
   }
}
