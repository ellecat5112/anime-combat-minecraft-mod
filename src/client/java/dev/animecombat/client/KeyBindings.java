package dev.animecombat.client;

import dev.animecombat.AnimeCombat;
import dev.animecombat.client.screen.PlayerMenuScreen;
import dev.animecombat.network.Payloads;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.KeyMapping.Category;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.phys.Vec2;

public final class KeyBindings {
   private static final Category CATEGORY = Category.register(AnimeCombat.id("controls"));
   public static KeyMapping toggleCombat;
   public static KeyMapping openMenu;
   public static final KeyMapping[] ABILITIES = new KeyMapping[4];
   public static KeyMapping heavy;
   public static KeyMapping dash;
   public static KeyMapping guard;
   public static KeyMapping mode;
   public static KeyMapping modeExit;
   public static KeyMapping transform;
   private static boolean jumpWasDown;

   private KeyBindings() {
   }

   static void register() {
      toggleCombat = key("toggle_combat", 21);
      openMenu = key("open_menu", 14);
      int[] abilityKeys = new int[]{29, 27, 6, 25};

      for (int i = 0; i < ABILITIES.length; i++) {
         ABILITIES[i] = key("ability_" + (i + 1), abilityKeys[i]);
      }

      heavy = key("heavy", 10);
      dash = key("dash", 226);
      guard = key("guard", 5);
      mode = key("mode", 28);
      modeExit = key("mode_exit", 11);
      transform = key("transform", 13);
   }

   private static KeyMapping key(String name, int code) {
      return KeyMappingHelper.registerKeyMapping(new KeyMapping("key.animecombat." + name, code, CATEGORY));
   }

   static void tick(Minecraft client) {
      if (client.player != null) {
         while (toggleCombat.consumeClick()) {
            ClientNetworking.send(new Payloads.ToggleCombatMode());
         }

         while (openMenu.consumeClick()) {
            client.gui.setScreen(new PlayerMenuScreen());
         }

         for (int i = 0; i < ABILITIES.length; i++) {
            while (ABILITIES[i].consumeClick()) {
               ClientNetworking.send(new Payloads.UseAbility(i));
            }
         }

         while (heavy.consumeClick()) {
            ClientNetworking.send(new Payloads.ComboInput(Payloads.ComboKey.HEAVY));
         }

         while (dash.consumeClick()) {
            Vec2 move = client.player.input.getMoveVector();
            ClientNetworking.send(new Payloads.Movement(Payloads.MoveKind.DASH, move.y, move.x));
         }

         while (mode.consumeClick()) {
            ClientNetworking.send(new Payloads.ModeAction(Payloads.ModeOp.ADVANCE));
         }

         while (transform.consumeClick()) {
            ClientNetworking.send(new Payloads.ModeAction(Payloads.ModeOp.TRANSFORM));
         }

         while (modeExit.consumeClick()) {
            ClientNetworking.send(new Payloads.ModeAction(Payloads.ModeOp.EXIT));
         }

         tickDoubleJump(client);

         while (guard.consumeClick()) {
            ClientNetworking.send(new Payloads.ComboInput(Payloads.ComboKey.GUARD));
         }

         if (guard.isDown() && client.player.tickCount % 5 == 0 && ClientState.combatMode()) {
            ClientNetworking.send(new Payloads.ComboInput(Payloads.ComboKey.GUARD_HOLD));
         }
      }
   }

   private static void tickDoubleJump(Minecraft client) {
      LocalPlayer player = client.player;
      boolean down = client.options.keyJump.isDown();
      boolean pressed = down && !jumpWasDown;
      jumpWasDown = down;
      if (pressed && ClientState.combatMode() && ClientState.airJumpsLeft() > 0) {
         if (!player.onGround()
            && !player.isInWater()
            && !player.isInLava()
            && !player.onClimbable()
            && !player.getAbilities().flying
            && !player.isPassenger()
            && !player.isFallFlying()) {
            ClientNetworking.send(new Payloads.Movement(Payloads.MoveKind.DOUBLE_JUMP, 0.0F, 0.0F));
         }
      }
   }
}
