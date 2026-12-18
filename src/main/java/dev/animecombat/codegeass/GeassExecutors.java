package dev.animecombat.codegeass;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.HitEffects;
import dev.animecombat.server.VfxSender;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * The Geass powers and the Code, as ability behaviours any pack can use:
 *
 * codegeass:absolute_obedience  Lelouch. Eye contact with one target, once per target ever. option "order":
 *                               obey (a mob fights for you for `duration` ticks), die, stop, sleep, forget
 * codegeass:memory_rewrite      Charles. Everyone in `radius` forgets who they were fighting.
 * codegeass:time_freeze         Rolo. Everything in `radius` stops for `duration`; it strains the user's heart (`strain`).
 * codegeass:mind_read           Mao. Reads every mind in `radius`: they glow, and attacks from them miss for `duration`.
 * codegeass:future_sight        Bismarck. Sees the next `dodges` attacks coming for `duration`.
 * codegeass:geass_canceller     Jeremiah. Breaks every Geass and effect in `radius`.
 * codegeass:code                C.C. / V.V. The Code of immortality: death is refused `lives` times for `duration`.
 */
public final class GeassExecutors {
   public static final ContentId OBEDIENCE = ContentId.of("codegeass", "absolute_obedience");
   public static final ContentId MEMORY = ContentId.of("codegeass", "memory_rewrite");
   public static final ContentId TIME_FREEZE = ContentId.of("codegeass", "time_freeze");
   public static final ContentId MIND_READ = ContentId.of("codegeass", "mind_read");
   public static final ContentId FUTURE = ContentId.of("codegeass", "future_sight");
   public static final ContentId CANCELLER = ContentId.of("codegeass", "geass_canceller");
   public static final ContentId CODE = ContentId.of("codegeass", "code");
   private static final String GEASSED = "codegeass_geassed";
   private static final DustParticleOptions RED = new DustParticleOptions(0xE01030, 1.2F);

   /** commanded mob -> (commander, until game time) */
   private static final Map<UUID, Command> COMMANDS = new ConcurrentHashMap<>();
   /** entity -> dodges left and until when */
   private static final Map<UUID, Dodge> DODGES = new ConcurrentHashMap<>();
   /** entity -> lives left and until when */
   private static final Map<UUID, Dodge> CODES = new ConcurrentHashMap<>();

   record Command(UUID commander, long until) {
   }

   record Dodge(int left, long until, boolean fromReader, UUID onlyFrom) {
   }

   private GeassExecutors() {
   }

