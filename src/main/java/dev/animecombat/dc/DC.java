package dev.animecombat.dc;

import dev.animecombat.server.CombatServer;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;

/**
 * DC runtime.
 *
 * Kryptonite: anyone holding green Kryptonite (dc:kryptonite, dc:kryptonite_shard, dc:kryptonite_spear) weakens every
 * Kryptonian within 6 blocks: players whose race is dc:kryptonian (or dc:daxamite, dc:bizarro), and every mob in the
 * #dc:kryptonians entity tag. A Kryptonian holding it themselves is hit hardest.
 *
 * Power relics (Lantern rings, the Mother Box...) are PowerRelicItem: right-click to be chosen by the relic.
 */
public final class DC implements ModInitializer {
   public static final String NS = "dc";
   private static final double RANGE = 6.0;
   private static final TagKey<EntityType<?>> KRYPTONIANS = TagKey.create(Registries.ENTITY_TYPE, Identifier.fromNamespaceAndPath(NS, "kryptonians"));
   private static final List<String> RACES = List.of("dc:kryptonian", "dc:daxamite", "dc:bizarro");
   private static final DustParticleOptions GLOW = new DustParticleOptions(0x3AF04A, 1.2F);

   @Override
   public void onInitialize() {
      ServerTickEvents.END_SERVER_TICK.register(DC::tick);
   }

   public static boolean holdsKryptonite(LivingEntity e) {
      for (ItemStack s : List.of(e.getMainHandItem(), e.getOffhandItem())) {
         if (s.isEmpty()) {
            continue;
         }
         Identifier id = BuiltInRegistries.ITEM.getKey(s.getItem());
         if (id.getNamespace().equals(NS) && id.getPath().startsWith("kryptonite")) {
            return true;
         }
      }
      return false;
   }

   public static boolean isKryptonian(LivingEntity e) {
      if (e instanceof ServerPlayer p) {
         if (!CombatServer.running()) {
            return false;
         }
         return CombatServer.get().players().get(p).slot().race().map(r -> RACES.contains(r.toString())).orElse(false);
      }
      return e.typeHolder().is(KRYPTONIANS);
   }

   private static void tick(MinecraftServer server) {
      if (server.getTickCount() % 10 != 0) {
         return;
      }
      for (ServerLevel level : server.getAllLevels()) {
         List<LivingEntity> sources = new ArrayList<>();
         for (ServerPlayer p : level.players()) {
            if (!p.isSpectator() && holdsKryptonite(p)) {
               sources.add(p);
            }
         }
         // mobs only carry it when a mob holds the item (e.g. Lex Luthor's spear); check around players to stay cheap
         for (ServerPlayer p : level.players()) {
            for (LivingEntity m : level.getEntitiesOfClass(LivingEntity.class, p.getBoundingBox().inflate(24.0),
                  x -> !(x instanceof Player) && holdsKryptonite(x))) {
               if (!sources.contains(m)) {
                  sources.add(m);
               }
            }
         }
         for (LivingEntity src : sources) {
            level.sendParticles(GLOW, src.getX(), src.getY() + 1.0, src.getZ(), 3, 0.3, 0.4, 0.3, 0.0);
            for (LivingEntity t : level.getEntitiesOfClass(LivingEntity.class, new AABB(src.position(), src.position()).inflate(RANGE),
                  x -> x.distanceToSqr(src) <= RANGE * RANGE && isKryptonian(x))) {
               if (t instanceof Player pl && (pl.isCreative() || pl.isSpectator())) {
                  continue;
               }
               int amp = t == src ? 2 : 1;
               t.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 40, amp + 1, false, true));
               t.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, amp, false, true));
               t.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 60, 0, false, false));
               t.addEffect(new MobEffectInstance(MobEffects.POISON, 40, 0, false, true));
               if (t instanceof ServerPlayer sp && server.getTickCount() % 60 == 0) {
                  sp.sendOverlayMessage(Component.translatable("dc.kryptonite.near").withStyle(ChatFormatting.GREEN));
               }
            }
         }
      }
   }
}
