package dev.animecombat.server;

import dev.animecombat.combat.CombatEngine;
import dev.animecombat.combat.CostWaiver;
import dev.animecombat.combat.CombatDenials.CombatModeOff;
import dev.animecombat.combat.CombatDenials.Cooldown;
import dev.animecombat.combat.CombatDenials.DashCooldown;
import dev.animecombat.combat.CombatDenials.NoAirMoves;
import dev.animecombat.combat.CombatDenials.Resources;
import dev.animecombat.combat.CombatEngine.Activation;
import dev.animecombat.combat.ComboTracker.Step;
import dev.animecombat.combat.ModeService.Change;
import dev.animecombat.combat.MovementRules.Move;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.content.AbilityDef;
import dev.animecombat.core.content.ModeStageDef;
import dev.animecombat.core.content.PowerDef;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.content.FightingStyleDef.Input;
import dev.animecombat.core.gate.GateResult;
import dev.animecombat.core.gate.LoadoutService;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.SlotService;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.core.unlock.UnlockResult;
import dev.animecombat.network.Payloads;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.function.BiConsumer;
import java.util.function.BiPredicate;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

public final class ServerActions {
   public static final ContentId DASH_VFX = ContentId.of("animecombat", "movement/dash");
   public static final ContentId DOUBLE_JUMP_VFX = ContentId.of("animecombat", "movement/double_jump");
   private static final double BASE_DASH_SPEED = 1.1;
   private static final double DOUBLE_JUMP_VELOCITY = 0.6;
   private static final int GUARD_TICKS = 10;
   private final CombatServer cs;
   public static BiPredicate<ServerPlayer, AbilityDef> COST_WAIVER = (p, a) -> false;
   public static BiConsumer<ServerPlayer, AbilityDef> COST_WAIVED = (p, a) -> {};

   ServerActions(CombatServer cs) {
      this.cs = cs;
   }

   private static CombatEngine engine() {
      return CombatServer.engine();
   }

   private static ProgressionEngine progression() {
      return CombatServer.progression();
   }

   private long now() {
      return this.cs.server().getTickCount();
   }

   private PlayerDataManager.PlayerData data(ServerPlayer p) {
      return this.cs.players().get(p);
   }

   private void changed(ServerPlayer p) {
      this.cs.players().markDirty(p);
      this.cs.players().sync(p);
   }

   private void stateChanged(ServerPlayer p) {
      this.cs.players().markDirty(p);
      this.cs.players().sendState(p);
   }

   private static void deny(ServerPlayer p, GateResult gate) {
      boolean spammy = gate.denials()
         .stream()
         .allMatch(d -> d instanceof Cooldown || d instanceof Resources || d instanceof DashCooldown || d instanceof NoAirMoves || d instanceof CombatModeOff);
      if (spammy) {
         PlayerDataManager.hint(p, gate.feedback());
      } else {
         PlayerDataManager.tell(p, gate.feedback());
      }
   }

   public void toggleCombatMode(ServerPlayer p) {
      PlayerDataManager.PlayerData d = this.data(p);
      boolean hadMode = d.session().mode().isPresent();
      boolean on = d.session().toggleCombatMode();
      if (hadMode && d.session().mode().isEmpty()) {
         VfxSender.sendAura(p, null);
         this.cs.players().resetHealthCheck(p);
      }

      p.sendOverlayMessage(Component.translatable(on ? "animecombat.combat_mode.on" : "animecombat.combat_mode.off"));
      this.cs.players().sendState(p);
   }

   public void useAbility(ServerPlayer p, int index) {
      PlayerDataManager.PlayerData d = this.data(p);
      Activation a = CostWaiver.with(
         ab -> COST_WAIVER.test(p, ab), () -> engine().activateBar(d.slot(), d.session(), index, this.now(), new ServerRewardSink(p))
      );
      if (!a.allowed()) {
         deny(p, a.gate());
      } else {
         a.ability().filter(ab -> COST_WAIVER.test(p, ab) && !ab.costs().amounts().isEmpty()).ifPresent(ab -> COST_WAIVED.accept(p, ab));
         AbilityExecutors.execute(p, a.ability().orElseThrow(), engine().effective(d.slot(), d.session()));
         PlayerDataManager.tell(p, a.extraFeedback());
         if (a.extraFeedback().isEmpty()) {
            this.stateChanged(p);
         } else {
            this.changed(p);
         }
      }
   }

