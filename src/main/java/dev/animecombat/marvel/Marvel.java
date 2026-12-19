package dev.animecombat.marvel;

import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatBlock;
import dev.animecombat.jjk.JjkContent;
import dev.animecombat.mecha.MechEntity;
import dev.animecombat.server.AbilityExecutors;
import dev.animecombat.server.HitEffects;
import dev.animecombat.server.VfxSender;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Marvel runtime.
 *
 * Origins: an OriginItem (Super-Soldier Serum, gamma, a radioactive spider, cosmic rays, Pym Particles...)
 * grants its power and tags the player. Holding all six Infinity Stones grants the Infinity Gauntlet power.
 * Races (mutant, Inhuman, Asgardian, Kree, Skrull, symbiote...) are framework races: data/marvel/animecombat/races.
 *
 * marvel:snap  Reality-level power (the Snap, No More Mutants, the Ultimate Nullifier). A `fraction` of the
 *              foes in `radius` turn to dust: ordinary foes vanish, the toughest (more than `threshold` x the
 *              caster's maximum health, players and bosses) take the ability's damage instead.
 */
public final class Marvel implements ModInitializer {
   public static final String NS = "marvel";
   public static final ContentId SNAP = ContentId.of(NS, "snap");
   static final String ORIGIN = "marvel_origin=";
   static final String STONE = "marvel_stone=";
   static final String GAUNTLET_POWER = "marvel:infinity_gauntlet";

   @Override
   public void onInitialize() {
      AbilityExecutors.register(SNAP, Marvel::snap);
      ServerPlayerEvents.COPY_FROM.register((oldPlayer, newPlayer, alive) -> {
         for (String t : oldPlayer.entityTags()) {
            if (t.startsWith(ORIGIN) || t.startsWith(STONE)) {
               newPlayer.addTag(t);
            }
         }
      });
   }

   static int stones(Entity e) {
      int n = 0;
      for (String t : e.entityTags()) {
         if (t.startsWith(STONE)) {
            n++;
         }
      }
      return n;
   }

   /** Six stones: the Infinity Gauntlet's power is granted on top. */
   static void checkGauntlet(ServerPlayer sp) {
      if (stones(sp) >= 6 && JjkContent.grantPower(sp, GAUNTLET_POWER)) {
         sp.sendSystemMessage(Component.translatable("marvel.stone.gauntlet").withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
      }
   }

   private static void snap(LivingEntity caster, AbilityDef a, StatBlock stats) {
      HitEffects.onSelf(caster, a);
      double r = a.param("radius", 16.0);
      double fraction = a.param("fraction", 0.5);
      double threshold = a.param("threshold", 0.6);
      float dmg = AbilityExecutors.damage(caster, a, stats);
      Vec3 at = caster.position();
      List<LivingEntity> foes = new ArrayList<>();
      for (Entity e : caster.level().getEntities(caster, new AABB(at, at).inflate(r), x -> HitEffects.canHit(caster, x))) {
         if (e instanceof LivingEntity t && e.distanceToSqr(caster) <= r * r && !(e instanceof MechEntity)) {
            foes.add(t);
         }
      }
      Collections.shuffle(foes, new java.util.Random(caster.getRandom().nextLong()));
      int n = (int)Math.ceil(foes.size() * fraction);
      int dusted = 0;
      for (int i = 0; i < n; i++) {
         LivingEntity t = foes.get(i);
         boolean tough = t instanceof Player || t.getMaxHealth() > caster.getMaxHealth() * threshold || t.entityTags().contains("animecombat_boss");
         if (t.level() instanceof ServerLevel sl) {
            sl.sendParticles(ParticleTypes.ASH, t.getX(), t.getY() + t.getBbHeight() * 0.5, t.getZ(), 60, 0.4, t.getBbHeight() * 0.4, 0.4, 0.02);
            sl.sendParticles(ParticleTypes.WHITE_ASH, t.getX(), t.getY() + t.getBbHeight() * 0.5, t.getZ(), 40, 0.5, t.getBbHeight() * 0.4, 0.5, 0.05);
         }
         if (tough) {
            if (dmg > 0) {
               HitEffects.hit(caster, t, a, dmg, at);
            }
         } else if (t.level() instanceof ServerLevel sl) {
            t.kill(sl);
            dusted++;
         }
      }
      if (caster instanceof ServerPlayer sp) {
         sp.sendOverlayMessage(Component.translatable("marvel.snap", dusted).withStyle(ChatFormatting.GOLD));
      }
      VfxSender.send(caster, a.vfx(), at, caster.getLookAngle(), foes.isEmpty() ? null : foes.get(0));
   }
}