   public static void register() {
      AbilityExecutors.register(OBEDIENCE, GeassExecutors::obedience);
      AbilityExecutors.register(MEMORY, GeassExecutors::memory);
      AbilityExecutors.register(TIME_FREEZE, GeassExecutors::timeFreeze);
      AbilityExecutors.register(MIND_READ, GeassExecutors::mindRead);
      AbilityExecutors.register(FUTURE, GeassExecutors::futureSight);
      AbilityExecutors.register(CANCELLER, GeassExecutors::canceller);
      AbilityExecutors.register(CODE, GeassExecutors::code);
      ServerTickEvents.END_SERVER_TICK.register(GeassExecutors::tick);
      ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> {
         if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            return true;
         }
         Dodge d = DODGES.get(entity.getUUID());
         if (d == null || d.left() <= 0 || entity.level().getGameTime() > d.until() || source.getEntity() == null) {
            return true;
         }
         if (d.fromReader() && entity.getRandom().nextFloat() > 0.6F) {
            return true;
         }
         DODGES.put(entity.getUUID(), new Dodge(d.left() - 1, d.until(), d.fromReader(), null));
         if (entity.level() instanceof ServerLevel sl) {
            sl.sendParticles(ParticleTypes.ENCHANTED_HIT, entity.getX(), entity.getY() + 1.0, entity.getZ(), 8, 0.4, 0.6, 0.4, 0.1);
            Entity src = source.getEntity();
            Vec3 away = entity.position().subtract(src.position()).multiply(1, 0, 1);
            Vec3 side = away.lengthSqr() < 1.0E-4 ? Vec3.ZERO : new Vec3(-away.z, 0, away.x).normalize().scale(entity.getRandom().nextBoolean() ? 0.6 : -0.6);
            entity.setDeltaMovement(entity.getDeltaMovement().add(side));
            entity.needsSync = true;
            sl.playSound(null, entity.blockPosition(), SoundEvents.PLAYER_ATTACK_NODAMAGE, SoundSource.PLAYERS, 1.0F, 1.4F);
         }
         return false;
      });
      ServerLivingEntityEvents.ALLOW_DEATH.register((entity, source, amount) -> {
         Dodge c = CODES.get(entity.getUUID());
         if (c == null || c.left() <= 0 || entity.level().getGameTime() > c.until() || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            return true;
         }
         CODES.put(entity.getUUID(), new Dodge(c.left() - 1, c.until(), false, null));
         entity.setHealth(entity.getMaxHealth() * 0.4F);
         entity.removeAllEffects();
         entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 2));
         entity.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 60, 3));
         if (entity.level() instanceof ServerLevel sl) {
            sl.sendParticles(RED, entity.getX(), entity.getY() + 1.6, entity.getZ(), 60, 0.4, 0.5, 0.4, 0.0);
            sl.playSound(null, entity.blockPosition(), SoundEvents.TOTEM_USE, SoundSource.PLAYERS, 1.0F, 0.6F);
         }
         tell(entity, Component.translatable("codegeass.geass.code_revive").withStyle(ChatFormatting.DARK_RED, ChatFormatting.BOLD));
         return false;
      });
   }

   // ------------------------------------------------------------------ helpers

   private static List<LivingEntity> around(LivingEntity caster, Vec3 at, double r) {
      List<LivingEntity> out = new ArrayList<>();
      for (Entity e : caster.level().getEntities(caster, new AABB(at, at).inflate(r), x -> HitEffects.canHit(caster, x))) {
         if (e.getBoundingBox().getCenter().distanceToSqr(at) <= (r + 0.5) * (r + 0.5)) {
            out.add((LivingEntity)e);
         }
      }
      return out;
   }

   /** The living thing the caster looks straight at (eye contact). */
   private static LivingEntity gaze(LivingEntity caster, double range) {
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      if (caster instanceof Mob m && m.getTarget() != null && m.getTarget().distanceTo(caster) <= range) {
         return m.getTarget();
      }
      LivingEntity best = null;
      double bestDot = 0.97;
      for (LivingEntity e : around(caster, eye, range)) {
         Vec3 to = e.getEyePosition().subtract(eye);
         double dot = to.normalize().dot(look);
         if (dot > bestDot && caster.hasLineOfSight(e)) {
            bestDot = dot;
            best = e;
         }
      }
      return best;
   }

   private static void tell(LivingEntity e, Component c) {
      if (e instanceof ServerPlayer p) {
         p.sendOverlayMessage(c);
      }
   }

   private static void sigil(LivingEntity e) {
      if (e.level() instanceof ServerLevel sl) {
         Vec3 eye = e.getEyePosition();
         for (int i = 0; i < 16; i++) {
            double a = i * Math.PI / 8;
            sl.sendParticles(RED, eye.x + Math.cos(a) * 0.6, eye.y + 0.2, eye.z + Math.sin(a) * 0.6, 1, 0, 0, 0, 0);
         }
         sl.sendParticles(RED, eye.x, eye.y, eye.z, 12, 0.15, 0.15, 0.15, 0.0);
      }
   }

   // ------------------------------------------------------------------ behaviours

   private static void obedience(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double range = a.param("range", 20.0);
      LivingEntity t = gaze(caster, range);
      VfxSender.send(caster, a.vfx(), caster.getEyePosition(), caster.getLookAngle(), t);
      sigil(caster);
      if (t == null) {
         tell(caster, Component.translatable("codegeass.geass.no_eye_contact").withStyle(ChatFormatting.GRAY));
         return;
      }
      if (t.entityTags().contains(GEASSED) && a.param("repeat", 0.0) <= 0.0) {
         tell(caster, Component.translatable("codegeass.geass.once", t.getDisplayName()).withStyle(ChatFormatting.RED));
         return;
      }
      String order = a.option("order", "obey");
      int duration = (int)a.param("duration", 400.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      boolean strong = t.getMaxHealth() > Math.max(60.0, caster.getMaxHealth() * 3.0);
      t.addTag(GEASSED);
      sigil(t);
      t.addEffect(new MobEffectInstance(MobEffects.GLOWING, Math.min(duration, 200), 0), caster);
      if (caster.level() instanceof ServerLevel sl) {
         sl.playSound(null, t.blockPosition(), SoundEvents.ILLUSIONER_CAST_SPELL, SoundSource.PLAYERS, 1.2F, 0.6F);
      }
      Component said = Component.translatable("codegeass.geass.order." + order);
      tell(caster, Component.translatable("codegeass.geass.commanded", t.getDisplayName(), said).withStyle(ChatFormatting.RED));
      tell(t, Component.translatable("codegeass.geass.you_obey", said).withStyle(ChatFormatting.DARK_RED, ChatFormatting.BOLD));
      switch (order) {
         case "die" -> {
            if (t instanceof Mob && !strong) {
               t.hurtServer((ServerLevel)t.level(), t.damageSources().indirectMagic(caster, caster), Float.MAX_VALUE / 4);
            } else {
               HitEffects.hit(caster, t, a, Math.max(dmg, 20.0F) * 2.0F, caster.getEyePosition());
               t.addEffect(new MobEffectInstance(MobEffects.WITHER, 160, 2), caster);
            }
         }
         case "stop" -> {
            t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, duration / (strong ? 3 : 1), 9), caster);
            t.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, duration / (strong ? 3 : 1), 4), caster);
            t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, duration / (strong ? 3 : 1), 4), caster);
         }
         case "sleep" -> {
            t.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, duration, 0), caster);
            t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, duration, 6), caster);
            if (t instanceof Mob m) {
               m.setTarget(null);
            }
         }
         case "forget" -> forget(caster, t, duration);
         default -> {
            if (t instanceof Mob m) {
               COMMANDS.put(m.getUUID(), new Command(caster.getUUID(), caster.level().getGameTime() + duration / (strong ? 2 : 1)));
               m.setTarget(null);
            } else {
               t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, duration / 3, 4), caster);
               t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, duration / 3, 2), caster);
               t.addEffect(new MobEffectInstance(MobEffects.NAUSEA, duration / 3, 0), caster);
            }
         }
      }
   }

   private static void forget(LivingEntity caster, LivingEntity t, int duration) {
      if (t instanceof Mob m) {
         m.setTarget(null);
         m.setLastHurtByMob(null);
      }
      t.addEffect(new MobEffectInstance(MobEffects.NAUSEA, duration, 0), caster);
      t.addEffect(new MobEffectInstance(MobEffects.DARKNESS, duration / 2, 0), caster);
      t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, duration / 2, 2), caster);
   }

   private static void memory(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double r = a.param("radius", 8.0);
      int duration = (int)a.param("duration", 160.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      sigil(caster);
      List<LivingEntity> hit = around(caster, caster.position(), r);
      for (LivingEntity t : hit) {
         forget(caster, t, duration);
         if (dmg > 0) {
            HitEffects.hit(caster, t, a, dmg, caster.position());
         }
      }
      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), hit.isEmpty() ? null : hit.get(0));
   }

   private static void timeFreeze(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double r = a.param("radius", 7.0);
      int duration = (int)a.param("duration", 80.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      sigil(caster);
      List<LivingEntity> hit = around(caster, caster.position(), r);
      for (LivingEntity t : hit) {
         t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, duration, 9, false, false), caster);
         t.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, duration, 9, false, false), caster);
         t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, duration, 9, false, false), caster);
         t.addEffect(new MobEffectInstance(MobEffects.JUMP_BOOST, duration, 128, false, false), caster);
         t.setDeltaMovement(Vec3.ZERO);
         t.needsSync = true;
         if (t instanceof Mob m) {
            m.getNavigation().stop();
         }
         if (dmg > 0) {
            HitEffects.hit(caster, t, a, dmg, caster.position());
         }
      }
      caster.addEffect(new MobEffectInstance(MobEffects.SPEED, duration, 2), caster);
      double strain = a.param("strain", 3.0);
      if (strain > 0 && caster.getHealth() > strain + 1 && caster.level() instanceof ServerLevel sl) {
         caster.hurtServer(sl, caster.damageSources().magic(), (float)strain);
         tell(caster, Component.translatable("codegeass.geass.heart_strain").withStyle(ChatFormatting.DARK_PURPLE));
      }
      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), hit.isEmpty() ? null : hit.get(0));
   }

   private static void mindRead(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double r = a.param("radius", 16.0);
      int duration = (int)a.param("duration", 300.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      sigil(caster);
      List<LivingEntity> hit = around(caster, caster.position(), r);
      for (LivingEntity t : hit) {
         t.addEffect(new MobEffectInstance(MobEffects.GLOWING, duration, 0), caster);
         if (dmg > 0) {
            HitEffects.hit(caster, t, a, dmg, caster.position());
            t.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 120, 0), caster);
         }
      }
      DODGES.put(caster.getUUID(), new Dodge((int)a.param("dodges", 12.0), caster.level().getGameTime() + duration, true, null));
      tell(caster, Component.translatable("codegeass.geass.minds", hit.size()).withStyle(ChatFormatting.RED));
      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), hit.isEmpty() ? null : hit.get(0));
   }

   private static void futureSight(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      int duration = (int)a.param("duration", 300.0);
      sigil(caster);
      DODGES.put(caster.getUUID(), new Dodge((int)a.param("dodges", 6.0), caster.level().getGameTime() + duration, false, null));
      caster.addEffect(new MobEffectInstance(MobEffects.SPEED, duration, 1), caster);
      caster.addEffect(new MobEffectInstance(MobEffects.STRENGTH, duration, (int)a.param("strength", 1.0)), caster);
      tell(caster, Component.translatable("codegeass.geass.future").withStyle(ChatFormatting.RED));
      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), null);
   }

   private static void canceller(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double r = a.param("radius", 10.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      List<LivingEntity> all = new ArrayList<>();
      for (Entity e : caster.level().getEntities(caster, caster.getBoundingBox().inflate(r), x -> x instanceof LivingEntity)) {
         all.add((LivingEntity)e);
      }
      all.add(caster);
      for (LivingEntity t : all) {
         boolean foe = HitEffects.canHit(caster, t);
         COMMANDS.remove(t.getUUID());
         if (foe) {
            DODGES.remove(t.getUUID());
            CODES.remove(t.getUUID());
            t.getActiveEffects().stream().filter(e -> e.getEffect().value().isBeneficial()).map(MobEffectInstance::getEffect).toList().forEach(t::removeEffect);
            if (dmg > 0) {
               HitEffects.hit(caster, t, a, dmg, caster.position());
            }
         } else {
            t.getActiveEffects().stream().filter(e -> !e.getEffect().value().isBeneficial()).map(MobEffectInstance::getEffect).toList().forEach(t::removeEffect);
         }
         t.removeTag(GEASSED);
      }
      if (caster.level() instanceof ServerLevel sl) {
         sl.sendParticles(ParticleTypes.END_ROD, caster.getX(), caster.getY() + 1, caster.getZ(), 40, r * 0.3, 0.5, r * 0.3, 0.2);
      }
      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), null);
   }

   private static void code(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      int duration = (int)a.param("duration", 1200.0);
      CODES.put(caster.getUUID(), new Dodge((int)a.param("lives", 1.0), caster.level().getGameTime() + duration, false, null));
      caster.addEffect(new MobEffectInstance(MobEffects.REGENERATION, Math.min(duration, 400), (int)a.param("regen", 1.0)), caster);
      sigil(caster);
      tell(caster, Component.translatable("codegeass.geass.code").withStyle(ChatFormatting.DARK_RED));
      VfxSender.send(caster, a.vfx(), caster.position(), caster.getLookAngle(), null);
   }

   /** Grants the Code to a mob for its whole life (immortal characters). */
   public static void bestowCode(LivingEntity e, int lives) {
      CODES.put(e.getUUID(), new Dodge(lives, Long.MAX_VALUE, false, null));
   }

   // ------------------------------------------------------------------ commanded mobs

   private static void tick(MinecraftServer server) {
      if (server.getTickCount() % 10 != 0 || COMMANDS.isEmpty()) {
         return;
      }
      long now = server.overworld().getGameTime();
      COMMANDS.entrySet().removeIf(en -> {
         for (ServerLevel level : server.getAllLevels()) {
            if (level.getEntity(en.getKey()) instanceof Mob m && m.isAlive()) {
               if (now > en.getValue().until()) {
                  m.setTarget(null);
                  return true;
               }
               Entity boss = level.getEntity(en.getValue().commander());
               LivingEntity cur = m.getTarget();
               if (cur == null || cur == boss || boss != null && (cur.isAlliedTo(boss) || boss.isAlliedTo(cur))) {
                  LivingEntity next = null;
                  double best = 24 * 24;
                  for (Entity e : level.getEntities(m, m.getBoundingBox().inflate(16), x -> x instanceof LivingEntity le && le.isAlive() && x != boss
                     && !x.isSpectator() && !(x instanceof ServerPlayer) && (boss == null || !x.isAlliedTo(boss)) && !COMMANDS.containsKey(x.getUUID()))) {
                     double d = e.distanceToSqr(m);
                     if (d < best && (e instanceof net.minecraft.world.entity.monster.Enemy || e instanceof Mob mm && mm.getTarget() == boss)) {
                        best = d;
                        next = (LivingEntity)e;
                     }
                  }
                  m.setTarget(next);
               }
               if (m.tickCount % 20 == 0) {
                  level.sendParticles(RED, m.getX(), m.getEyeY() + 0.3, m.getZ(), 3, 0.2, 0.1, 0.2, 0.0);
               }
               return false;
            }
         }
         return true;
      });
   }

   /** Commanded mobs never hurt their commander. */
   public static boolean commandedBy(Entity mob, Entity commander) {
      Command c = COMMANDS.get(mob.getUUID());
      return c != null && commander != null && c.commander().equals(commander.getUUID());
   }
}
