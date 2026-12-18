package dev.animecombat.server;

import dev.animecombat.AnimeCombat;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.Map.Entry;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.golem.IronGolem;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.ClipContext.Block;
import net.minecraft.world.level.ClipContext.Fluid;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.HitResult.Type;

public final class AbilityExecutors {
   private static final Map<ContentId, AbilityExecutors.Executor> EXECUTORS = new ConcurrentHashMap<>();
   public static final ContentId NONE = id("none");
   public static final ContentId PROJECTILE = id("projectile");
   public static final ContentId DASH = id("dash");
   public static final ContentId AREA_BURST = id("area_burst");
   public static final ContentId BEAM = id("beam");
   public static final ContentId BARRAGE = id("barrage");
   public static final ContentId CONE = id("cone");
   public static final ContentId ERUPTION = id("eruption");
   public static final ContentId BLINK = id("blink");
   public static final ContentId PULL = id("pull");
   public static final ContentId FIELD = id("field");
   public static final ContentId CONSTRUCT = id("construct");
   public static final ContentId SELF = id("self");
   public static final ContentId SUMMON = id("summon");
   public static final ContentId DOMAIN = id("domain");
   public static BiConsumer<Entity, LivingEntity> SUMMON_HOOK = (e, owner) -> {};
   private static final List<AbilityExecutors.DamageModifier> DAMAGE_MODIFIERS = new CopyOnWriteArrayList<>();

   private AbilityExecutors() {
   }

   public static void addDamageModifier(AbilityExecutors.DamageModifier m) {
      DAMAGE_MODIFIERS.add(m);
   }

   public static float damage(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      double mult = 1.0;

      for (AbilityExecutors.DamageModifier m : DAMAGE_MODIFIERS) {
         mult *= m.multiplier(caster, ability);
      }

      return (float)(damage(ability, stats) * mult);
   }

   public static void register(ContentId behavior, AbilityExecutors.Executor executor) {
      EXECUTORS.put(behavior, executor);
   }

   public static boolean isRegistered(ContentId behavior) {
      return EXECUTORS.containsKey(behavior);
   }

   public static void execute(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      AbilityExecutors.Executor e = EXECUTORS.get(ability.behavior());
      if (e == null) {
         AnimeCombat.LOGGER.warn("Ability {} uses unknown behavior {}", ability.id(), ability.behavior());
         e = EXECUTORS.get(NONE);
      }

      e.execute(caster, ability, stats);
   }

   public static float damage(AbilityDef ability, StatBlock stats) {
      double base = ability.param("damage", 0.0);
      double scale = 0.0;

      for (Entry<ContentId, Integer> stat : stats.asMap().entrySet()) {
         scale += ability.param("scale_" + stat.getKey().path(), 0.0) * stat.getValue().intValue();
      }

      return (float)(base * (1.0 + scale));
   }

   private static void ray(LivingEntity caster, AbilityDef ability, StatBlock stats, boolean pierce, double width) {
      HitEffects.onSelf(caster, ability);
      Vec3 eye = caster.getEyePosition();
      Vec3 dir = caster.getLookAngle();
      AbilityExecutors.Shot shot = shoot(caster, eye, dir, ability.param("range", 24.0), pierce, width);
      float dmg = damage(caster, ability, stats);

      for (LivingEntity t : shot.hits()) {
         HitEffects.hit(caster, t, ability, dmg, eye);
      }

      double radius = ability.param("radius", 0.0);
      if (radius > 0.0) {
         for (LivingEntity e : around(caster, shot.end(), radius)) {
            if (!shot.hits().contains(e)) {
               HitEffects.hit(caster, e, ability, dmg * 0.6F, shot.end());
            }
         }
      }

      HitEffects.explodeAt(caster, ability, shot.end());
      VfxSender.send(caster, ability.vfx(), eye, dir, shot.hits().isEmpty() ? null : (Entity)shot.hits().get(0));
   }

