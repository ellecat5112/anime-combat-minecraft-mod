package dev.animecombat.server;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import com.mojang.brigadier.tree.LiteralCommandNode;
import dev.animecombat.bridge.Ids;
import dev.animecombat.bridge.Texts;
import dev.animecombat.combat.CombatEngine;
import dev.animecombat.core.ProgressionEngine;
import dev.animecombat.core.content.Lockable;
import dev.animecombat.core.content.UnlockTarget;
import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.id.ContentType;
import dev.animecombat.core.progression.Milestone;
import dev.animecombat.core.progression.MilestoneKind;
import dev.animecombat.core.quest.ObjectiveTypes;
import dev.animecombat.core.quest.QuestEvent;
import dev.animecombat.core.result.Outcome;
import dev.animecombat.core.registry.ContentRegistry;
import dev.animecombat.core.slot.CharacterSlot;
import dev.animecombat.core.slot.PlayerProfile;
import dev.animecombat.core.text.Feedback;
import dev.animecombat.item.ModItems;
import dev.animecombat.network.Payloads;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Set;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.stream.Stream;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.commands.arguments.IdentifierArgument;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.arguments.selector.EntitySelector;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.permissions.Permissions;
import net.minecraft.server.permissions.PermissionCheck.Require;
import net.minecraft.util.Prediction;

public final class AnimeCombatCommands {
   private AnimeCombatCommands() {
   }

   public static void register(CommandDispatcher<CommandSourceStack> d) {
      LiteralCommandNode<CommandSourceStack> root = d.register(build("animecombat"));
      d.register((LiteralArgumentBuilder)Commands.literal("ac").redirect(root));
   }