   public void comboKey(ServerPlayer p, Payloads.ComboKey key) {
      PlayerDataManager.PlayerData d = this.data(p);
      if (!d.session().combatMode()) {
         PlayerDataManager.hint(p, new CombatModeOff().feedback());
      } else {
         switch (key) {
            case HEAVY:
               Step step = this.comboInput(p, Input.HEAVY);
               MeleeHooks.heavyStrike(p, step);
               break;
            case GUARD:
               d.guardUntil = this.now() + 10L;
               this.comboInput(p, Input.GUARD);
               break;
            case GUARD_HOLD:
               d.guardUntil = this.now() + 10L;
         }
      }
   }

   public void movement(ServerPlayer p, Payloads.Movement m) {
      PlayerDataManager.PlayerData d = this.data(p);
      if (!p.isSpectator() && !p.isPassenger() && !p.getAbilities().flying) {
         switch (m.kind()) {
            case DASH: {
               boolean airborne = !p.onGround();
               List<Feedback> questFeedback = new ArrayList<>();
               Move move = engine().dash(d.slot(), d.session(), this.now(), airborne, new ServerRewardSink(p), questFeedback);
               if (!move.allowed()) {
                  deny(p, move.gate());
                  return;
               }

               this.questFeedback(p, questFeedback);

               Vec3 dir = dashDirection(p, m.forward(), m.strafe());
               double speed = 1.1 * move.distanceMultiplier();
               p.setDeltaMovement(dir.scale(speed).add(0.0, airborne ? 0.05 : 0.1, 0.0));
               p.resetFallDistance();
               p.connection.send(new ClientboundSetEntityMotionPacket(p));
               VfxSender.send(p, DASH_VFX, p.position(), dir, null);
               break;
            }
            case DOUBLE_JUMP: {
               if (p.onGround()) {
                  return;
               }

               Move move = engine().doubleJump(d.slot(), d.session(), this.now());
               if (!move.allowed()) {
                  deny(p, move.gate());
                  return;
               }

               Vec3 v = p.getDeltaMovement();
               p.setDeltaMovement(v.x, 0.6 * move.distanceMultiplier(), v.z);
               p.resetFallDistance();
               p.connection.send(new ClientboundSetEntityMotionPacket(p));
               VfxSender.send(p, DOUBLE_JUMP_VFX, p.position(), new Vec3(0.0, 1.0, 0.0), null);
            }
         }

         this.stateChanged(p);
      }
   }

   static Vec3 dashDirection(ServerPlayer p, float forward, float strafe) {
      if (Math.abs(forward) < 0.001 && Math.abs(strafe) < 0.001) {
         Vec3 look = p.getLookAngle();
         Vec3 flat = new Vec3(look.x, 0.0, look.z);
         return flat.lengthSqr() < 1.0E-4 ? Vec3.ZERO : flat.normalize();
      } else {
         float yaw = p.getYRot() * (float) (Math.PI / 180.0);
         double sin = Mth.sin(yaw);
         double cos = Mth.cos(yaw);
         Vec3 dir = new Vec3(strafe * cos - forward * sin, 0.0, forward * cos + strafe * sin);
         return dir.lengthSqr() < 1.0E-4 ? Vec3.ZERO : dir.normalize();
      }
   }