   private static void barrage(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      int count = Math.clamp((long)ability.param("count", 5.0), 1, 24);
      double spread = ability.param("spread", 20.0);
      double range = ability.param("range", 24.0);
      float dmg = damage(caster, ability, stats);
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      LivingEntity first = null;

      for (int i = 0; i < count; i++) {
         double t = count == 1 ? 0.0 : (double)i / (count - 1) - 0.5;
         Vec3 dir = look.yRot((float)Math.toRadians(-t * spread)).xRot((float)Math.toRadians((caster.getRandom().nextDouble() - 0.5) * spread * 0.25));
         AbilityExecutors.Shot shot = shoot(caster, eye, dir, range, false, 0.4);

         for (LivingEntity h : shot.hits()) {
            HitEffects.hit(caster, h, ability, dmg, eye);
            h.setInvulnerableTime(0);
            if (first == null) {
               first = h;
            }
         }
      }

      VfxSender.send(caster, ability.vfx(), eye, look, first);
   }

   private static void cone(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      double range = ability.param("range", 7.0);
      double cos = Math.cos(Math.toRadians(ability.param("angle", 70.0) / 2.0));
      Vec3 eye = caster.getEyePosition();
      Vec3 look = caster.getLookAngle();
      float dmg = damage(caster, ability, stats);

      for (LivingEntity e : around(caster, eye, range)) {
         Vec3 to = e.getBoundingBox().getCenter().subtract(eye);
         if (to.lengthSqr() < 1.0E-4 || to.normalize().dot(look) >= cos) {
            HitEffects.hit(caster, e, ability, dmg, eye);
         }
      }

      VfxSender.send(caster, ability.vfx(), caster.position(), look, null);
   }

   private static void dash(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      Vec3 look = caster.getLookAngle();
      Vec3 flat = new Vec3(look.x, 0.0, look.z);
      if (!(flat.lengthSqr() < 1.0E-4)) {
         flat = flat.normalize();
         double distance = ability.param("distance", 6.0);
         caster.setDeltaMovement(flat.scale(distance * 0.35).add(0.0, 0.15, 0.0));
         if (caster instanceof ServerPlayer sp) {
            sp.connection.send(new ClientboundSetEntityMotionPacket(sp));
         } else {
            caster.needsSync = true;
         }

         caster.resetFallDistance();
         float dmg = damage(caster, ability, stats);
         AABB path = caster.getBoundingBox().expandTowards(flat.scale(distance)).inflate(0.5);

         for (Entity e : caster.level().getEntities(caster, path, ex -> HitEffects.canHit(caster, ex))) {
            HitEffects.hit(caster, (LivingEntity)e, ability, dmg, caster.position());
         }

         VfxSender.fromCaster(caster, ability.vfx(), null);
      }
   }

   private static void areaBurst(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      double radius = ability.param("radius", 4.0);
      float dmg = damage(caster, ability, stats);

      for (LivingEntity e : around(caster, caster.position(), radius)) {
         HitEffects.hit(caster, e, withDefault(ability, "knockback", 0.5), dmg, caster.position());
      }

      HitEffects.explodeAt(caster, ability, caster.position());
      VfxSender.fromCaster(caster, ability.vfx(), null);
   }

   private static void eruption(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      Vec3 at = targetPoint(caster, ability.param("range", 20.0));
      double radius = ability.param("radius", 3.5);
      float dmg = damage(caster, ability, stats);

      for (LivingEntity e : around(caster, at, radius)) {
         HitEffects.hit(caster, e, ability, dmg, at);
      }

      HitEffects.explodeAt(caster, ability, at);
      VfxSender.send(caster, ability.vfx(), at, new Vec3(0.0, 1.0, 0.0), null);
   }

