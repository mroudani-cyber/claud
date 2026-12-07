package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.reflect.TypeToken;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.Map.Entry;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.class_5250;
import net.minecraft.server.MinecraftServer;

final class Campaign {
   private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
   private static Map<String, Campaign.P> PLAYERS = new HashMap<>();
   static Map<String, String> WORLD = new LinkedHashMap<>();
   private static Path file;
   private static boolean building;
   static final Map<UUID, Campaign.Job> MAIN = new HashMap<>();
   static final Map<UUID, Campaign.Job> SIDE = new HashMap<>();
   static final Map<UUID, Campaign.Job> OFFER = new HashMap<>();
   static long ticks;

   private Campaign() {
   }

   static void load(MinecraftServer var0) {
      file = var0.method_27050(class_5218.field_24188).resolve("data").resolve("unstablesmp_campaign.json");

      try {
         if (Files.exists(file)) {
            JsonObject var1 = (JsonObject)GSON.fromJson(Files.readString(file), JsonObject.class);
            PLAYERS = (Map<String, Campaign.P>)GSON.fromJson(var1.get("players"), (new TypeToken<Map<String, Campaign.P>>() {}).getType());
            WORLD = (Map<String, String>)GSON.fromJson(var1.get("world"), (new TypeToken<LinkedHashMap<String, String>>() {}).getType());
         }
      } catch (Exception var2) {
         UnstableSmp.LOG.warn("[Campaign] could not read {}: {}", file, var2.toString());
      }

      if (PLAYERS == null) {
         PLAYERS = new HashMap<>();
      }

      if (WORLD == null) {
         WORLD = new LinkedHashMap<>();
      }
   }

   static void save() {
      if (file != null) {
         try {
            JsonObject var0 = new JsonObject();
            var0.add("players", GSON.toJsonTree(PLAYERS));
            var0.add("world", GSON.toJsonTree(WORLD));
            Files.createDirectories(file.getParent());
            Files.writeString(file, GSON.toJson(var0));
         } catch (Exception var1) {
            UnstableSmp.LOG.warn("[Campaign] save failed: {}", var1.toString());
         }
      }
   }

   static Campaign.P state(class_3222 var0) {
      return PLAYERS.computeIfAbsent(var0.method_5667().toString(), var0x -> new Campaign.P());
   }

   static void rep(class_3222 var0, String var1, int var2) {
      Campaign.P var3 = state(var0);
      var3.rep.merge(var1, var2, Integer::sum);
   }

   static int rep(class_3222 var0, String var1) {
      return state(var0).rep.getOrDefault(var1, 0);
   }

   static void note(class_3222 var0, String var1) {
      Campaign.P var2 = state(var0);
      var2.log.add(var1);

      while (var2.log.size() > 40) {
         var2.log.remove(0);
      }

      Chronicle.write("people", var0.method_7334().name(), String.join(" ", var2.log.subList(Math.max(0, var2.log.size() - 6), var2.log.size())), false);
      DirectorTools.event("story: " + var0.method_7334().name() + " " + var1);
      Brain.poke();
   }

   static void decide(String var0, String var1, String var2) {
      WORLD.put(var0, var1);
      Chronicle.history(var2);
      DirectorTools.event("world decision: " + var0 + " = " + var1 + " (" + var2 + ")");
      save();
   }

   static class_243 spawnCastle(MinecraftServer var0) {
      class_2338 var1 = var0.method_74945().comp_4915().comp_2208();
      return new class_243(var1.method_10263() + 0.5, var1.method_10264(), var1.method_10260() + 0.5);
   }

   static class_243 place(MinecraftServer var0, String var1, class_243 var2, double var3) {
      String var5 = "place:" + var1;
      String var6 = WORLD.get(var5);
      class_3218 var7 = var0.method_30002();
      if (var6 != null) {
         String[] var14 = var6.split(",");
         double var9 = Double.parseDouble(var14[0]);
         double var11 = Double.parseDouble(var14[1]);
         var7.method_8497((int)Math.floor(var9) >> 4, (int)Math.floor(var11) >> 4);
         class_243 var13 = FfaLife.ground(var7, var9, var11);
         return var13 != null ? var13 : new class_243(var9, var7.method_8615(), var11);
      } else {
         class_243 var8 = open(var7, var2, var3, var3 * 0.25);
         if (var8 == null) {
            var8 = new class_243(var2.field_1352 + var3, var2.field_1351, var2.field_1350);
         }

         WORLD.put(var5, (int)var8.field_1352 + "," + (int)var8.field_1350);
         Chronicle.write("places", var1, var1 + " at " + (int)var8.field_1352 + "," + (int)var8.field_1350, false);
         save();
         return var8;
      }
   }

   static class_243 open(class_3218 var0, class_243 var1, double var2, double var4) {
      double var6 = FfaLife.R.nextDouble() * Math.PI * 2.0;

      for (int var8 = 0; var8 < 32; var6 += 2.39996) {
         double var9 = var2 + (FfaLife.R.nextDouble() - 0.5) * 2.0 * var4;
         double var11 = var1.field_1352 + Math.cos(var6) * var9;
         double var13 = var1.field_1350 + Math.sin(var6) * var9;
         var0.method_8497((int)Math.floor(var11) >> 4, (int)Math.floor(var13) >> 4);
         class_243 var15 = FfaLife.ground(var0, var11, var13);
         if (var15 != null) {
            return var15;
         }

         var8++;
      }

      return null;
   }

   static class_243 nutopia(MinecraftServer var0) {
      boolean var1 = !WORLD.containsKey("place:Nutopia");
      class_243 var2 = place(var0, "Nutopia", spawnCastle(var0), 520.0);
      if (false) { // no made-up Nutopia: only a real build belongs there
         building = true;
         int var3 = (int)Math.floor(var2.field_1352);
         int var4 = (int)Math.floor(var2.field_1350);
         String var5 = var3 - 12 + " " + (var4 - 12) + " " + (var3 + 12) + " " + (var4 + 12);
         FfaLife.cmd(var0, "execute in minecraft:overworld run forceload add " + var5);
         FfaLife.later(
            var0,
            40,
            () -> {
               buildCamp(var0, var2);
               boolean var5x = var0.method_30002()
                  .method_8320(new class_2338(var3 - 9, (int)Math.floor(var2.field_1351), var4))
                  .method_26204()
                  .toString()
                  .contains("spruce_log");
               if (var5x) {
                  WORLD.put("built:Nutopia", "1");
                  save();
               }

               FfaLife.cmd(var0, "execute in minecraft:overworld run forceload remove " + var5);
               building = false;
            }
         );
      }

      return var2;
   }

