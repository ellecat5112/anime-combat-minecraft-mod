package dev.animecombat.naruto;

import dev.animecombat.server.WeaponGate;
import java.util.Locale;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.entity.projectile.arrow.Arrow;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow.Pickup;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.item.Item.TooltipContext;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ClipContext.Block;
import net.minecraft.world.level.ClipContext.Fluid;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.HitResult.Type;

public class NinjaToolItem extends Item {
   private final ToolSpec spec;

   public NinjaToolItem(Properties properties, ToolSpec spec) {
      super(properties);
      this.spec = spec;
   }

   public ToolSpec spec() {
      return this.spec;
   }

   public InteractionResult use(Level level, Player player, InteractionHand hand) {
      ItemStack stack = player.getItemInHand(hand);
      ToolSpec.Kind kind = this.spec.archetype().kind;
      boolean special = kind == ToolSpec.Kind.THROWN
         || kind == ToolSpec.Kind.BOW
         || kind == ToolSpec.Kind.GUN
         || this.spec.archetype() == ToolSpec.Archetype.FAN;
      if (!special) {
         return InteractionResult.PASS;
      } else if (level.isClientSide()) {
         return InteractionResult.SUCCESS;
      } else if (player instanceof ServerPlayer sp && WeaponGate.allows(sp, stack)) {
         ServerLevel sl = sp.level();
         switch (kind) {
            case THROWN:
               this.throwTool(sl, sp, stack, hand);
               break;
            case BOW:
               this.shootArrow(sl, sp, stack, hand);
               break;
            case GUN:
               this.fireShot(sl, sp, stack, hand);
               break;
            default:
               this.gust(sl, sp, stack, hand);
         }

         return InteractionResult.SUCCESS_SERVER;
      } else {
         return InteractionResult.FAIL;
      }
   }