   private static void blink(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      ServerLevel level = (ServerLevel)caster.level();
      Vec3 start = caster.position();
      Vec3 look = caster.getLookAngle();
      double distance = ability.param("distance", 10.0);
      if (ability.param("behind", 0.0) > 0.0) {
         LivingEntity t = SignatureExecutors.lookTarget(caster, distance, 0.8);
         if (t != null) {
            Vec3 back = new Vec3(t.getLookAngle().x, 0.0, t.getLookAngle().z);
            back = back.lengthSqr() < 1.0E-4 ? look.multiply(1.0, 0.0, 1.0).normalize() : back.normalize();
            Vec3 spot = t.position().subtract(back.scale(t.getBbWidth() / 2.0F + caster.getBbWidth() / 2.0F + 0.6));
            if (level.noCollision(caster, caster.getBoundingBox().move(spot.subtract(start)))) {
               VfxSender.send(caster, ability.vfx(), start, look, null);
               double dx = t.getX() - spot.x;
               double dz = t.getZ() - spot.z;
               float yaw = (float)(Mth.atan2(dz, dx) * 180.0F / (float)Math.PI) - 90.0F;
               caster.teleportTo(level, spot.x, spot.y, spot.z, Set.of(), yaw, 0.0F, true);
               caster.setYHeadRot(yaw);
               caster.resetFallDistance();
               HitEffects.hit(caster, t, ability, damage(caster, ability, stats) * 1.25F, spot);
               VfxSender.send(caster, ability.vfx(), spot, look, t);
               return;
            }
         }
      }

      Vec3 eye = caster.getEyePosition();
      HitResult block = level.clip(new ClipContext(eye, eye.add(look.scale(distance)), Block.COLLIDER, Fluid.NONE, caster));
      Vec3 end = block.getLocation().subtract(look.scale(0.8));
      Vec3 feet = new Vec3(end.x, end.y - caster.getEyeHeight() + 0.1, end.z);
      if (!level.noCollision(caster, caster.getBoundingBox().move(feet.subtract(start)))) {
         feet = start.add(0.0, 0.0, 0.0);
      }

      VfxSender.send(caster, ability.vfx(), start, look, null);
      caster.teleportTo(feet.x, feet.y, feet.z);
      caster.resetFallDistance();
      float dmg = damage(caster, ability, stats);
      if (dmg > 0.0F || !ability.option("effects", "").isEmpty()) {
         for (LivingEntity e : around(caster, feet, ability.param("radius", 2.5))) {
            HitEffects.hit(caster, e, ability, dmg, feet);
         }
      }

      VfxSender.send(caster, ability.vfx(), feet, look, null);
   }

   private static void pull(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      double radius = ability.param("radius", 8.0);
      float dmg = damage(caster, ability, stats);

      for (LivingEntity e : around(caster, caster.position(), radius)) {
         HitEffects.hit(caster, e, withDefault(ability, "pull", 1.2), dmg, caster.position());
      }

      VfxSender.fromCaster(caster, ability.vfx(), null);
   }

   private static void field(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      boolean onSelf = ability.param("on_self", 0.0) > 0.0;
      boolean follow = ability.param("follow", 0.0) > 0.0;
      Vec3 fixed = onSelf ? caster.position() : targetPoint(caster, ability.param("range", 16.0));
      double radius = ability.param("radius", 4.0);
      int interval = (int)Math.max(5.0, ability.param("interval", 20.0));
      int duration = (int)Math.max((double)interval, ability.param("duration", 100.0));
      float dmg = damage(caster, ability, stats);
      int[] pulse = new int[]{0};
      WorldEffects.repeat(duration, interval, () -> {
         if (caster.isAlive() && !caster.isRemoved()) {
            Vec3 at = follow ? caster.position() : fixed;

            for (LivingEntity e : around(caster, at, radius)) {
               HitEffects.hit(caster, e, ability, dmg, at);
               e.setInvulnerableTime(0);
            }

            if (pulse[0]++ % Math.max(1, 20 / interval) == 0) {
               VfxSender.send(caster, ability.vfx(), at, new Vec3(0.0, 1.0, 0.0), null);
            }
         }
      });
   }