   public void modeAction(ServerPlayer p, Payloads.ModeOp op) {
      PlayerDataManager.PlayerData d = this.data(p);
      switch (op) {
         case ADVANCE:
            if (this.tryUltimate(p)) {
               return;
            }

            this.entered(p, engine().advanceMode(d.slot(), d.session(), this.now(), new ServerRewardSink(p)));
            break;
         case TRANSFORM:
            this.entered(p, engine().transform(d.slot(), d.session(), this.now(), new ServerRewardSink(p)));
            break;
         case EXIT:
            engine().exitMode(d.session(), this.now()).ifPresent(ended -> {
               PlayerDataManager.hint(p, ended.feedback());
               VfxSender.sendAura(p, null);
               this.cs.players().resetHealthCheck(p);
               this.stateChanged(p);
            });
      }
   }

   private void entered(ServerPlayer p, Change c) {
      PlayerDataManager.PlayerData d = this.data(p);
      if (!c.allowed()) {
         deny(p, c.gate());
      } else {
         PlayerDataManager.tell(p, c.feedback());
         ModeStageDef stage = c.entered().orElseThrow();
         VfxSender.fromCaster(p, stage.enterVfx(), null);
         VfxSender.sendAura(p, d.session().mode().orElse(null));
         this.cs.players().resetHealthCheck(p);
         this.changed(p);
      }
   }

   /** Races tab: pick a race, or pick which of the race's transformation lines the Transform key enters. */
   public void raceAction(ServerPlayer p, Payloads.RaceAction a) {
      PlayerDataManager.PlayerData d = this.data(p);
      CharacterSlot slot = d.slot();
      var reg = engine().registry();
      Optional<ContentId> id = ContentId.tryParse(a.id());
      switch (a.op()) {
         case CHOOSE: {
            var race = id.flatMap(reg::race).orElse(null);
            if (race == null || race.hidden()) {
               PlayerDataManager.logUnknown("race", a.id());
               return;
            }

            if (slot.race().map(race.id()::equals).orElse(false)) {
               return;
            }

            this.setRace(p, race.id());
            p.sendSystemMessage(Component.translatable("animecombat.race.chosen", Races.name(race)).withStyle(net.minecraft.ChatFormatting.GOLD));
            break;
         }
         case SELECT_FORM: {
            if (a.id().isEmpty()) {
               slot.setTransformation(null);
            } else {
               boolean ok = id.isPresent() && slot.race().flatMap(reg::race).map(r -> r.allows(id.get())).orElse(false);
               if (!ok) {
                  PlayerDataManager.logUnknown("transformation", a.id());
                  return;
               }

               slot.setTransformation(id.get());
            }

            this.dropInvalidMode(p);
            break;
         }
         case CLEAR:
            this.setRace(p, null);
      }

      this.changed(p);
   }

   /** Sets (or clears) the active slot's race: swaps the racial powers and drops a transformation the new race cannot use. */
   public void setRace(ServerPlayer p, ContentId raceId) {
      PlayerDataManager.PlayerData d = this.data(p);
      CharacterSlot slot = d.slot();
      var reg = engine().registry();
      slot.race().flatMap(reg::race).ifPresent(old -> {
         for (ContentId pw : old.powers()) {
            slot.removeUnlock(UnlockTarget.power(pw));
            if (slot.loadout().power().map(pw::equals).orElse(false)) {
               slot.equipPower(null);
            }
         }
      });
      slot.setRace(raceId);
      slot.setTransformation(null);
      reg.race(raceId == null ? ContentId.of("animecombat", "none") : raceId).ifPresent(race -> {
         for (ContentId pw : race.powers()) {
            if (reg.power(pw).isPresent()) {
               slot.addUnlock(UnlockTarget.power(pw));
            }
         }

         race.transformations().stream().filter(t -> reg.power(t).isPresent()).findFirst().ifPresent(slot::setTransformation);
      });
      PlayerDataManager.tell(p, progression().loadout().revalidate(slot));
      this.dropInvalidMode(p);
      Races.applyEffects(p, slot);
      this.cs.players().resetHealthCheck(p);
   }