   static void buildCamp(MinecraftServer var0, class_243 var1) {
      if (true) {
         return;
      }

      int var2 = (int)Math.floor(var1.field_1352);
      int var3 = (int)Math.floor(var1.field_1351);
      int var4 = (int)Math.floor(var1.field_1350);
      String var5 = "execute in minecraft:overworld run ";
      FfaLife.cmd(
         var0,
         var5 + "fill " + (var2 - 9) + " " + var3 + " " + (var4 - 9) + " " + (var2 + 9) + " " + (var3 + 3) + " " + (var4 + 9) + " minecraft:spruce_log hollow"
      );
      FfaLife.cmd(var0, var5 + "fill " + (var2 - 8) + " " + var3 + " " + (var4 - 8) + " " + (var2 + 8) + " " + (var3 + 4) + " " + (var4 + 8) + " minecraft:air");
      FfaLife.cmd(
         var0,
         var5 + "fill " + (var2 - 8) + " " + (var3 - 1) + " " + (var4 - 8) + " " + (var2 + 8) + " " + (var3 - 1) + " " + (var4 + 8) + " minecraft:coarse_dirt"
      );
      FfaLife.cmd(
         var0, var5 + "fill " + (var2 - 9) + " " + (var3 + 4) + " " + (var4 - 9) + " " + (var2 + 9) + " " + (var3 + 4) + " " + (var4 + 9) + " minecraft:air"
      );
      FfaLife.cmd(var0, var5 + "fill " + (var2 - 1) + " " + var3 + " " + (var4 - 9) + " " + (var2 + 1) + " " + (var3 + 2) + " " + (var4 - 9) + " minecraft:air");
      FfaLife.cmd(var0, var5 + "fill " + (var2 - 1) + " " + var3 + " " + (var4 + 9) + " " + (var2 + 1) + " " + (var3 + 2) + " " + (var4 + 9) + " minecraft:air");
      FfaLife.cmd(var0, var5 + "fill " + (var2 - 9) + " " + var3 + " " + (var4 - 1) + " " + (var2 - 9) + " " + (var3 + 2) + " " + (var4 + 1) + " minecraft:air");
      FfaLife.cmd(var0, var5 + "fill " + (var2 + 9) + " " + var3 + " " + (var4 - 1) + " " + (var2 + 9) + " " + (var3 + 2) + " " + (var4 + 1) + " minecraft:air");
      FfaLife.cmd(var0, var5 + "setblock " + var2 + " " + var3 + " " + var4 + " minecraft:campfire");
      int[][] var6 = new int[][]{{-5, -5}, {5, -5}, {-5, 5}, {5, 5}};

      for (int[] var10 : var6) {
         FfaLife.cmd(var0, var5 + "setblock " + (var2 + var10[0]) + " " + var3 + " " + (var4 + var10[1]) + " minecraft:white_wool");
         FfaLife.cmd(var0, var5 + "setblock " + (var2 + var10[0]) + " " + (var3 + 1) + " " + (var4 + var10[1]) + " minecraft:lantern");
      }

      FfaLife.cmd(var0, var5 + "setblock " + (var2 - 2) + " " + (var3 + 4) + " " + (var4 - 9) + " minecraft:light_blue_wall_banner[facing=north]");
      FfaLife.cmd(var0, var5 + "setblock " + (var2 + 2) + " " + (var3 + 4) + " " + (var4 - 9) + " minecraft:light_blue_wall_banner[facing=north]");
   }

   static String npc(MinecraftServer var0, class_243 var1, String var2, String var3, String[] var4, String var5) {
      class_3218 var6 = var0.method_30002();
      String var7 = var2 != null ? var2 : FfaLife.name("Knight");
      if (var0.method_3760().method_14566(var7) != null) {
         FfaLife.TITLES.put(var7, var3);
         return var7;
      } else {
         class_243 var8 = FfaLife.ground(var6, var1.field_1352, var1.field_1350);
         if (var8 == null) {
            var8 = open(var6, var1, 3.0, 2.0);
         }

         if (var8 != null && FfaLife.spawn(var0, var6, var7, var8, FfaLife.real(var0, var4, FfaLife.soldier(var5)))) {
            FfaLife.TITLES.put(var7, var3);
            Director.hold(var7);
            return var7;
         } else {
            return null;
         }
      }
   }

   static String[] kitsOf(String var0) {
      return FfaLife.troop(FfaLife.tagOf(var0));
   }

   static class_3222 bot(MinecraftServer var0, String var1) {
      return var1 == null ? null : Director.bot(var0, var1);
   }

   static boolean dead(MinecraftServer var0, String var1) {
      class_3222 var2 = bot(var0, var1);
      return var2 == null || var2.method_6032() <= 0.0F;
   }

   static double dist(class_3222 var0, class_243 var1) {
      return Math.hypot(var0.method_23317() - var1.field_1352, var0.method_23321() - var1.field_1350);
   }

   static class_243 pos(class_3222 var0) {
      return new class_243(var0.method_23317(), var0.method_23318(), var0.method_23321());
   }

   static void goal(class_3222 var0, String var1, String var2, class_243 var3) {
      Goals.set(var0, var1, var2, var3 == null ? null : (int)Math.floor(var3.field_1352), var3 == null ? null : (int)Math.floor(var3.field_1350), "story");
   }

   static void tell(class_3222 var0, String var1, class_124 var2) {
      var0.method_64398(Txt.text(var1, var2));
   }

   static void banner(class_3222 var0, String var1, String var2) {
      Missions.title(List.of(var0), Txt.text(var1, class_124.field_1065), Txt.text(var2, class_124.field_1080), 70);
      tell(var0, "§6§l" + var1 + " §7" + var2, class_124.field_1065);
   }

   static long talk(MinecraftServer var0, String[][] var1) {
      long var2 = 0L;

      for (String[] var7 : var1) {
         String var8 = var7[0];
         String var9 = var7[1];
         FfaLife.later(var0, (int)var2, () -> {
            if (var8.startsWith("~")) {
               class_3222 var3 = var0.method_3760().method_14566(var8.substring(1));
               if (var3 != null) {
                  tell(var3, var9, class_124.field_1080);
               }
            } else {
               Director.speak(var0, var8, var9);
            }
         });
         var2 += 30 + Math.min(50, var9.length() / 2);
      }

      return var2;
   }

   static void face(MinecraftServer var0, List<String> var1, String var2) {
      for (String var4 : var1) {
         Director.look(var4, var2);
      }
   }

   static void give(MinecraftServer var0, class_3222 var1, String var2, int var3) {
      FfaLife.cmd(var0, "give " + var1.method_7334().name() + " " + var2 + " " + var3);
   }

   static void tick(MinecraftServer var0) {
      ticks++;
      if (ticks % 10L == 0L && SmpConfig.get().campaign) {
         for (class_3222 var2 : var0.method_3760().method_14571()) {
            if (!Bots.isBot(var0, var2.method_7334().name()) && Free.is(var2) && !var2.method_7325()) {
               UUID var3 = var2.method_5667();
               Campaign.P var4 = state(var2);
               Campaign.Job var5 = MAIN.get(var3);
               long var6 = System.currentTimeMillis();
               if (var5 == null && var4.act <= 5 && ticks > 600L && var6 >= var4.nextMain) {
                  var5 = start(var0, var2, var4);
                  if (var5 != null) {
                     UnstableSmp.LOG.info("[Campaign] {} starts {}", var2.method_7334().name(), var5.title);
                     MAIN.put(var3, var5);
                  }
               }

               run(var0, var2, var5, MAIN);
               Campaign.Job var8 = SIDE.get(var3);
               run(var0, var2, var8, SIDE);
               if (var8 == null && !OFFER.containsKey(var3) && var6 >= var4.nextSide && (var5 == null || var5.war == null) && var4.act >= 2) {
                  var4.nextSide = var6 + 60000L * (4 + FfaLife.R.nextInt(4));
                  Campaign.Job var9 = SideQuests.make(var0, var2, var4);
                  if (var9 != null) {
                     OFFER.put(var3, var9);
                     tell(var2, "§6✉ Side quest: §f" + var9.title, class_124.field_1065);
                     var2.method_64398(
                        Txt.button("  [Accept]", "/quest accept", class_124.field_1060)
                           .method_10852(Txt.button("  [Ignore]", "/quest ignore", class_124.field_1080))
                     );
                  }
               }
            }
         }

         if (ticks % 1200L == 0L) {
            save();
         }
      }
   }