   private static void construct(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      ServerLevel level = (ServerLevel)caster.level();
      BlockState state = blockState(ability.option("block", "minecraft:stone"));
      int duration = (int)ability.param("duration", 100.0);
      String shape = ability.option("shape", "wall");
      float dmg = damage(caster, ability, stats);
      Vec3 look = caster.getLookAngle();
      Vec3 flat = new Vec3(look.x, 0.0, look.z);
      if (flat.lengthSqr() < 1.0E-4) {
         flat = new Vec3(0.0, 0.0, 1.0);
      }

      flat = flat.normalize();
      Vec3 vfxAt = caster.position();
      List<LivingEntity> hits = new ArrayList<>();
      byte e = -1;
      switch (shape.hashCode()) {
         case -988208342:
            if (shape.equals("pillar")) {
               e = 2;
            }
            break;
         case -979978869:
            if (shape.equals("prison")) {
               e = 1;
            }
            break;
         case -895946451:
            if (shape.equals("spikes")) {
               e = 3;
            }
            break;
         case 3089251:
            if (shape.equals("dome")) {
               e = 0;
            }
      }

      var10_1 = switch (e) {
         case 0 -> {
            int r = (int)Math.round(ability.param("radius", 3.0));
            BlockPos c = caster.blockPosition();

            for (int x = -r; x <= r; x++) {
               for (int y = 0; y <= r; y++) {
                  for (int z = -r; z <= r; z++) {
                     double d = Math.sqrt(x * x + y * y + z * z);
                     if (d <= r + 0.5 && d >= r - 0.5) {
                        WorldEffects.placeTemporary(level, c.offset(x, y, z), state, duration);
                     }
                  }
               }
            }
         }
         case 1 -> {
            Vec3 eye = caster.getEyePosition();
            AbilityExecutors.Shot shot = shoot(caster, eye, look, ability.param("range", 16.0), false, 0.6);
            Vec3 at = shot.hits().isEmpty() ? shot.end() : shot.hits().get(0).position();
            BlockPos c = BlockPos.containing(at);

            for (int x = -1; x <= 1; x++) {
               for (int y = -1; y <= 2; y++) {
                  for (int z = -1; z <= 1; z++) {
                     if (x != 0 || z != 0 || y != 0 && y != 1) {
                        WorldEffects.placeTemporary(level, c.offset(x, y, z), state, duration);
                     }
                  }
               }
            }

            hits.addAll(shot.hits());
            yield at;
         }
         case 2, 3 -> {
            Vec3 at = targetPoint(caster, ability.param("range", 16.0));
            BlockPos c = BlockPos.containing(at);
            int height = (int)ability.param("height", 3.0);
            List<BlockPos> bases = new ArrayList<>();
            if (shape.equals("pillar")) {
               bases.add(c);
            } else {
               int r = (int)Math.max(1.0, ability.param("radius", 2.0));

               for (int i = 0; i < 8; i++) {
                  double a = i * Math.PI / 4.0;
                  bases.add(c.offset((int)Math.round(Math.cos(a) * r), 0, (int)Math.round(Math.sin(a) * r)));
               }

               bases.add(c);
            }

            for (BlockPos b : bases) {
               for (int y = 0; y < height; y++) {
                  WorldEffects.placeTemporary(level, b.above(y), state, duration);
               }
            }

            hits.addAll(around(caster, at, ability.param("radius", 2.0) + 0.8));
            yield at;
         }
         default -> {
            label175: {
               int width = (int)ability.param("width", 5.0);
               int height = (int)ability.param("height", 3.0);
               Vec3 side = new Vec3(-flat.z, 0.0, flat.x);
               Vec3 base = caster.position().add(flat.scale(ability.param("distance", 3.0)));

               for (int w = -width / 2; w <= width / 2; w++) {
                  for (int y = 0; y < height; y++) {
                     WorldEffects.placeTemporary(level, BlockPos.containing(base.add(side.scale(w))).above(y), state, duration);
                  }
               }

               hits.addAll(around(caster, base, Math.max(1.5, width / 2.0)));
               yield base;
               break label175;
            }
         }
      };

      for (LivingEntity e : hits) {
         HitEffects.hit(caster, e, withDefault(ability, "launch", shape.equals("pillar") ? 0.9 : 0.0), dmg, vfxAt);
      }

      VfxSender.send(caster, ability.vfx(), vfxAt, look, null);
   }