   private static LiteralArgumentBuilder<CommandSourceStack> build(String name) {
      Predicate<CommandSourceStack> gm = Commands.hasPermission(new Require(Permissions.COMMANDS_GAMEMASTER));
      return (LiteralArgumentBuilder<CommandSourceStack>)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)Commands.literal(
                                                   name
                                                )
                                                .then(Commands.literal("combat").executes(c -> {
                                                   CombatServer.get().actions().toggleCombatMode(((CommandSourceStack)c.getSource()).getPlayerOrException());
                                                   return 1;
                                                })))
                                             .then(slotCommands()))
                                          .then(
                                             ((LiteralArgumentBuilder)Commands.literal("catalyst").requires(gm))
                                                .then(
                                                   Commands.argument("targets", EntityArgument.players())
                                                      .then(
                                                         Commands.argument("catalyst", IdentifierArgument.id())
                                                            .suggests(ids(e -> e.registry().catalysts().stream().map(x -> x.id())))
                                                            .executes(
                                                               c -> forEach(
                                                                  c,
                                                                  p -> CombatServer.progression()
                                                                     .useCatalyst(slot(p), id(c, "catalyst"), new ServerRewardSink(p))
                                                                     .feedback()
                                                               )
                                                            )
                                                      )
                                                )
                                          ))
                                       .then(
                                          ((LiteralArgumentBuilder)Commands.literal("givecatalyst").requires(gm))
                                             .then(
                                                Commands.argument("targets", EntityArgument.players())
                                                   .then(
                                                      ((RequiredArgumentBuilder)Commands.argument("catalyst", IdentifierArgument.id())
                                                            .suggests(ids(e -> e.registry().catalysts().stream().map(x -> x.id())))
                                                            .executes(c -> giveCatalyst(c, 1)))
                                                         .then(
                                                            Commands.argument("count", IntegerArgument.integer(1, 64))
                                                               .executes(c -> giveCatalyst(c, IntegerArgument.getInteger(c, "count")))
                                                         )
                                                   )
                                             )
                                       ))
                                    .then(lockCommand("unlock", true, gm)))
                                 .then(lockCommand("lock", false, gm)))
                              .then(
                                 ((LiteralArgumentBuilder)Commands.literal("unlockall").requires(gm))
                                    .then(Commands.argument("targets", EntityArgument.players()).executes(c -> forEach(c, p -> {
                                       ProgressionEngine e = CombatServer.progression();
                                       List<UnlockTarget> all = new ArrayList<>();

                                       for (ContentType t : ContentType.values()) {
                                          if (t.lockable()) {
                                             e.registry().lockables(t).forEach(l -> all.add(l.target()));
                                          }
                                       }

                                       return e.unlocks().unlockAll(slot(p), all).feedback();
                                    })))
                              ))
                           .then(
                              ((LiteralArgumentBuilder)Commands.literal("stat").requires(gm))
                                 .then(
                                    Commands.argument("targets", EntityArgument.players())
                                       .then(
                                          Commands.argument("stat", IdentifierArgument.id())
                                             .suggests(ids(e -> e.registry().stats().stream().map(x -> x.id())))
                                             .then(
                                                Commands.argument("value", IntegerArgument.integer(0))
                                                   .executes(
                                                      c -> forEach(
                                                         c,
                                                         p -> {
                                                            Outcome o = CombatServer.progression()
                                                               .statService()
                                                               .setBase(slot(p), id(c, "stat"), IntegerArgument.getInteger(c, "value"));
                                                            return o.success()
                                                               ? o.plus(CombatServer.progression().quests().refreshStatObjectives(slot(p), new ServerRewardSink(p))).feedback()
                                                               : o.feedback();
                                                         }
                                                      )
                                                   )
                                             )
                                       )
                                 )
                           ))
                        .then(
                           ((LiteralArgumentBuilder)Commands.literal("points").requires(gm))
                              .then(
                                 Commands.argument("targets", EntityArgument.players())
                                    .then(
                                       Commands.argument("amount", IntegerArgument.integer(1))
                                          .executes(
                                             c -> forEach(
                                                c,
                                                p -> CombatServer.progression()
                                                   .statService()
                                                   .grantPoints(slot(p), IntegerArgument.getInteger(c, "amount"))
                                                   .feedback()
                                             )
                                          )
                                    )
                              )
                        ))
                     .then(
                        ((LiteralArgumentBuilder)Commands.literal("buff").requires(gm))
                           .then(
                              Commands.argument("targets", EntityArgument.players())
                                 .then(
                                    Commands.argument("buff", IdentifierArgument.id())
                                       .suggests(ids(e -> e.registry().buffs().stream().map(x -> x.id())))
                                       .executes(
                                          c -> forEach(
                                             c,
                                             p -> CombatServer.progression().applyBuff(slot(p), id(c, "buff"), "command", new ServerRewardSink(p)).feedback()
                                          )
                                       )
                                 )
                           )
                     ))
                  .then(
                     ((LiteralArgumentBuilder)Commands.literal("quest").requires(gm))
                        .then(
                           Commands.literal("trigger")
                              .then(
                                 Commands.argument("targets", EntityArgument.players())
                                    .then(
                                       ((RequiredArgumentBuilder)Commands.argument("trigger", StringArgument.word()).executes(c -> trigger(c, 1)))
                                          .then(
                                             Commands.argument("amount", IntegerArgument.integer(1))
                                                .executes(c -> trigger(c, IntegerArgument.getInteger(c, "amount")))
                                          )
                                    )
                              )
                        )
                  ))
               .then(milestoneCommand(gm)))
            .then(
               ((LiteralArgumentBuilder)Commands.literal("resource").requires(gm))
                  .then(Commands.literal("fill").then(Commands.argument("targets", EntityArgument.players()).executes(c -> forEach(c, p -> {
                     PlayerDataManager.PlayerData d = CombatServer.get().players().get(p);
                     CombatServer.progression().resources().fillAll(d.slot(), CombatServer.engine().effective(d.slot(), d.session()));
                     return List.of(Feedback.success("animecombat.command.resources_filled"));
                  }))))
            ))
         .then(
            ((LiteralArgumentBuilder)Commands.literal("content").requires(gm))
               .executes(
                  c -> {
                     ContentRegistry reg = CombatServer.engine().registry();
                     ((CommandSourceStack)c.getSource())
                        .sendSuccess(
                           () -> Component.literal(
                              String.format(
                                 "Anime Combat content: %d stats, %d resources, %d powers, %d abilities, %d mode stages, %d styles, %d weapons, %d catalysts, %d quests, %d questlines, %d bosses, %d structures, %d crafts, %d buffs",
                                 reg.stats().size(),
                                 reg.resources().size(),
                                 reg.powers().size(),
                                 reg.abilities().size(),
                                 reg.modes().size(),
                                 reg.styles().size(),
                                 reg.weapons().size(),
                                 reg.catalysts().size(),
                                 reg.quests().size(),
                                 reg.questlines().size(),
                                 reg.bosses().size(),
                                 reg.structures().size(),
                                 reg.crafts().size(),
                                 reg.buffs().size()
                              )
                           ),
                           false
                        );
                     return reg.size();
                  }
               )
         );
   }

   private static LiteralArgumentBuilder<CommandSourceStack> slotCommands() {
      return (LiteralArgumentBuilder<CommandSourceStack>)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)Commands.literal(
                        "slot"
                     )
                     .then(Commands.literal("list").executes(c -> {
                        ServerPlayer p = ((CommandSourceStack)c.getSource()).getPlayerOrException();
                        PlayerProfile profile = CombatServer.get().players().get(p).profile();

                        for (int i = 0; i < profile.slots().size(); i++) {
                           CharacterSlot s = profile.slots().get(i);
                           String mark = i == profile.activeIndex() ? " *" : "";
                           int idx = i + 1;
                           ((CommandSourceStack)c.getSource()).sendSuccess(() -> Component.literal(idx + ". " + s.name() + mark), false);
                        }

                        return profile.slots().size();
                     })))
                  .then(
                     ((LiteralArgumentBuilder)Commands.literal("create").executes(c -> slot(c, Payloads.SlotOp.CREATE, 0, "")))
                        .then(
                           Commands.argument("name", StringArgument.greedyString())
                              .executes(c -> slot(c, Payloads.SlotOp.CREATE, 0, StringArgument.getString(c, "name")))
                        )
                  ))
               .then(indexed("switch", Payloads.SlotOp.SWITCH)))
            .then(indexed("delete", Payloads.SlotOp.DELETE)))
         .then(indexed("reset", Payloads.SlotOp.RESET));
   }

   private static LiteralArgumentBuilder<CommandSourceStack> indexed(String name, Payloads.SlotOp op) {
      return (LiteralArgumentBuilder<CommandSourceStack>)Commands.literal(name)
         .then(Commands.argument("slot", IntegerArgument.integer(1)).executes(c -> slot(c, op, IntegerArgument.getInteger(c, "slot") - 1, "")));
   }

   private static int slot(CommandContext<CommandSourceStack> c, Payloads.SlotOp op, int index, String name) throws CommandSyntaxException {
      CombatServer.get().actions().slotAction(((CommandSourceStack)c.getSource()).getPlayerOrException(), new Payloads.SlotAction(op, index, name));
      return 1;
   }

   private static LiteralArgumentBuilder<CommandSourceStack> lockCommand(String name, boolean unlock, Predicate<CommandSourceStack> gm) {
      LiteralArgumentBuilder<CommandSourceStack> cmd = (LiteralArgumentBuilder<CommandSourceStack>)Commands.literal(name).requires(gm);
      RequiredArgumentBuilder<CommandSourceStack, EntitySelector> targets = Commands.argument("targets", EntityArgument.players());

      for (ContentType type : ContentType.values()) {
         if (type.lockable()) {
            targets.then(
               Commands.literal(type.serialName())
                  .then(
                     Commands.argument("id", IdentifierArgument.id())
                        .suggests(ids(e -> e.registry().lockables(type).stream().map(Lockable::id)))
                        .executes(c -> forEach(c, p -> {
                           UnlockTarget t = new UnlockTarget(type, id(c, "id"));
                           if (unlock) {
                              return CombatServer.progression().grant(slot(p), t, new ServerRewardSink(p)).feedback();
                           } else {
                              List<UnlockTarget> removed = CombatServer.progression().unlocks().revoke(slot(p), t);
                              return removed.stream().map(r -> Feedback.warning("animecombat.feedback.unlock.locked", r.type(), r.id())).toList();
                           }
                        }))
                  )
            );
         }
      }

      return (LiteralArgumentBuilder<CommandSourceStack>)cmd.then(targets);
   }

   private static LiteralArgumentBuilder<CommandSourceStack> milestoneCommand(Predicate<CommandSourceStack> gm) {
      RequiredArgumentBuilder<CommandSourceStack, EntitySelector> targets = Commands.argument("targets", EntityArgument.players());

      for (MilestoneKind kind : MilestoneKind.values()) {
         targets.then(
            Commands.literal(kind.serialName())
               .then(
                  Commands.argument("id", IdentifierArgument.id())
                     .suggests(ids(e -> e.registry().milestoneDefs().stream().filter(m -> m.kind() == kind).map(m -> m.id())))
                     .executes(
                        c -> forEach(
                           c,
                           p -> {
                              Milestone m = new Milestone(kind, id(c, "id"));
                              return !CombatServer.engine().registry().milestoneExists(m)
                                 ? List.of(Feedback.error("animecombat.feedback.unknown_content", kind.contentType(), m.id().toString()))
                                 : CombatServer.progression().recordMilestone(slot(p), m, new ServerRewardSink(p));
                           }
                        )
                     )
               )
         );
      }

      return (LiteralArgumentBuilder<CommandSourceStack>)((LiteralArgumentBuilder)Commands.literal("milestone").requires(gm)).then(targets);
   }

   private static int giveCatalyst(CommandContext<CommandSourceStack> c, int count) throws CommandSyntaxException {
      ContentId id = id(c, "catalyst");
      if (CombatServer.engine().registry().catalyst(id).isEmpty()) {
         ((CommandSourceStack)c.getSource()).sendFailure(Component.translatable("animecombat.command.unknown_catalyst", new Object[]{id.toString()}));
         return 0;
      } else {
         for (ServerPlayer p : EntityArgument.getPlayers(c, "targets")) {
            if (!p.getInventory().add(ModItems.catalystStack(id, count))) {
               p.drop(ModItems.catalystStack(id, count), false, Prediction.SERVER_ONLY);
            }
         }

         return 1;
      }
   }

   private static int trigger(CommandContext<CommandSourceStack> c, int amount) throws CommandSyntaxException {
      String target = StringArgument.getString(c, "trigger");

      for (ServerPlayer p : EntityArgument.getPlayers(c, "targets")) {
         CombatServer.get().actions().questEvent(p, new QuestEvent(ObjectiveTypes.TRIGGER, target, Set.of(), amount));
      }

      return 1;
   }

   private static int forEach(CommandContext<CommandSourceStack> c, Function<ServerPlayer, List<Feedback>> action) throws CommandSyntaxException {
      Collection<ServerPlayer> players = EntityArgument.getPlayers(c, "targets");
      ContentRegistry reg = CombatServer.engine().registry();

      for (ServerPlayer p : players) {
         List<Feedback> fb = action.apply(p);
         fb.forEach(
            f -> ((CommandSourceStack)c.getSource()).sendSuccess(() -> Component.literal(p.getPlainTextName() + ": ").append(Texts.feedback(f, reg)), false)
         );
         CombatServer.get().players().markDirty(p);
         CombatServer.get().players().resetHealthCheck(p);
         CombatServer.get().players().sync(p);
      }

      return players.size();
   }

   private static CharacterSlot slot(ServerPlayer p) {
      return CombatServer.get().players().get(p).slot();
   }

   private static ContentId id(CommandContext<CommandSourceStack> c, String arg) {
      return Ids.toCore(IdentifierArgument.getId(c, arg));
   }

   private static SuggestionProvider<CommandSourceStack> ids(Function<CombatEngine, Stream<ContentId>> source) {
      return SuggestionProviders.serverOnly(
         (server, ctx, builder) -> {
            String rem = builder.getRemainingLowerCase();
            source.apply(CombatServer.engine())
               .map(ContentId::toString)
               .filter(s -> s.startsWith(rem) || s.substring(s.indexOf(58) + 1).startsWith(rem))
               .forEach(builder::suggest);
            return builder.buildFuture();
         }
      );
   }
}