   private void dropInvalidMode(ServerPlayer p) {
      PlayerDataManager.PlayerData d = this.data(p);
      d.session().mode().ifPresent(m -> {
         if (!engine().gate().modePowerValid(d.slot(), m.power())) {
            engine().exitMode(d.session(), this.now());
            VfxSender.sendAura(p, null);
            this.cs.players().resetHealthCheck(p);
         }
      });
   }

   private boolean tryUltimate(ServerPlayer p) {
      PlayerDataManager.PlayerData d = this.data(p);
      PowerDef power = d.slot().loadout().power().flatMap(engine().registry()::power).orElse(null);
      if (power != null && power.modes().isEmpty()) {
         AbilityDef ultimate = power.abilities().stream().filter(ax -> ax.tags().contains("animecombat:ultimate")).findFirst().orElse(null);
         if (ultimate == null) {
            return false;
         } else {
            Activation a = CostWaiver.with(
               ab -> COST_WAIVER.test(p, ab), () -> engine().activateAbility(d.slot(), d.session(), ultimate.id(), this.now(), new ServerRewardSink(p))
            );
            if (!a.allowed()) {
               deny(p, a.gate());
               return true;
            } else {
               if (COST_WAIVER.test(p, ultimate) && !ultimate.costs().amounts().isEmpty()) {
                  COST_WAIVED.accept(p, ultimate);
               }

               AbilityExecutors.execute(p, ultimate, engine().effective(d.slot(), d.session()));
               PlayerDataManager.tell(p, a.extraFeedback());
               this.changed(p);
               return true;
            }
         }
      } else {
         return false;
      }
   }

   public void burnout(ServerPlayer p, int ticks) {
      PlayerDataManager.PlayerData d = this.data(p);
      d.slot().loadout().power().flatMap(engine().registry()::power).ifPresent(power -> {
         for (AbilityDef a : power.abilities()) {
            if (d.session().cooldownRemaining(a.id(), this.now()) < ticks) {
               d.session().startCooldown(a.id(), this.now(), ticks);
            }
         }
      });
      this.stateChanged(p);
   }

   public boolean useCatalystItem(ServerPlayer p, ContentId catalyst) {
      UnlockResult r = progression().useCatalyst(this.data(p).slot(), catalyst, new ServerRewardSink(p));
      PlayerDataManager.tell(p, r.feedback());
      if (r.success()) {
         this.changed(p);
      }

      boolean consumable = engine().registry().catalyst(catalyst).map(c -> c.consumable()).orElse(false);
      return r.consumeCatalyst() && consumable;
   }

   public void slotAction(ServerPlayer p, Payloads.SlotAction a) {
      PlayerDataManager.PlayerData d = this.data(p);
      SlotService slots = progression().slots();
      int before = d.profile().activeIndex();
      CharacterSlot activeBefore = d.slot();

      Outcome o = switch (a.op()) {
         case CREATE -> slots.create(d.profile(), a.name());
         case SWITCH -> slots.switchTo(d.profile(), a.index());
         case DELETE -> slots.delete(d.profile(), a.index());
         case RESET -> slots.reset(d.profile(), a.index());
         case RENAME -> slots.rename(d.profile(), a.index(), a.name());
      };
      PlayerDataManager.tell(p, o.feedback());
      if (o.success()) {
         boolean activeChanged = d.slot() != activeBefore
            || d.profile().activeIndex() != before
            || a.op() == Payloads.SlotOp.RESET && a.index() == d.profile().activeIndex();
         if (activeChanged) {
            this.cs.players().resetSession(p);
            PlayerDataManager.tell(p, progression().loadout().revalidate(d.slot()));
         }

         this.changed(p);
      }
   }