   private static void self(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      VfxSender.fromCaster(caster, ability.vfx(), null);
   }

   static void summon(LivingEntity caster, AbilityDef ability, StatBlock stats) {
      HitEffects.onSelf(caster, ability);
      ServerLevel level = (ServerLevel)caster.level();
      Identifier typeId = Identifier.tryParse(ability.option("entity", "minecraft:wolf"));
      EntityType<?> type = typeId == null ? null : (EntityType)BuiltInRegistries.ENTITY_TYPE.getOptional(typeId).orElse(null);
      if (type == null) {
         AnimeCombat.LOGGER.warn("Ability {} summons unknown entity {}", ability.id(), ability.option("entity", "?"));
      } else {
         int count = Math.clamp((long)ability.param("count", 1.0), 1, 6);
         int duration = (int)ability.param("duration", 400.0);
         Vec3 look = caster.getLookAngle();
         LivingEntity enemy = caster instanceof Mob m && m.getTarget() != null
            ? m.getTarget()
            : around(caster, caster.position(), 16.0)
               .stream()
               .filter(ex -> ex instanceof Enemy)
               .min(Comparator.comparingDouble(ex -> ex.distanceToSqr(caster)))
               .orElse(null);

         for (int i = 0; i < count; i++) {
            Vec3 at = caster.position().add(look.x * 2.0 + (i - count / 2.0) * 1.2, 0.2, look.z * 2.0);
            Entity e = type.create(level, EntitySpawnReason.MOB_SUMMONED);
            if (e == null) {
               return;
            }

            e.snapTo(at.x, at.y, at.z, caster.getYRot(), 0.0F);
            if (e instanceof TamableAnimal pet && caster instanceof Player owner) {
               pet.tame(owner);
            }

            if (e instanceof IronGolem golem) {
               golem.setPlayerCreated(true);
            }

            if (e instanceof Mob mob && enemy != null) {
               mob.setTarget(enemy);
            }

            double hp = ability.param("health", 0.0);
            if (hp > 0.0 && e instanceof LivingEntity le) {
               AttributeInstance attr = le.getAttribute(Attributes.MAX_HEALTH);
               if (attr != null) {
                  attr.setBaseValue(hp);
               }

               le.setHealth((float)hp);
            }

            WorldEffects.addSummon(e, caster, duration);
            SUMMON_HOOK.accept(e, caster);
            level.addFreshEntity(e);
         }

         VfxSender.fromCaster(caster, ability.vfx(), null);
      }
   }

   static AbilityExecutors.Shot shoot(LivingEntity caster, Vec3 eye, Vec3 dir, double range, boolean pierce, double width) {
      ServerLevel level = (ServerLevel)caster.level();
      Vec3 end = eye.add(dir.scale(range));
      HitResult block = level.clip(new ClipContext(eye, end, Block.COLLIDER, Fluid.NONE, caster));
      if (block.getType() != Type.MISS) {
         end = block.getLocation();
      }

      List<LivingEntity> hits = new ArrayList<>();
      if (pierce) {
         AABB box = new AABB(eye, end).inflate(width + 1.0);
         Vec3 seg = end.subtract(eye);
         double len2 = Math.max(seg.lengthSqr(), 1.0E-6);

         for (Entity e : level.getEntities(caster, box, ex -> HitEffects.canHit(caster, ex))) {
            Vec3 c = e.getBoundingBox().getCenter();
            double t = Math.clamp(c.subtract(eye).dot(seg) / len2, 0.0, 1.0);
            double reach = width + e.getBbWidth() / 2.0F;
            if (c.distanceToSqr(eye.add(seg.scale(t))) <= reach * reach) {
               hits.add((LivingEntity)e);
            }
         }

         hits.sort(Comparator.comparingDouble(ex -> ex.distanceToSqr(eye)));
      } else {
         EntityHitResult hit = ProjectileUtil.getEntityHitResult(
            level, caster, eye, end, new AABB(eye, end).inflate(1.0 + width), ex -> HitEffects.canHit(caster, ex), (float)width
         );
         if (hit != null) {
            hits.add((LivingEntity)hit.getEntity());
            end = hit.getLocation();
         }
      }

      return new AbilityExecutors.Shot(end, hits);
   }