   public void hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
      super.hurtEnemy(stack, target, attacker);
      ElementEffects.onHit(attacker, target, this.spec.element(), this.spec.tier());
   }

   private void throwTool(ServerLevel level, ServerPlayer player, ItemStack stack, InteractionHand hand) {
      ThrownTool projectile = new ThrownTool(level, player, stack.copyWithCount(1));

      float speed = switch (this.spec.archetype()) {
         case SENBON -> 3.0F;
         case SHURIKEN -> 2.4F;
         case FUMA -> 1.6F;
         case EXPLOSIVE -> 1.2F;
         default -> 2.0F;
      };
      projectile.shootFromRotation(player, player.getXRot(), player.getYRot(), 0.0F, speed, 0.6F);
      level.addFreshEntity(projectile);
      level.playSound(
         null,
         player.getX(),
         player.getY(),
         player.getZ(),
         this.spec.archetype() == ToolSpec.Archetype.EXPLOSIVE ? SoundEvents.SNOWBALL_THROW : (SoundEvent)SoundEvents.TRIDENT_THROW.value(),
         SoundSource.PLAYERS,
         0.6F,
         1.6F + level.getRandom().nextFloat() * 0.3F
      );

      int cooldown = switch (this.spec.archetype()) {
         case SENBON, SHURIKEN -> 4;
         case FUMA -> 30;
         default -> 20;
         case KUNAI -> 8;
      };
      player.getCooldowns().addCooldown(stack, cooldown);
      if (!player.hasInfiniteMaterials()) {
         if (stack.isDamageableItem()) {
            stack.hurtAndBreak(1, player, hand);
         } else {
            stack.shrink(1);
         }
      }
   }

   private void shootArrow(ServerLevel level, ServerPlayer player, ItemStack stack, InteractionHand hand) {
      Arrow arrow = new Arrow(level, player, new ItemStack(Items.ARROW), stack);
      arrow.shootFromRotation(player, player.getXRot(), player.getYRot(), 0.0F, 3.0F, 0.5F);
      arrow.setBaseDamage(this.spec.archetype().thrown * this.spec.tierMultiplier());
      arrow.pickup = Pickup.CREATIVE_ONLY;
      if ("fire".equals(this.spec.element())) {
         arrow.igniteForSeconds(100.0F);
      }

      level.addFreshEntity(arrow);
      level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.ARROW_SHOOT, SoundSource.PLAYERS, 1.0F, 1.1F);
      player.getCooldowns().addCooldown(stack, 14);
      stack.hurtAndBreak(1, player, hand);
   }

   private void fireShot(ServerLevel level, ServerPlayer player, ItemStack stack, InteractionHand hand) {
      Vec3 eye = player.getEyePosition();
      Vec3 dir = player.getLookAngle();
      Vec3 end = eye.add(dir.scale(40.0));
      HitResult block = level.clip(new ClipContext(eye, end, Block.COLLIDER, Fluid.NONE, player));
      if (block.getType() != Type.MISS) {
         end = block.getLocation();
      }

      EntityHitResult hit = ProjectileUtil.getEntityHitResult(
         level, player, eye, end, new AABB(eye, end).inflate(1.0), e -> e instanceof LivingEntity && e != player && e.isAlive(), 0.3F
      );
      if (hit != null) {
         end = hit.getLocation();
         LivingEntity target = (LivingEntity)hit.getEntity();
         target.hurtServer(level, player.damageSources().indirectMagic(player, player), (float)(this.spec.archetype().thrown * this.spec.tierMultiplier()));
         ElementEffects.onHit(player, target, this.spec.element(), this.spec.tier());
      }

      double len = end.distanceTo(eye);

      for (double d = 1.0; d < len; d += 0.6) {
         Vec3 p = eye.add(dir.scale(d));
         level.sendParticles(
            (ParticleOptions)(this.spec.element() == null ? ParticleTypes.ELECTRIC_SPARK : ElementEffects.particle(this.spec.element())),
            p.x,
            p.y - 0.15,
            p.z,
            1,
            0.0,
            0.0,
            0.0,
            0.0
         );
      }

      level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.FIREWORK_ROCKET_BLAST, SoundSource.PLAYERS, 1.0F, 1.4F);
      player.getCooldowns().addCooldown(stack, 20);
      stack.hurtAndBreak(1, player, hand);
   }

   private void gust(ServerLevel level, ServerPlayer player, ItemStack stack, InteractionHand hand) {
      Vec3 look = player.getLookAngle();
      Vec3 eye = player.getEyePosition();
      double range = 6 + 2 * this.spec.tier();

      for (Entity e : level.getEntities(player, player.getBoundingBox().inflate(range), ex -> ex instanceof LivingEntity && ex.isAlive())) {
         Vec3 to = e.position().subtract(player.position());
         if (!(to.lengthSqr() > range * range) && !(to.normalize().dot(look) < 0.6)) {
            Vec3 push = new Vec3(look.x, 0.0, look.z).normalize().scale(1.2 + 0.4 * this.spec.tier());
            e.push(push.x, 0.35, push.z);
            if (e instanceof ServerPlayer target) {
               target.connection.send(new ClientboundSetEntityMotionPacket(target));
            }
         }
      }

      for (int i = 0; i < 24; i++) {
         Vec3 p = eye.add(look.scale(1.0 + i * 0.3))
            .add(
               (level.getRandom().nextDouble() - 0.5) * i * 0.15,
               (level.getRandom().nextDouble() - 0.5) * i * 0.1,
               (level.getRandom().nextDouble() - 0.5) * i * 0.15
            );
         level.sendParticles(ParticleTypes.GUST, p.x, p.y, p.z, 1, 0.0, 0.0, 0.0, 0.0);
      }

      level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.BREEZE_SHOOT, SoundSource.PLAYERS, 1.0F, 1.0F);
      player.getCooldowns().addCooldown(stack, 40);
      stack.hurtAndBreak(1, player, hand);
   }

   public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
      out.accept(
         Component.translatable("naruto.tool.archetype." + this.spec.archetype().key())
            .append(" · ")
            .append(Component.translatable("naruto.tool.tier." + this.spec.tier()))
            .withStyle(ChatFormatting.GRAY)
      );
      if (this.spec.element() != null) {
         out.accept(Component.translatable("naruto.tool.element." + this.spec.element()).withStyle(ChatFormatting.DARK_AQUA));
      }

      if (this.spec.archetype().kind == ToolSpec.Kind.THROWN
         || this.spec.archetype().kind == ToolSpec.Kind.GUN
         || this.spec.archetype().kind == ToolSpec.Kind.BOW
         || this.spec.archetype() == ToolSpec.Archetype.FAN) {
         out.accept(
            Component.translatable(
                  "naruto.tool.use."
                     + this.spec.archetype().kind.name().toLowerCase(Locale.ROOT)
                     + (this.spec.archetype() == ToolSpec.Archetype.FAN ? "_fan" : "")
               )
               .withStyle(ChatFormatting.DARK_GRAY)
         );
      }

      if (!this.spec.canon()) {
         out.accept(Component.translatable("naruto.tool.fanon").withStyle(new ChatFormatting[]{ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC}));
      }
   }
}