   private static void run(MinecraftServer var0, class_3222 var1, Campaign.Job var2, Map<UUID, Campaign.Job> var3) {
      if (var2 != null) {
         var2.t += 10L;

         try {
            var2.tick(var0, var1);
         } catch (Throwable var5) {
            UnstableSmp.LOG.warn("[Campaign] {} failed: {}", var2.title, var5.toString());
            var2.done = true;
         }

         if (var2.done) {
            var2.end(var0);
            var3.remove(var1.method_5667());
            Goals.clear(var1);
            save();
         }
      }
   }

   static Campaign.Job start(MinecraftServer var0, class_3222 var1, Campaign.P var2) {
      return (Campaign.Job)(switch (var2.act) {
         case 1 -> new Campaign.Act1(var1.method_5667());
         case 2 -> new Campaign.Act2(var1.method_5667(), var2.side);
         case 3 -> new Campaign.Act3(var1.method_5667());
         case 4 -> new Campaign.Act4(var1.method_5667());
         case 5 -> new Campaign.Act5(var1.method_5667());
         default -> null;
      });
   }

   static void advance(class_3222 var0) {
      Campaign.P var1 = state(var0);
      var1.act++;
      long var2 = System.currentTimeMillis();
      var1.nextMain = var2 + 1000L * SmpConfig.get().campaignActPauseSeconds;
      var1.nextSide = var2 + 30000L;
      if (var1.act <= 5) {
         tell(var0, "§7The next part of the story comes in a few minutes. Until then the world is yours: ask anyone for work, or /quest.", class_124.field_1080);
      }

      save();
   }

   static String mySide(class_3222 var0) {
      String var1 = state(var0).side;
      return var1.equals("nether") ? "Nether Kingdom" : "Nutopia Alliance";
   }

   static String foeSide(class_3222 var0) {
      return state(var0).side.equals("nether") ? "Nutopia Alliance" : "Nether Kingdom";
   }

   static String leaderOf(class_3222 var0) {
      return state(var0).side.equals("nether") ? "ClownPierce" : (state(var0).side.equals("free") ? "Jaden_MAN" : "ParrotX2");
   }