   public void loadoutAction(ServerPlayer p, Payloads.LoadoutAction a) {
      PlayerDataManager.PlayerData d = this.data(p);
      CharacterSlot slot = d.slot();
      LoadoutService loadout = progression().loadout();
      Optional<ContentId> id = ContentId.tryParse(a.id());

      Outcome o = switch (a.op()) {
         case EQUIP_POWER -> (Outcome)id.<Outcome>map(x -> loadout.equipPower(slot, x)).orElse(null);
         case UNEQUIP_POWER -> loadout.unequipPower(slot);
         case EQUIP_STYLE -> (Outcome)id.<Outcome>map(x -> loadout.equipStyle(slot, x)).orElse(null);
         case UNEQUIP_STYLE -> loadout.unequipStyle(slot);
         case BIND_ABILITY -> loadout.bindAbility(slot, a.index(), a.id().isEmpty() ? null : id.orElse(null));
      };
      if (o == null) {
         PlayerDataManager.logUnknown("id", a.id());
      } else {
         PlayerDataManager.tell(p, o.feedback());
         if (o.success()) {
            this.changed(p);
         }
      }
   }

   public void allocateStat(ServerPlayer p, String stat, int points) {
      Optional<ContentId> id = ContentId.tryParse(stat);
      if (!id.isEmpty() && points > 0 && points <= 1000) {
         Outcome o = progression().allocateStat(this.data(p).slot(), id.get(), points, new ServerRewardSink(p));
         PlayerDataManager.tell(p, o.feedback());
         if (o.success()) {
            this.cs.players().resetHealthCheck(p);
            this.changed(p);
         }
      }
   }

   public void questAction(ServerPlayer p, Payloads.QuestAction a) {
      Optional<ContentId> id = ContentId.tryParse(a.quest());
      if (!id.isEmpty()) {
         CharacterSlot slot = this.data(p).slot();
         ServerRewardSink sink = new ServerRewardSink(p);

         Outcome o = switch (a.op()) {
            case ACCEPT -> {
               if (!engine().registry().questAllowedForRace(id.get(), slot.race().orElse(null))) {
                  p.sendSystemMessage(Component.translatable("animecombat.race.quest_locked", Races.racesFor(engine().registry(), id.get()))
                     .withStyle(net.minecraft.ChatFormatting.RED));
                  yield null;
               }

               yield progression().quests().accept(slot, id.get(), sink);
            }
            case ABANDON -> progression().quests().abandon(slot, id.get());
            case CLAIM -> progression().quests().claim(slot, id.get(), sink);
         };
         if (o != null) {
            PlayerDataManager.tell(p, o.feedback());
            if (o.success()) {
               this.changed(p);
            }
         }
      }
   }

   public boolean grant(ServerPlayer p, List<UnlockTarget> targets) {
      boolean any = false;

      for (UnlockTarget t : targets) {
         UnlockResult r = progression().grant(this.data(p).slot(), t, new ServerRewardSink(p));
         PlayerDataManager.tell(p, r.feedback());
         any |= r.success();
      }

      if (any) {
         this.changed(p);
      }

      return any;
   }

   public CharacterSlot activeSlot(ServerPlayer p) {
      return this.data(p).slot();
   }

   public void refresh(ServerPlayer p) {
      this.changed(p);
   }

   public Step comboInput(ServerPlayer p, Input input) {
      PlayerDataManager.PlayerData d = this.data(p);
      List<Feedback> fb = new ArrayList<>();
      Step step = engine().comboInput(d.slot(), d.session(), input, this.now(), new ServerRewardSink(p), fb);
      this.questFeedback(p, fb);
      return step;
   }

   private void questFeedback(ServerPlayer p, List<Feedback> fb) {
      if (!fb.isEmpty()) {
         PlayerDataManager.tell(p, fb);
         this.changed(p);
      }
   }

   public void questEvent(ServerPlayer p, QuestEvent event) {
      List<Feedback> fb = progression().postQuestEvent(this.data(p).slot(), event, new ServerRewardSink(p));
      if (!fb.isEmpty()) {
         PlayerDataManager.tell(p, fb);
         this.changed(p);
      }
   }

   public void milestone(ServerPlayer p, Milestone milestone) {
      List<Feedback> fb = progression().recordMilestone(this.data(p).slot(), milestone, new ServerRewardSink(p));
      if (!fb.isEmpty()) {
         PlayerDataManager.tell(p, fb);
         this.changed(p);
      }
   }
}