   static Vec3 targetPoint(LivingEntity caster, double range) {
      AbilityExecutors.Shot shot = shoot(caster, caster.getEyePosition(), caster.getLookAngle(), range, false, 0.3);
      if (!shot.hits().isEmpty()) {
         return shot.hits().get(0).position();
      } else {
         Vec3 end = shot.end();
         HitResult down = caster.level().clip(new ClipContext(end, end.subtract(0.0, 6.0, 0.0), Block.COLLIDER, Fluid.NONE, caster));
         return down.getType() == Type.MISS ? end : down.getLocation();
      }
   }

   static List<LivingEntity> around(LivingEntity caster, Vec3 at, double radius) {
      Set<LivingEntity> out = new LinkedHashSet<>();

      for (Entity e : caster.level().getEntities(caster, new AABB(at, at).inflate(radius), ex -> HitEffects.canHit(caster, ex))) {
         if (e.getBoundingBox().getCenter().distanceToSqr(at) <= (radius + 0.5) * (radius + 0.5)) {
            out.add((LivingEntity)e);
         }
      }

      return new ArrayList<>(out);
   }

   static BlockState blockState(String id) {
      Identifier rl = Identifier.tryParse(id);
      net.minecraft.world.level.block.Block b = rl == null ? null : (net.minecraft.world.level.block.Block)BuiltInRegistries.BLOCK.getOptional(rl).orElse(null);
      return (b != null && b != Blocks.AIR ? b : Blocks.STONE).defaultBlockState();
   }

   static AbilityDef withDefault(AbilityDef ability, String key, double value) {
      if (value != 0.0 && !ability.params().containsKey(key)) {
         Map<String, Double> params = new HashMap<>(ability.params());
         params.put(key, value);
         return new AbilityDef(
            ability.id(),
            ability.powerId(),
            ability.display(),
            ability.requirements(),
            ability.costs(),
            ability.modeStage(),
            ability.cooldownTicks(),
            ability.behavior(),
            params,
            ability.options(),
            ability.vfx(),
            ability.unlockPath(),
            ability.tags()
         );
      } else {
         return ability;
      }
   }

   private static ContentId id(String path) {
      return ContentId.of("animecombat", path);
   }

   static {
      register(NONE, (caster, ability, stats) -> {
         HitEffects.onSelf(caster, ability);
         VfxSender.fromCaster(caster, ability.vfx(), null);
      });
      register(PROJECTILE, (c, a, s) -> ray(c, a, s, a.param("pierce", 0.0) > 0.0, a.param("width", 0.3)));
      register(BEAM, (c, a, s) -> ray(c, a, s, a.param("pierce", 1.0) > 0.0, a.param("width", 0.8)));
      register(DASH, AbilityExecutors::dash);
      register(AREA_BURST, AbilityExecutors::areaBurst);
      register(BARRAGE, AbilityExecutors::barrage);
      register(CONE, AbilityExecutors::cone);
      register(ERUPTION, AbilityExecutors::eruption);
      register(BLINK, AbilityExecutors::blink);
      register(PULL, AbilityExecutors::pull);
      register(FIELD, AbilityExecutors::field);
      register(CONSTRUCT, AbilityExecutors::construct);
      register(SELF, AbilityExecutors::self);
      register(SUMMON, AbilityExecutors::summon);
      register(DOMAIN, Domains::expand);
      SignatureExecutors.registerAll();
   }

   public interface DamageModifier {
      double multiplier(LivingEntity var1, AbilityDef var2);
   }

   @FunctionalInterface
   public interface Executor {
      void execute(LivingEntity var1, AbilityDef var2, StatBlock var3);
   }

   record Shot(Vec3 end, List<LivingEntity> hits) {
   }
}