   static void register(CommandDispatcher<class_2168> var0) {
      var0.register(
         (LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)class_2170.method_9247(
                              "quest"
                           )
                           .executes(
                              var0x -> {
                                 class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
                                 Campaign.P var2 = state(var1);
                                 Campaign.Job var3 = MAIN.get(var1.method_5667());
                                 Campaign.Job var4 = SIDE.get(var1.method_5667());
                                 tell(
                                    var1,
                                    "§6§lYour story §7(act "
                                       + Math.min(var2.act, 6)
                                       + (var2.act > 5 ? ", open world" : "")
                                       + ", side: "
                                       + (var2.side.isEmpty() ? "none yet" : var2.side)
                                       + ")",
                                    class_124.field_1065
                                 );
                                 if (var3 != null) {
                                    tell(var1, " Main: " + var3.title, class_124.field_1068);
                                 }

                                 if (var4 != null) {
                                    tell(var1, " Side: " + var4.title, class_124.field_1068);
                                 }

                                 for (String var6 : var2.log.subList(Math.max(0, var2.log.size() - 5), var2.log.size())) {
                                    tell(var1, " - You " + var6, class_124.field_1080);
                                 }

                                 if (!WORLD.isEmpty()) {
                                    StringBuilder var8 = new StringBuilder(" World: ");

                                    for (Entry var7 : WORLD.entrySet()) {
                                       if (!((String)var7.getKey()).contains(":")) {
                                          var8.append((String)var7.getKey()).append("=").append((String)var7.getValue()).append("  ");
                                       }
                                    }

                                    tell(var1, var8.toString(), class_124.field_1075);
                                 }

                                 return 1;
                              }
                           ))
                        .then(class_2170.method_9247("choose").then(class_2170.method_9244("n", IntegerArgumentType.integer(1, 5)).executes(var0x -> {
                           class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
                           int var2 = IntegerArgumentType.getInteger(var0x, "n");

                           for (Map var4 : List.of(MAIN, SIDE)) {
                              Campaign.Job var5 = (Campaign.Job)var4.get(var1.method_5667());
                              if (var5 != null && var5.options != null && var5.answer < 0 && var2 <= var5.options.length) {
                                 var5.answer = var2;
                                 tell(var1, "§7You chose: §f" + var5.options[var2 - 1], class_124.field_1080);
                                 var5.options = null;
                                 return 1;
                              }
                           }

                           tell(var1, "Nothing to choose right now.", class_124.field_1080);
                           return 0;
                        }))))
                     .then(class_2170.method_9247("accept").executes(var0x -> {
                        class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
                        Campaign.Job var2 = OFFER.remove(var1.method_5667());
                        if (var2 != null && !SIDE.containsKey(var1.method_5667())) {
                           SIDE.put(var1.method_5667(), var2);
                           tell(var1, "Accepted: " + var2.title, class_124.field_1060);
                           return 1;
                        } else {
                           tell(var1, "No side quest on offer.", class_124.field_1080);
                           return 0;
                        }
                     })))
                  .then(class_2170.method_9247("ignore").executes(var0x -> {
                     OFFER.remove(((class_2168)var0x.getSource()).method_9207().method_5667());
                     return 1;
                  })))
               .then(class_2170.method_9247("drop").executes(var0x -> {
                  class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
                  Campaign.Job var2 = SIDE.remove(var1.method_5667());
                  if (var2 != null) {
                     var2.end(var1.method_51469().method_8503());
                     Goals.clear(var1);
                     tell(var1, "Dropped: " + var2.title, class_124.field_1080);
                  }

                  return 1;
               })))
            .then(((LiteralArgumentBuilder)class_2170.method_9247("restart").requires(class_2170.method_71774(class_2170.field_31839))).executes(var0x -> {
               class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
               Campaign.Job var2 = MAIN.remove(var1.method_5667());
               if (var2 != null) {
                  var2.end(var1.method_51469().method_8503());
               }

               PLAYERS.put(var1.method_5667().toString(), new Campaign.P());
               save();
               tell(var1, "Your story starts over.", class_124.field_1080);
               return 1;
            }))
      );
   }

   static final class Act1 extends Campaign.Job {
      class_243 nut;

      Act1(UUID var1) {
         super(var1, "Act I: The Fall of Spawn", true);
      }

      @Override
      void tick(MinecraftServer var1, class_3222 var2) {
         String var3 = var2.method_7334().name();
         switch (this.stage) {
            case 0:
               Campaign.banner(var2, "ACT I", "The Fall of Spawn");
               Campaign.tell(var2, "Clown's Nether Kingdom took the overworld. The castle at spawn flies his colours now. Get out.", class_124.field_1080);
               class_243 var13 = Campaign.open(var2.method_51469().method_8503().method_30002(), Campaign.pos(var2), 22.0, 4.0);
               if (var13 != null) {
                  for (int var16 = 0; var16 < 3; var16++) {
                     String var19 = Campaign.npc(
                        var1,
                        var13.method_1031(var16 * 1.5, 0.0, 0.0),
                        null,
                        var16 == 0 ? "Nether patrol captain" : "Nether soldier",
                        Campaign.kitsOf("Nether Kingdom"),
                        "iron"
                     );
                     if (var19 != null) {
                        this.bots.add(var19);
                     }
                  }

                  if (!this.bots.isEmpty()) {
                     String var17 = this.bots.get(0);
                     FfaLife.later(
                        var1,
                        30,
                        () -> Director.speak(
                           var1,
                           var17,
                           Director.line(
                              "patrol",
                              "another one crawled out of the castle. get him.",
                              "hey! you! on your knees, by order of clownpierce.",
                              "runner! cut him off!"
                           )
                        )
                     );
                     FfaLife.later(var1, 60, () -> {
                        for (String var3x : this.bots) {
                           Bots.attack(var3x, var3);
                        }
                     });
                  }
               }

               class_243 var18 = var13 == null
                  ? null
                  : new class_243(var2.method_23317() * 2.0 - var13.field_1352, var2.method_23318(), var2.method_23321() * 2.0 - var13.field_1350);
               this.target = var18 == null
                  ? Campaign.open(var1.method_30002(), Campaign.pos(var2), 110.0, 20.0)
                  : Campaign.open(
                     var1.method_30002(), Campaign.pos(var2).method_1019(var18.method_1020(Campaign.pos(var2)).method_1029().method_1021(110.0)), 4.0, 10.0
                  );
               if (this.target == null) {
                  this.target = Campaign.open(var1.method_30002(), Campaign.pos(var2), 110.0, 30.0);
               }

               Campaign.goal(var2, "ACT I", "Escape the Nether patrol", this.target);
               this.next();
               break;
            case 1:
               if (this.arrived(var2, 12.0) || this.since() > 2400L) {
                  for (String var15 : this.bots) {
                     Director.stop(var15);
                  }

                  Campaign.tell(var2, "You lost them. For now.", class_124.field_1080);
                  this.nut = Campaign.nutopia(var1);
                  JsonObject var12 = new JsonObject();
                  var12.addProperty("player", var3);
                  var12.addProperty("faction", "Nutopia Alliance");
                  var12.addProperty("from", "ParrotX2");
                  var12.addProperty(
                     "message",
                     Director.line(
                        "parrot_msg",
                        "parrot sent us. nutopia still stands. follow us, it's the last safe place.",
                        "you're from spawn? parrot wants every fighter he can get. nutopia's this way.",
                        "we saw you run. good. parrot's waiting at nutopia."
                     )
                  );
                  var12.addProperty("count", 2);
                  var12.addProperty("meet_x", this.nut.field_1352);
                  var12.addProperty("meet_z", this.nut.field_1350);
                  var12.addProperty("place", "Nutopia");
                  DirectorTools.now(var1, "send_messenger", var12);
                  this.target = this.nut;
                  this.next();
               }
               break;
            case 2:
               if (this.since() == 600L) {
                  Campaign.goal(var2, "ACT I", "Reach Nutopia, the last free city", this.target);
               }

               if (this.arrived(var2, 14.0)) {
                  this.next();
               }
               break;
            case 3:
               String var10 = Campaign.npc(var1, this.nut.method_1031(2.0, 0.0, 2.0), "ParrotX2", "ParrotX2", new String[]{"ParrotX2", "Parrot"}, "diamond");
               String var14 = Campaign.npc(
                  var1,
                  this.nut.method_1031(-2.0, 0.0, 2.0),
                  "Saparata",
                  "Saparata, King of Cindercrest",
                  new String[]{"Saparata", "Saparata_CinderCrest"},
                  "netherite"
               );
               if (var10 != null) {
                  this.bots.add(var10);
               }

               if (var14 != null) {
                  this.bots.add(var14);
               }

               Campaign.face(var1, this.bots, var3);
               String var6 = var10 != null ? var10 : "ParrotX2";
               String var7 = var14 != null ? var14 : "Saparata";
               long var8 = Campaign.talk(
                  var1,
                  new String[][]{
                     {var6, "you made it out of spawn? not many do anymore."},
                     {var7, "my castle. he's sitting in my castle, using my throne as a chair for his feet."},
                     {var6, "we hit his garrisons one by one. highwater, the capital road, anything he can't hold."},
                     {var7, "and the moment we're strong enough, the castle is mine again. remember that, parrot."},
                     {var6, "nutopia needs fighters. what about you?"},
                     {"~" + var3, "Someone whispers behind you: \"ClownPierce sees talent. Kneel, and you'll have netherite and a seat at his table.\""}
                  }
               );
               FfaLife.later(var1, (int)var8, () -> {
                  if (!this.done) {
                     this.ask(var2, "Who do you stand with?", new String[]{"Swear yourself to Nutopia", "Take Clown's offer", "Nobody. I sell my sword"});
                  }
               });
               this.next();
               break;
            case 4:
               if (this.answer < 0) {
                  return;
               }

               Campaign.P var4 = Campaign.state(var2);
               String var5 = this.bots.isEmpty() ? "ParrotX2" : this.bots.get(0);
               switch (this.answer) {
                  case 1:
                     var4.side = "nutopia";
                     Campaign.rep(var2, "Nutopia Alliance", 10);
                     Campaign.rep(var2, "Cindercrest", 5);
                     Campaign.rep(var2, "Nether Kingdom", -10);
                     Director.speak(var1, var5, "good. we need every sword. rest tonight, we ride soon.");
                     Campaign.give(var1, var2, "minecraft:light_blue_banner", 1);
                     Campaign.note(var2, "swore themselves to Nutopia in front of ParrotX2 and Saparata.");
                     break;
                  case 2:
                     var4.side = "nether";
                     Campaign.rep(var2, "Nether Kingdom", 10);
                     Campaign.rep(var2, "Nutopia Alliance", -15);
                     Campaign.tell(var2, "You slip out through the east gate. A Nether rider is waiting with netherite boots.", class_124.field_1080);
                     Campaign.give(var1, var2, "minecraft:netherite_boots", 1);
                     Director.speak(var1, var5, "...where'd the new one go?");
                     Campaign.note(var2, "took ClownPierce's offer and left Nutopia in the night.");
                     break;
                  default:
                     var4.side = "free";
                     Campaign.rep(var2, "Pirates", 5);
                     Director.speak(var1, var5, "a sellsword. fine. nutopia pays in food, clown pays in blood. choose your coin.");
                     Campaign.give(var1, var2, "minecraft:emerald", 16);
                     Campaign.note(var2, "refused both sides and stayed a free sword.");
               }

               Campaign.advance(var2);
               this.done = true;
               break;
            default:
               this.done = true;
         }
      }
   }

   static final class Act2 extends Campaign.Job {
      final String side;
      String host;

      Act2(UUID var1, String var2) {
         super(var1, var2.equals("nether") ? "Act II: Break the Caravan" : (var2.equals("free") ? "Act II: The Pirate's Bargain" : "Act II: First Raid"), true);
         this.side = var2;
      }

      @Override
      void tick(MinecraftServer var1, class_3222 var2) {
         String var3 = var2.method_7334().name();
         class_243 var4 = Campaign.nutopia(var1);
         switch (this.stage) {
            case 0:
               if (this.side.equals("nether")) {
                  Campaign.banner(var2, "ACT II", "Break the Caravan");
                  Campaign.tell(var2, "Clown's envoy: \"Refugees are walking to Nutopia on the east road. They carry food. Take it.\"", class_124.field_1080);
                  this.target = Campaign.open(var1.method_30002(), var4, 160.0, 30.0);
                  Campaign.goal(var2, "ACT II", "Ambush the refugee caravan", this.target);
               } else if (this.side.equals("free")) {
                  Campaign.banner(var2, "ACT II", "The Pirate's Bargain");
                  Campaign.tell(var2, "A note nailed to a tree: \"Jaden_MAN buys secrets. The coast. Come alone.\"", class_124.field_1080);
                  this.target = Campaign.place(var1, "Pirate cove", var4, 260.0);
                  Campaign.goal(var2, "ACT II", "Meet Jaden_MAN at the pirate cove", this.target);
               } else {
                  Campaign.banner(var2, "ACT II", "First Raid");
                  Campaign.tell(var2, "Parrot: \"Clown's garrison on the old Highwater road. We hit it at dawn. Be there.\"", class_124.field_1080);
                  this.target = Campaign.place(var1, "Highwater road garrison", var4, 200.0);
                  Campaign.goal(var2, "ACT II", "Join the raid on Clown's garrison", this.target);
               }

               this.next();
               break;
            case 1:
               if (!this.arrived(var2, 30.0)) {
                  return;
               }

               if (this.side.equals("free")) {
                  this.host = Campaign.npc(var1, this.target, "Jaden_MAN", "Jaden_MAN, pirate captain", Campaign.kitsOf("Pirates"), "iron");
                  if (this.host != null) {
                     this.bots.add(this.host);
                     Director.look(this.host, var3);
                  }

                  String var10 = this.host == null ? "Jaden_MAN" : this.host;
                  long var12 = Campaign.talk(
                     var1,
                     new String[][]{
                        {var10, "you're the one who walked out of nutopia without a flag. smart."},
                        {var10, "i've got two buyers. clown wants nutopia's raid plans. parrot wants clown's patrol routes."},
                        {var10, "you've seen both. sell me one. i pay in diamonds."}
                     }
                  );
                  FfaLife.later(
                     var1,
                     (int)var12,
                     () -> this.ask(
                        var2, "What do you sell?", new String[]{"Nutopia's raid plans (to Clown)", "Clown's patrol routes (to Nutopia)", "Nothing. Walk away"}
                     )
                  );
                  this.next();
                  return;
               }

               JsonObject var9 = new JsonObject();
               boolean var11 = this.side.equals("nether");
               var9.addProperty("side_a", var11 ? "Nether Kingdom" : "Nutopia Alliance");
               var9.addProperty("side_b", var11 ? "Nutopia Alliance" : "Nether Kingdom");
               var9.addProperty("field_a", var11 ? 7 : 6);
               var9.addProperty("field_b", var11 ? 5 : 8);
               var9.addProperty("reserve_a", var11 ? 60 : 120);
               var9.addProperty("reserve_b", var11 ? 20 : 300);
               var9.addProperty("near_player", var3);
               var9.addProperty("x", this.target.field_1352);
               var9.addProperty("z", this.target.field_1350);
               var9.addProperty("gear", var11 ? "iron" : "diamond");
               String var7 = DirectorTools.now(var1, "declare_war", var9);
               if (var7.startsWith("error")) {
                  var9.remove("x");
                  var9.remove("z");
                  var7 = DirectorTools.now(var1, "declare_war", var9);
               }

               if (var7.startsWith("error")) {
                  return;
               }

               this.join(var1, var2, true);
               Campaign.goal(var2, "ACT II", var11 ? "Win the ambush" : "Win the raid", null);
               this.next();
               break;
            case 2:
               if (this.side.equals("free")) {
                  if (this.answer < 0) {
                     return;
                  }

                  String var8 = this.host == null ? "Jaden_MAN" : this.host;
                  if (this.answer == 1) {
                     Director.speak(var1, var8, "clown will pay well for that. pleasure doing business.");
                     Campaign.give(var1, var2, "minecraft:diamond", 12);
                     Campaign.rep(var2, "Nutopia Alliance", -10);
                     Campaign.rep(var2, "Nether Kingdom", 5);
                     Campaign.decide(
                        "nutopia_plans", "leaked", var2.method_7334().name() + " sold Nutopia's raid plans to the pirates, who sold them to Clown."
                     );
                     Campaign.note(var2, "sold Nutopia's raid plans to Jaden_MAN.");
                  } else if (this.answer == 2) {
                     Director.speak(var1, var8, "parrot owes me one now. good.");
                     Campaign.give(var1, var2, "minecraft:diamond", 8);
                     Campaign.rep(var2, "Nutopia Alliance", 8);
                     Campaign.rep(var2, "Nether Kingdom", -5);
                     Campaign.note(var2, "sold Clown's patrol routes to Nutopia through the pirates.");
                  } else {
                     Director.speak(var1, var8, "suit yourself. the sea remembers who walks away.");
                     Campaign.rep(var2, "Pirates", -3);
                     Campaign.note(var2, "walked away from Jaden_MAN's bargain.");
                  }

                  Campaign.rep(var2, "Pirates", 5);
                  Campaign.advance(var2);
                  this.done = true;
                  return;
               }

               String var5 = this.warResult();
               if (var5 == null) {
                  return;
               }

               boolean var6 = var5.equals("a");
               if (var6) {
                  Campaign.banner(var2, "VICTORY", this.side.equals("nether") ? "The caravan is broken" : "The garrison has fallen");
                  Campaign.give(var1, var2, "minecraft:golden_apple", 4);
                  Campaign.give(var1, var2, "minecraft:diamond", 6);
                  Campaign.rep(var2, Campaign.mySide(var2), 8);
                  Campaign.note(
                     var2, this.side.equals("nether") ? "broke a refugee caravan for Clown." : "helped Nutopia take a Nether garrison on the Highwater road."
                  );
                  if (!this.side.equals("nether")) {
                     Campaign.decide("highwater_road", "nutopia", "Nutopia took Clown's garrison on the Highwater road.");
                  }
               } else {
                  Campaign.banner(var2, "DEFEAT", "You live to fight again");
                  Campaign.note(var2, this.side.equals("nether") ? "failed to break the refugee caravan." : "survived a failed raid on Clown's garrison.");
               }

               Campaign.advance(var2);
               this.done = true;
               break;
            default:
               this.done = true;
         }
      }
   }

   static final class Act3 extends Campaign.Job {
      String ten;
      String yung;
      boolean hidesTen;
      boolean escort;

      Act3(UUID var1) {
         super(var1, "Act III: The Search for Ten", true);
      }

      @Override
      void tick(MinecraftServer var1, class_3222 var2) {
         String var3 = var2.method_7334().name();
         String var4 = Campaign.WORLD.get("ten");
         switch (this.stage) {
            case 0:
               Campaign.banner(var2, "ACT III", "The Search for Ten");
               if (var4 != null && !var4.equals("hidden")) {
                  Campaign.tell(
                     var2,
                     "Ten is already "
                        + (var4.equals("nether") ? "in Clown's hands" : (var4.equals("nutopia") ? "safe in Nutopia" : "gone, nobody knows where"))
                        + ". But Yungyx says Ten left something in the caves.",
                     class_124.field_1080
                  );
               } else {
                  Campaign.tell(
                     var2,
                     "Everyone wants a player called Ten. Clown tore the overworld apart looking. Rumour says the Kingdom of the Caves hides them.",
                     class_124.field_1080
                  );
               }

               this.target = Campaign.place(var1, "Cave Kingdom gate", Campaign.nutopia(var1), 340.0);
               Campaign.goal(var2, "ACT III", "Find the Kingdom of the Caves", this.target);
               this.next();
               break;
            case 1:
               if (!this.arrived(var2, 16.0)) {
                  return;
               }

               this.yung = Campaign.npc(
                  var1, this.target.method_1031(2.0, 0.0, 0.0), "Yungyx", "Yungyx, King of the Caves", Campaign.kitsOf("Kingdom of the Caves"), "diamond"
               );

               for (int var10 = 0; var10 < 2; var10++) {
                  String var13 = Campaign.npc(
                     var1, this.target.method_1031(-2.0, 0.0, var10 * 2 - 1), null, "cave guard", Campaign.kitsOf("Kingdom of the Caves"), "iron"
                  );
                  if (var13 != null) {
                     this.bots.add(var13);
                  }
               }

               if (this.yung != null) {
                  this.bots.add(this.yung);
               }

               boolean var11 = var4 == null || var4.equals("hidden");
               if (var11) {
                  this.ten = Campaign.npc(var1, this.target.method_1031(0.0, 0.0, 3.0), "Ten", "Ten", new String[]{"Ten", "ten"}, "leather");
                  if (this.ten != null) {
                     this.bots.add(this.ten);
                  }
               }

               Campaign.face(var1, this.bots, var3);
               String var14 = this.yung == null ? "Yungyx" : this.yung;
               this.hidesTen = FfaLife.R.nextInt(100) < 55 + Campaign.rep(var2, "Kingdom of the Caves") * 3;
               if (var11) {
                  long var16 = Campaign.talk(
                     var1,
                     new String[][]{
                        {var14, "nobody walks into my tunnels without me knowing. you're here for ten."},
                        {this.ten == null ? var14 : this.ten, "i didn't ask for any of this. i just built something clown wants."},
                        {
                              var14,
                              this.hidesTen
                                 ? "ten stays under my mountain. i don't care whose banner you carry."
                                 : "honestly? take them. i want no part of clown's war. my people come first."
                        }
                     }
                  );
                  FfaLife.later(
                     var1,
                     (int)var16,
                     () -> this.ask(
                        var2, "What happens to Ten?", new String[]{"Protect Ten, bring them to Nutopia", "Hand Ten to Clown", "Let Ten go wherever they want"}
                     )
                  );
               } else {
                  long var17 = Campaign.talk(
                     var1,
                     new String[][]{
                        {var14, "ten was here. ten left this behind."},
                        {var14, "a map. clown would burn the world for it. keep it or sell it, i don't care anymore."}
                     }
                  );
                  FfaLife.later(var1, (int)var17, () -> this.ask(var2, "Ten's map", new String[]{"Keep it for Nutopia", "Sell it to Clown"}));
               }

               this.next();
               break;
            case 2:
               if (this.answer < 0) {
                  return;
               }

               String var9 = this.yung == null ? "Yungyx" : this.yung;
               boolean var12 = this.ten != null;
               if (!var12) {
                  if (this.answer == 1) {
                     Campaign.give(var1, var2, "minecraft:filled_map", 1);
                     Campaign.rep(var2, "Nutopia Alliance", 5);
                     Campaign.note(var2, "kept Ten's map for Nutopia.");
                  } else {
                     Campaign.give(var1, var2, "minecraft:diamond", 10);
                     Campaign.rep(var2, "Nether Kingdom", 6);
                     Campaign.rep(var2, "Nutopia Alliance", -6);
                     Campaign.note(var2, "sold Ten's map to Clown.");
                  }

                  Campaign.advance(var2);
                  this.done = true;
                  return;
               }

               if (this.answer == 1) {
                  Director.speak(var1, this.ten, "nutopia... ok. i'll follow you. don't lose me.");
                  if (this.hidesTen) {
                     Director.speak(var1, var9, "...fine. if they trust you. keep them alive.");
                  }

                  this.escort = true;
                  this.target = Campaign.nutopia(var1);
                  Campaign.goal(var2, "ACT III", "Bring Ten safely to Nutopia", this.target);
                  this.next();
               } else if (this.answer == 2) {
                  if (!this.hidesTen) {
                     Director.speak(var1, this.ten, "no... no, please.");
                     Campaign.tell(var2, "Nether riders arrive at dusk and take Ten away in chains.", class_124.field_1080);
                     Campaign.give(var1, var2, "minecraft:netherite_ingot", 2);
                     Campaign.rep(var2, "Nether Kingdom", 15);
                     Campaign.rep(var2, "Nutopia Alliance", -15);
                     Campaign.decide("ten", "nether", var3 + " handed Ten to the Nether Kingdom.");
                     Campaign.note(var2, "handed Ten to ClownPierce.");
                     Bots.despawn(var1, this.ten);
                  } else {
                     Director.speak(var1, var9, "you'd sell a kid to clown? not in my mountain. GUARDS!");

                     for (String var18 : this.bots) {
                        if (!var18.equals(this.ten)) {
                           Director.stop(var18);
                           Bots.attack(var18, var3);
                        }
                     }

                     Campaign.rep(var2, "Kingdom of the Caves", -20);
                     Campaign.decide("ten", "hidden", "Yungyx refused to hand Ten to " + var3 + " and the caves turned on them.");
                     Campaign.note(var2, "tried to hand Ten to Clown; Yungyx's guards attacked.");
                  }

                  Campaign.advance(var2);
                  this.done = true;
               } else {
                  Director.speak(var1, this.ten, "thank you. you'll never see me again. that's the point.");
                  Campaign.decide("ten", "free", var3 + " let Ten disappear into the world.");
                  Campaign.note(var2, "let Ten walk free.");
                  FfaLife.walk(
                     var1,
                     this.ten,
                     Campaign.open(var1.method_30002(), this.target, 60.0, 10.0) == null
                        ? this.target
                        : Campaign.open(var1.method_30002(), this.target, 60.0, 10.0)
                  );
                  Campaign.advance(var2);
                  this.done = true;
               }
               break;
            case 3:
               if (Campaign.dead(var1, this.ten)) {
                  Campaign.banner(var2, "TEN IS DEAD", "Clown will never have them now. Neither will anyone.");
                  Campaign.decide("ten", "dead", "Ten died on the road to Nutopia with " + var3 + ".");
                  Campaign.note(var2, "lost Ten on the road to Nutopia.");
                  Campaign.advance(var2);
                  this.done = true;
                  return;
               }

               class_3222 var5 = Campaign.bot(var1, this.ten);
               if (this.t % 40L == 0L && var5 != null && var5.method_5858(var2) > 16.0) {
                  FfaLife.walk(var1, this.ten, Campaign.pos(var2));
               }

               if (this.since() == 500L) {
                  class_243 var6 = Campaign.open(var1.method_30002(), Campaign.pos(var2), 25.0, 5.0);
                  if (var6 != null) {
                     for (int var7 = 0; var7 < 3; var7++) {
                        String var8 = Campaign.npc(var1, var6.method_1031(var7, 0.0, 0.0), null, "Nether hunter", Campaign.kitsOf("Nether Kingdom"), "iron");
                        if (var8 != null) {
                           this.bots.add(var8);
                           Bots.attack(var8, var7 == 0 ? this.ten : var3);
                        }
                     }

                     Campaign.tell(var2, "Nether hunters! They want Ten alive.", class_124.field_1061);
                  }
               }

               if (var5 != null
                  && Campaign.dist(var2, this.target) < 15.0
                  && Math.hypot(var5.method_23317() - this.target.field_1352, var5.method_23321() - this.target.field_1350) < 20.0) {
                  Campaign.banner(var2, "TEN IS SAFE", "Nutopia has what Clown wants most");
                  Campaign.give(var1, var2, "minecraft:enchanted_golden_apple", 1);
                  Campaign.rep(var2, "Nutopia Alliance", 20);
                  Campaign.decide("ten", "nutopia", var3 + " brought Ten safely into Nutopia.");
                  Campaign.note(var2, "brought Ten to Nutopia.");
                  Campaign.advance(var2);
                  this.done = true;
               }
               break;
            default:
               this.done = true;
         }
      }
   }

   static final class Act4 extends Campaign.Job {
      String spoke;
      boolean honest;

      Act4(UUID var1) {
         super(var1, "Act IV: NULL's Price", true);
      }

      @Override
      void tick(MinecraftServer var1, class_3222 var2) {
         String var3 = var2.method_7334().name();
         switch (this.stage) {
            case 0:
               Campaign.banner(var2, "ACT IV", "NULL's Price");
               if (!Campaign.WORLD.containsKey("cindercrest")) {
                  boolean var10 = FfaLife.R.nextInt(100) < 60;
                  Campaign.decide(
                     "cindercrest",
                     var10 ? "loyal" : "alone",
                     var10
                        ? "Saparata swore Cindercrest would fight beside Nutopia for the castle."
                        : "Saparata broke with Parrot: Cindercrest will take the castle back alone."
                  );
                  Campaign.tell(
                     var2,
                     var10
                        ? "Word from Nutopia: Saparata has sworn Cindercrest will fight beside Parrot."
                        : "Word from Nutopia: Saparata stormed out. Cindercrest goes alone.",
                     class_124.field_1080
                  );
               }

               this.target = Campaign.place(var1, "NULL portal", Campaign.nutopia(var1), 300.0);
               JsonObject var11 = new JsonObject();
               var11.addProperty("player", var3);
               var11.addProperty("faction", "NULL");
               var11.addProperty("from", "SpokeIsHere");
               var11.addProperty(
                  "message",
                  Director.line(
                     "spoke_msg",
                     "spoke wants to talk. alone. the portal.",
                     "NULL has an offer for you. follow us or don't.",
                     "spoke is waiting. he doesn't wait long."
                  )
               );
               var11.addProperty("count", 2);
               var11.addProperty("meet_x", this.target.field_1352);
               var11.addProperty("meet_z", this.target.field_1350);
               var11.addProperty("place", "the NULL portal");
               DirectorTools.now(var1, "send_messenger", var11);
               this.next();
               break;
            case 1:
               if (this.since() == 800L) {
                  Campaign.goal(var2, "ACT IV", "Meet SpokeIsHere at the NULL portal", this.target);
               }

               if (!this.arrived(var2, 14.0)) {
                  return;
               }

               class_3218 var9 = var1.method_30002();
               Director.gate(var1, var9, this.target.method_1031(4.0, 0.0, 4.0), Campaign.pos(var2), 2, null, null);
               this.spoke = Campaign.npc(
                  var1, this.target, "SpokeIsHere", "SpokeIsHere, leader of NULL", new String[]{"SpokeIsHere", "Spoke", "Null"}, "netherite"
               );
               if (this.spoke != null) {
                  this.bots.add(this.spoke);
                  Director.look(this.spoke, var3);
               }

               String var5 = this.spoke == null ? "SpokeIsHere" : this.spoke;
               String var6 = Campaign.WORLD.getOrDefault("ten", "hidden");
               this.honest = FfaLife.R.nextInt(100) < 50 + Campaign.rep(var2, "NULL") * 4;
               long var7 = Campaign.talk(
                  var1,
                  new String[][]{
                     {var5, "jamato thought NULL was a weapon. it's not. it's a price."},
                     {
                           var5,
                           var6.equals("nutopia")
                              ? "you have ten. i want what ten knows. give me that, and NULL marches on clown's castle with you."
                              : (
                                 var6.equals("nether")
                                    ? "clown has ten. NULL can take them back. for twenty diamonds and a favour later."
                                    : "everyone's looking for ten. i'm looking for an army to point at clown. twenty diamonds and NULL is yours for the castle."
                              )
                     },
                     {var5, "or say no. NULL remembers both."}
                  }
               );
               FfaLife.later(var1, (int)var7, () -> this.ask(var2, "Spoke's offer", new String[]{"Accept NULL's help", "Refuse", "Attack Spoke"}));
               this.next();
               break;
            case 2:
               if (this.answer < 0) {
                  return;
               }

               String var4 = this.spoke == null ? "SpokeIsHere" : this.spoke;
               if (this.answer == 1) {
                  Director.speak(var1, var4, "good. when the horn blows at the castle, look for the portals.");
                  FfaLife.cmd(var1, "clear " + var3 + " minecraft:diamond 20");
                  Campaign.rep(var2, "NULL", 10);
                  if (this.honest) {
                     Campaign.decide(
                        "null",
                        Campaign.state(var2).side.equals("nether") ? "nether" : "nutopia",
                        "SpokeIsHere promised NULL to " + Campaign.mySide(var2) + " for the battle of the castle, and meant it."
                     );
                  } else {
                     Campaign.decide("null", "betray", "SpokeIsHere took " + var3 + "'s price for NULL's help, but meant to betray them at the castle.");
                  }

                  Campaign.note(var2, "paid SpokeIsHere for NULL's help.");
               } else if (this.answer == 2) {
                  Director.speak(var1, var4, "then stay out of NULL's way.");
                  Campaign.rep(var2, "NULL", -3);
                  Campaign.WORLD.putIfAbsent("null", "neutral");
                  Campaign.note(var2, "refused Spoke's offer.");
               } else {
                  Director.speak(var1, var4, "...bad idea.");
                  Director.stop(var4);
                  Bots.attack(var4, var3);
                  Campaign.rep(var2, "NULL", -25);
                  Campaign.decide("null", "enemy", var3 + " drew a sword on SpokeIsHere. NULL will fight against them.");
                  Campaign.note(var2, "attacked SpokeIsHere.");
               }

               Campaign.advance(var2);
               this.done = true;
               break;
            default:
               this.done = true;
         }
      }
   }

   static final class Act5 extends Campaign.Job {
      boolean nullJoined;

      Act5(UUID var1) {
         super(var1, "Act V: The Battle for the Spawn Castle", true);
      }

      @Override
      void tick(MinecraftServer var1, class_3222 var2) {
         String var3 = var2.method_7334().name();
         switch (this.stage) {
            case 0:
               if (Campaign.WORLD.containsKey("castle") && Campaign.state(var2).act == 5) {
                  Campaign.banner(var2, "ACT V", "The castle already fell to " + Campaign.WORLD.get("castle"));
               } else {
                  Campaign.banner(var2, "ACT V", "The Battle for the Spawn Castle");
               }

               if (Campaign.state(var2).side.equals("free")) {
                  this.ask(var2, "The castle battle is coming. Whose side are you on, sellsword?", new String[]{"Nutopia", "Clown"});
                  this.stage = 10;
                  return;
               }

               class_243 var14 = Campaign.spawnCastle(var1);
               this.target = Campaign.open(var1.method_30002(), var14, 70.0, 15.0);
               if (this.target == null) {
                  this.target = var14;
               }

               Campaign.tell(
                  var2,
                  Campaign.state(var2).side.equals("nether")
                     ? "Clown: \"They're coming for my castle. Hold it.\""
                     : "Parrot: \"It's time. Everyone who can hold a sword. The castle.\"",
                  class_124.field_1080
               );
               Campaign.goal(var2, "ACT V", "Muster at the spawn castle", this.target);
               this.next();
               break;
            case 1:
               if (!this.arrived(var2, 30.0)) {
                  return;
               }

               boolean var13 = Campaign.state(var2).side.equals("nether");
               String var15 = Campaign.WORLD.getOrDefault("null", "neutral");
               boolean var16 = "loyal".equals(Campaign.WORLD.get("cindercrest"));
               int var7 = 400
                  + (var16 ? 300 : 0)
                  + ("nutopia".equals(Campaign.WORLD.get("ten")) ? 150 : 0)
                  + ("nutopia".equals(Campaign.WORLD.get("highwater_road")) ? 100 : 0);
               int var8 = 1500 + ("leaked".equals(Campaign.WORLD.get("nutopia_plans")) ? 300 : 0);
               JsonObject var9 = new JsonObject();
               var9.addProperty("side_a", var13 ? "Nether Kingdom" : "Nutopia Alliance");
               var9.addProperty("side_b", var13 ? "Nutopia Alliance" : "Nether Kingdom");
               var9.addProperty("field_a", var13 ? 10 : 8);
               var9.addProperty("field_b", var13 ? 8 : 10);
               var9.addProperty("reserve_a", var13 ? var8 : var7);
               var9.addProperty("reserve_b", var13 ? var7 : var8);
               var9.addProperty("near_player", var3);
               var9.addProperty("x", this.target.field_1352);
               var9.addProperty("z", this.target.field_1350);
               var9.addProperty("gear", "netherite");
               String var10 = DirectorTools.now(var1, "declare_war", var9);
               if (var10.startsWith("error")) {
                  var9.remove("x");
                  var9.remove("z");
                  var10 = DirectorTools.now(var1, "declare_war", var9);
               }

               if (var10.startsWith("error")) {
                  return;
               }

               this.join(var1, var2, true);
               if (!var16 && !var13) {
                  Campaign.tell(var2, "Cindercrest's banners are on the far hill. Saparata fights alone, for himself.", class_124.field_1080);
               }

               String var11 = var15.equals("nutopia")
                  ? "Nutopia Alliance"
                  : (
                     var15.equals("nether")
                        ? "Nether Kingdom"
                        : (!var15.equals("betray") && !var15.equals("enemy") ? null : (var13 ? "Nutopia Alliance" : "Nether Kingdom"))
                  );
               if (var11 != null) {
                  FfaLife.later(
                     var1,
                     900,
                     () -> {
                        class_243 var6x = Campaign.open(var1.method_30002(), this.target, 25.0, 6.0);
                        if (var6x != null) {
                           FfaLife.Enc var7x = this.war;
                           String var8x = var7x == null
                              ? var3
                              : (var11.equals(var7x.sideA) ? (var7x.b.isEmpty() ? var3 : var7x.b.get(0)) : (var7x.a.isEmpty() ? var3 : var7x.a.get(0)));
                           Director.gate(var1, var1.method_30002(), var6x, this.target, 6, var8x, var11);
                           Campaign.tell(
                              var2,
                              var15.equals("betray") ? "NULL portals open... behind YOUR lines. Spoke lied." : "NULL portals open. Spoke kept his word.",
                              class_124.field_1076
                           );
                        }
                     }
                  );
               }

               Campaign.goal(var2, "ACT V", "Win the battle for the castle", null);
               this.next();
               break;
            case 2:
               String var4 = this.warResult();
               if (var4 == null) {
                  return;
               }

               String var5 = var4.equals("a") ? Campaign.mySide(var2) : (var4.equals("b") ? Campaign.foeSide(var2) : "nobody");
               boolean var6 = var4.equals("a");
               Campaign.banner(
                  var2,
                  var6 ? "THE CASTLE IS YOURS" : "THE CASTLE IS LOST",
                  var5.equals("Nutopia Alliance") ? "Spawn is free" : (var5.equals("Nether Kingdom") ? "Clown's banner still flies" : "Both armies broke")
               );
               if (!Campaign.WORLD.containsKey("castle")) {
                  Campaign.decide("castle", var5, "The battle for the spawn castle: " + var5 + " held the field.");
               }

               if (var6) {
                  Campaign.give(var1, var2, "minecraft:netherite_ingot", 4);
                  Campaign.give(var1, var2, "minecraft:totem_of_undying", 1);
               }

               Campaign.note(var2, (var6 ? "won" : "lost") + " the battle for the spawn castle, fighting for " + Campaign.mySide(var2) + ".");
               Campaign.tell(var2, "The story doesn't end here. The world keeps moving: wars, deals, betrayals. Keep your eyes open.", class_124.field_1080);
               Campaign.advance(var2);
               this.done = true;
               break;
            case 10:
               if (this.answer < 0) {
                  return;
               }

               Campaign.state(var2).side = this.answer == 1 ? "nutopia" : "nether";
               this.stage = 0;
               break;
            default:
               this.done = true;
         }
      }
   }

   abstract static class Job {
      final UUID owner;
      final String title;
      int stage;
      long t;
      long stageAt;
      String[] options;
      int answer = -1;
      class_243 target;
      FfaLife.Enc war;
      final List<String> bots = new ArrayList<>();
      boolean done;
      final boolean main;

      Job(UUID var1, String var2, boolean var3) {
         this.owner = var1;
         this.title = var2;
         this.main = var3;
      }

      abstract void tick(MinecraftServer var1, class_3222 var2);

      void next() {
         this.stage++;
         this.stageAt = this.t;
      }

      long since() {
         return this.t - this.stageAt;
      }

      void ask(class_3222 var1, String var2, String... var3) {
         this.options = var3;
         this.answer = -1;
         Campaign.tell(var1, "§e§l❖ " + var2, class_124.field_1054);

         for (int var4 = 0; var4 < var3.length; var4++) {
            class_5250 var5 = Txt.button("  [" + (var4 + 1) + "] " + var3[var4], "/quest choose " + (var4 + 1), class_124.field_1075);
            var1.method_64398(var5);
         }

         DirectorTools.event("choice for " + var1.method_7334().name() + ": " + var2 + " " + String.join(" | ", var3));
      }

      boolean arrived(class_3222 var1, double var2) {
         return this.target != null && var1.method_51469() == var1.method_51469().method_8503().method_30002() && Campaign.dist(var1, this.target) < var2;
      }

      void join(MinecraftServer var1, class_3222 var2, boolean var3) {
         this.war = FfaLife.lastEnc;
         if (this.war != null) {
            String var4 = var2.method_7334().name();
            (var3 ? this.war.joinA : this.war.joinB).add(var4);
            List var5 = var3 ? this.war.b : this.war.a;
            FfaLife.later(var1, 400, () -> {
               for (int var2x = 0; var2x < Math.min(3, var5.size()); var2x++) {
                  Bots.attack((String)var5.get(FfaLife.R.nextInt(var5.size())), var4);
               }
            });
         }
      }

      String warResult() {
         FfaLife.Enc var1 = this.war;
         if (var1 == null) {
            return "peace";
         } else {
            boolean var2 = FfaLife.ENCS_VIEW().contains(var1) && !var1.over;
            if (!var2 || var1.a.isEmpty() && var1.reserveA <= 0 || var1.b.isEmpty() && var1.reserveB <= 0) {
               int var3 = var1.a.size() + Math.max(0, var1.reserveA);
               int var4 = var1.b.size() + Math.max(0, var1.reserveB);
               if (var3 == 0 && var4 == 0) {
                  return "peace";
               } else {
                  return var3 >= var4 ? "a" : "b";
               }
            } else {
               return null;
            }
         }
      }

      void end(MinecraftServer var1) {
         for (String var3 : this.bots) {
            FfaLife.later(var1, 200, () -> Bots.despawn(var1, var3));
         }

         if (this.war != null) {
            this.war.joinA.clear();
            this.war.joinB.clear();
         }
      }
   }

   static final class P {
      int act = 1;
      String side = "";
      Map<String, Integer> rep = new HashMap<>();
      List<String> log = new ArrayList<>();
      long nextSide;
      long nextMain;
   }
}
