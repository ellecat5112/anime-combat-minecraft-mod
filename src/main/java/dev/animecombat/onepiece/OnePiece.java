package dev.animecombat.onepiece;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.mecha.MechEntity;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.HitEffects;
import dev.animecombat.server.VfxSender;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * One Piece runtime.
 *
 * Devil Fruit users: eating a fruit (DevilFruitItem) tags the player with the fruit's power. In deep
 * water a fruit user sinks and goes weak, and holding Seastone saps their strength.
 *
 * onepiece:conquerors_haki  Supreme King Haki. Every foe in `radius` whose maximum health is at most
 *                           `threshold` x the user's faints for `stun` ticks; the strong-willed are
 *                           staggered, knocked back and take the ability's damage.
 *
 * Observation Haki reuses codegeass:future_sight. Ships (ship, boat, submarine mechs) float on water:
 * see MechEntity#floatOnWater.
 */
public final class OnePiece implements ModInitializer {
   public static final String NS = "onepiece";
   public static final ContentId CONQUEROR = ContentId.of(NS, "conquerors_haki");
   private static final String USER = "onepiece_fruit_user";
   private static final String FRUIT = "onepiece_fruit=";

   @Override
   public void onInitialize() {
      AbilityExecutors.register(CONQUEROR, OnePiece::conqueror);
      ServerTickEvents.END_SERVER_TICK.register(OnePiece::tick);
      ServerPlayerEvents.COPY_FROM.register((oldPlayer, newPlayer, alive) -> {
         for (String t : oldPlayer.entityTags()) {
            if (t.equals(USER) || t.startsWith(FRUIT)) {
               newPlayer.addTag(t);
            }
         }
      });
   }

   // ------------------------------------------------------------------ Devil Fruit users

   /** The power of the fruit this player ate, or null. */
   public static String fruitOf(Entity e) {
      for (String t : e.entityTags()) {
         if (t.startsWith(FRUIT)) {
            return t.substring(FRUIT.length());
         }
      }
      return null;
   }

   static void setFruit(Entity e, String power) {
      e.addTag(USER);
      e.addTag(FRUIT + power);
   }

   private static boolean holdsSeastone(Player p) {
      for (ItemStack s : List.of(p.getMainHandItem(), p.getOffhandItem())) {
         String id = BuiltInRegistries.ITEM.getKey(s.getItem()).toString();
         if (id.equals("onepiece:seastone") || id.equals("onepiece:seastone_cuffs")) {
            return true;
         }
      }
      return false;
   }

   private static void tick(MinecraftServer server) {
      if (server.getTickCount() % 5 != 0) {
         return;
      }
      for (ServerPlayer p : server.getPlayerList().getPlayers()) {
         if (!p.entityTags().contains(USER) || p.isCreative() || p.isSpectator()) {
            continue;
         }
         boolean sea = !(p.getVehicle() instanceof MechEntity) && p.getFluidHeight(FluidTags.WATER) > 0.9;
         if (sea) {
            p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 3, false, false));
            p.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 30, 2, false, false));
            p.addEffect(new MobEffectInstance(MobEffects.MINING_FATIGUE, 30, 2, false, false));
            Vec3 v = p.getDeltaMovement();
            p.setDeltaMovement(v.x * 0.6, Math.min(v.y, 0.0) - 0.08, v.z * 0.6);
            p.needsSync = true;
            if (server.getTickCount() % 60 == 0) {
               p.sendOverlayMessage(Component.translatable("onepiece.fruit.sinking").withStyle(ChatFormatting.DARK_AQUA));
            }
         }
         if (holdsSeastone(p)) {
            p.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 30, 1, false, false));
            p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 30, 1, false, false));
         }
      }
   }

   // ------------------------------------------------------------------ Supreme King Haki

   private static void conqueror(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double r = a.param("radius", 12.0);
      double threshold = a.param("threshold", 0.3);
      int stun = (int)a.param("stun", 80.0);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      Vec3 at = caster.position();
      List<LivingEntity> hit = new ArrayList<>();
      for (Entity e : caster.level().getEntities(caster, new AABB(at, at).inflate(r), x -> HitEffects.canHit(caster, x))) {
         if (e instanceof LivingEntity t && e.distanceToSqr(caster) <= r * r && !(e instanceof MechEntity)) {
            hit.add(t);
         }
      }
      float will = caster.getMaxHealth();
      for (LivingEntity t : hit) {
         boolean weak = t.getMaxHealth() <= will * threshold && !(t instanceof Player);
         if (weak) {
            // the weak-willed black out where they stand
            t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, stun, 9, false, false), caster);
            t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, stun, 9, false, false), caster);
            t.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, stun, 0, false, false), caster);
            t.addEffect(new MobEffectInstance(MobEffects.JUMP_BOOST, stun, 128, false, false), caster);
            if (t instanceof Mob m) {
               m.setTarget(null);
               m.getNavigation().stop();
            }
            t.setDeltaMovement(Vec3.ZERO);
            t.needsSync = true;
            if (t.level() instanceof ServerLevel sl) {
               sl.sendParticles(ParticleTypes.SMOKE, t.getX(), t.getY() + t.getBbHeight(), t.getZ(), 8, 0.2, 0.1, 0.2, 0.01);
            }
         } else {
            // the strong-willed hold on, but feel the pressure
            t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, stun / 3, 2), caster);
            t.addEffect(new MobEffectInstance(MobEffects.NAUSEA, stun, 0), caster);
            if (dmg > 0) {
               HitEffects.hit(caster, t, a, dmg, at);
            }
            Vec3 away = t.position().subtract(at).multiply(1, 0, 1);
            if (away.lengthSqr() > 1.0E-4) {
               t.push(away.normalize().scale(1.2).add(0, 0.3, 0));
               t.needsSync = true;
            }
         }
      }
      if (caster instanceof ServerPlayer sp) {
         long fainted = hit.stream().filter(t -> t.getMaxHealth() <= will * threshold && !(t instanceof Player)).count();
         sp.sendOverlayMessage(Component.translatable("onepiece.haki.conqueror", caster.getDisplayName()).withStyle(ChatFormatting.DARK_RED, ChatFormatting.BOLD)
            .append(Component.literal(fainted > 0 ? "  (" + fainted + ")" : "")));
      }
      VfxSender.send(caster, a.vfx(), at, caster.getLookAngle(), hit.isEmpty() ? null : hit.get(0));
   }
}
