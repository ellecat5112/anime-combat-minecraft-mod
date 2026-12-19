package dev.animecombat.client.vfx;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.FloatArgumentType;
import dev.animecombat.vfx.VfxCue;
import dev.animecombat.core.id.ContentId;
import net.fabricmc.fabric.api.client.command.v2.ClientCommands;
import net.fabricmc.fabric.api.client.command.v2.FabricClientCommandSource;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.Vec3;

/**
 * /vfx: comfort settings for the effects, and a preview that plays any effect on yourself.
 * <pre>
 * /vfx screen full|reduced|off   screen flashes, impact frames, speed lines
 * /vfx shake &lt;0..2&gt;              camera shake strength
 * /vfx poses on|off              cast poses
 * /vfx play &lt;namespace:path&gt;     play an effect from where you stand
 * </pre>
 */
public final class VfxCommand {
   private VfxCommand() {
   }

   public static void register(CommandDispatcher<FabricClientCommandSource> dispatcher) {
      dispatcher.register(
         ClientCommands.literal("vfx")
            .then(ClientCommands.literal("screen")
               .then(ClientCommands.literal("full").executes(c -> screen(c.getSource(), VfxSettings.Screen.FULL)))
               .then(ClientCommands.literal("reduced").executes(c -> screen(c.getSource(), VfxSettings.Screen.REDUCED)))
               .then(ClientCommands.literal("off").executes(c -> screen(c.getSource(), VfxSettings.Screen.OFF))))
            .then(ClientCommands.literal("shake")
               .then(ClientCommands.argument("strength", FloatArgumentType.floatArg(0.0F, 2.0F)).executes(c -> {
                  VfxSettings.setShake(FloatArgumentType.getFloat(c, "strength"));
                  c.getSource().sendFeedback(Component.literal("Camera shake set to " + VfxSettings.shake()));
                  return 1;
               })))
            .then(ClientCommands.literal("poses")
               .then(ClientCommands.literal("on").executes(c -> poses(c.getSource(), true)))
               .then(ClientCommands.literal("off").executes(c -> poses(c.getSource(), false))))
            .then(ClientCommands.literal("play")
               .then(ClientCommands.argument("id", com.mojang.brigadier.arguments.StringArgumentType.greedyString()).executes(c -> {
                  String raw = com.mojang.brigadier.arguments.StringArgumentType.getString(c, "id").trim();
                  Minecraft mc = Minecraft.getInstance();
                  if (mc.player == null) {
                     return 0;
                  } else {
                     ContentId id = ContentId.tryParse(raw).orElse(null);
                     if (id == null || VfxRegistry.get(id).isEmpty()) {
                        c.getSource().sendError(Component.literal("No effect called " + raw));
                        return 0;
                     } else {
                        Vec3 look = mc.player.getLookAngle();
                        VfxDispatcher.play(
                           new VfxCue(id, mc.player.getX(), mc.player.getY(), mc.player.getZ(), look.x, look.y, look.z, mc.player.getId(), -1, mc.player.getRandom().nextLong(), 1.0F)
                        );
                        return 1;
                     }
                  }
               })))
      );
   }

   private static int screen(FabricClientCommandSource src, VfxSettings.Screen s) {
      VfxSettings.setScreen(s);
      src.sendFeedback(Component.literal("Screen effects: " + s.name().toLowerCase()));
      return 1;
   }

   private static int poses(FabricClientCommandSource src, boolean on) {
      VfxSettings.setPoses(on);
      src.sendFeedback(Component.literal("Cast poses " + (on ? "on" : "off")));
      return 1;
   }
}
