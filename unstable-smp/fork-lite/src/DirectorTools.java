package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.google.gson.JsonPrimitive;
import dev.unstablefarlands.story.OrbitalStrikes;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.Map.Entry;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.function.BiFunction;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.AfterDeath;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.AllowDamage;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents.ChatMessage;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.Join;
import net.minecraft.class_124;
import net.minecraft.class_1297;
import net.minecraft.class_1799;
import net.minecraft.class_2165;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_2561;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.class_2902.class_2903;
import net.minecraft.server.MinecraftServer;

final class DirectorTools {
   static final Map<String, DirectorTools.Tool> TOOLS = new LinkedHashMap<>();
   static final Map<String, FfaLife.Enc> GROUPS = new HashMap<>();
   private static final Deque<String> EVENTS = new ArrayDeque<>();
   private static long eventSeq;

   private DirectorTools() {
   }

   static synchronized void event(String var0) {
      eventSeq++;
      EVENTS.addLast("#" + eventSeq + " t=" + FfaLife.ticks / 20L + "s " + var0);

      while (EVENTS.size() > 120) {
         EVENTS.removeFirst();
      }
   }

   static synchronized long lastEvent() {
      return eventSeq;
   }

   static synchronized List<String> eventsSince(long var0) {
      ArrayList var2 = new ArrayList();

      for (String var4 : EVENTS) {
         long var5 = Long.parseLong(var4.substring(1, var4.indexOf(32)));
         if (var5 > var0) {
            var2.add(var4);
         }
      }

      return var2;
   }

   static void register() {
      ServerLivingEntityEvents.ALLOW_DAMAGE.register((AllowDamage)(var0, var1, var2) -> {
         try {
            if (var0 instanceof class_3222 var3 && var1.method_5529() instanceof class_3222 var4 && var4 != var3) {
               String var14 = var3.method_7334().name();
               String var6 = var4.method_7334().name();

               for (FfaLife.Enc var8 : FfaLife.ENCS_VIEW()) {
                  boolean var9 = var8.a.contains(var14) || var8.joinA.contains(var14);
                  boolean var10 = var8.b.contains(var14) || var8.joinB.contains(var14);
                  boolean var11 = var8.a.contains(var6) || var8.joinA.contains(var6);
                  boolean var12 = var8.b.contains(var6) || var8.joinB.contains(var6);
                  if (var9 && var11 || var10 && var12) {
                     return false;
                  }
               }
            }
         } catch (Throwable var13) {
         }

         return true;
      });
      ServerLivingEntityEvents.AFTER_DEATH.register((AfterDeath)(var0, var1) -> {
         if (var0 instanceof class_3222 var2) {
            class_1297 var3 = var1.method_5529();
            event("death: " + var2.method_7334().name() + (var3 != null ? " killed by " + var3.method_5477().getString() : " (" + var1.method_5525() + ")"));
         }
      });
      ServerMessageEvents.CHAT_MESSAGE.register((ChatMessage)(var0, var1, var2) -> {
         if (!Bots.isBot(var1.method_51469().method_8503(), var1.method_7334().name())) {
            event("chat <" + var1.method_7334().name() + "> " + var0.method_46291().getString());
            Brain.poke();
            Talk.heard(var1.method_51469().method_8503(), var1, var0.method_46291().getString(), false);
         }
      });
      ServerPlayConnectionEvents.JOIN.register((Join)(var0, var1, var2) -> {
         if (!var0.field_14140.getClass().getName().contains("fakeplayer") && !Bots.isBot(var2, var0.field_14140.method_7334().name())) {
            event("joined: " + var0.field_14140.method_7334().name());
         }
      });
   }

   static String call(MinecraftServer var0, String var1, JsonObject var2) {
      DirectorTools.Tool var3 = TOOLS.get(var1);
      if (var3 == null) {
         return "error: no tool named " + var1;
      } else {
         CompletableFuture var4 = new CompletableFuture();
         var0.execute(() -> {
            try {
               var4.complete(var3.run.apply(var0, var2 == null ? new JsonObject() : var2));
            } catch (Throwable var5) {
               var4.complete("error: " + var5);
            }
         });

         try {
            return (String)var4.get(20L, TimeUnit.SECONDS);
         } catch (Exception var6) {
            return "error: server did not answer in time";
         }
      }
   }

   static JsonArray schemas() {
      JsonArray var0 = new JsonArray();

      for (DirectorTools.Tool var2 : TOOLS.values()) {
         JsonObject var3 = new JsonObject();
         var3.addProperty("name", var2.name);
         var3.addProperty("description", var2.description);
         var3.add("input_schema", var2.schema);
         var0.add(var3);
      }

      return var0;
   }

   static String now(MinecraftServer var0, String var1, JsonObject var2) {
      DirectorTools.Tool var3 = TOOLS.get(var1);

      try {
         return var3 == null ? "error: no tool " + var1 : var3.run.apply(var0, var2);
      } catch (Throwable var5) {
         return "error: " + var5;
      }
   }

   private static void add(String var0, String var1, String var2, BiFunction<MinecraftServer, JsonObject, String> var3) {
      if ("build".equals(var0) || "war_machine".equals(var0)) {
         return; // the AI may not invent builds
      }

      TOOLS.put(var0, new DirectorTools.Tool(var0, var1, var2, var3));
   }

   static String str(JsonObject var0, String var1, String var2) {
      JsonElement var3 = var0.get(var1);
      return var3 != null && !var3.isJsonNull() ? var3.getAsString() : var2;
   }

   static double num(JsonObject var0, String var1, double var2) {
      JsonElement var4 = var0.get(var1);
      return var4 != null && !var4.isJsonNull() ? var4.getAsDouble() : var2;
   }

   static List<String> names(JsonObject var0, String var1) {
      ArrayList var2 = new ArrayList();
      JsonElement var3 = var0.get(var1);
      if (var3 != null && var3.isJsonArray()) {
         for (JsonElement var5 : var3.getAsJsonArray()) {
            var2.add(var5.getAsString());
         }
      } else if (var3 != null && !var3.isJsonNull()) {
         var2.add(var3.getAsString());
      }

      return var2;
   }

   static String r1(double var0) {
      return String.format(Locale.ROOT, "%.1f", var0);
   }

   static String at(class_243 var0) {
      return r1(var0.field_1352) + "," + r1(var0.field_1351) + "," + r1(var0.field_1350);
   }

   static class_3218 overworld(MinecraftServer var0) {
      return var0.method_30002();
   }

   static class_3218 worldOf(MinecraftServer var0, JsonObject var1) {
      String var2 = str(var1, "near_player", null);
      if (var2 != null) {
         class_3222 var3 = var0.method_3760().method_14566(var2);
         if (var3 != null) {
            return var3.method_51469();
         }
      }

      return overworld(var0);
   }

   static double ground(class_3218 var0, double var1, double var3) {
      return var0.method_8624(class_2903.field_13203, (int)Math.floor(var1), (int)Math.floor(var3));
   }

   static class_243 point(MinecraftServer var0, JsonObject var1) {
      class_3218 var2 = worldOf(var0, var1);
      double var3 = num(var1, "x", Double.NaN);
      double var5 = num(var1, "z", Double.NaN);
      if (!Double.isNaN(var3) && !Double.isNaN(var5)) {
         double var7 = var1.has("y") ? num(var1, "y", 64.0) : ground(var2, var3, var5);
         return new class_243(var3, var7, var5);
      } else {
         return null;
      }
   }

   static String run(MinecraftServer var0, String var1) {
      final StringBuilder var2 = new StringBuilder();
      class_2165 var3 = new class_2165() {
         public void method_43496(class_2561 var1) {
            if (var2.length() < 4000) {
               var2.append(var1.getString()).append('\n');
            }
         }

         public boolean method_9200() {
            return true;
         }

         public boolean method_9202() {
            return true;
         }

         public boolean method_9201() {
            return false;
         }
      };
      String var4 = var1.startsWith("/") ? var1.substring(1) : var1;
      var0.method_3734().method_44252(var0.method_3739().method_36321(var3), var4);
      return var2.length() == 0 ? "(no output)" : var2.toString().trim();
   }

   static void messenger(MinecraftServer var0, List<String> var1, String var2, String var3, String var4, String var5, Integer var6, Integer var7, int var8) {
      class_3222 var9 = var0.method_3760().method_14566(var2);
      if (var9 != null && var8 <= 60) {
         class_3222 var14 = null;

         for (String var12 : var1) {
            class_3222 var13 = var0.method_3760().method_14566(var12);
            if (var13 != null && var13.method_51469() == var9.method_51469() && var13.method_5858(var9) < 25.0) {
               var14 = var13;
               break;
            }
         }

         if (var14 == null) {
            class_243 var18 = new class_243(var9.method_23317(), var9.method_23318(), var9.method_23321());

            for (String var22 : var1) {
               Director.hold(var22);
               FfaLife.walk(var0, var22, var18);
            }

            FfaLife.later(var0, 20, () -> messenger(var0, var1, var2, var3, var4, var5, var6, var7, var8 + 1));
         } else {
            for (String var19 : var1) {
               Director.stop(var19);
               Director.look(var19, var2);
            }

            String var17 = var14.method_7334().name();
            Director.speak(var0, var17, var3);
            if (var6 != null && var7 != null) {
               int var20 = (int)Math.hypot(var6.intValue() - var9.method_23317(), var7.intValue() - var9.method_23321());
               FfaLife.later(
                  var0,
                  60,
                  () -> Director.speak(
                     var0,
                     var17,
                     Director.line(
                        "escort",
                        "follow the arrow. we'll be waiting.",
                        "it's " + var20 + " blocks. don't keep them waiting.",
                        "come alone.",
                        "we'll walk ahead. try to keep up."
                     )
                  )
               );
               Goals.set(var9, var4, "Meet " + var4 + " at " + var5, var6, var7, var4);
            }

            event("message delivered by " + var17 + " (" + var4 + ") to " + var2 + ": " + var3);
            FfaLife.later(var0, 120, () -> {
               for (String var5x : var1) {
                  Director.look(var5x, null);
                  class_3222 var6x = var0.method_3760().method_14566(var5x);
                  if (var6x != null && var6 != null && var7 != null) {
                     FfaLife.walk(var0, var5x, new class_243(var6.intValue() + 0.5, var6x.method_23318(), var7.intValue() + 0.5));
                  }

                  FfaLife.later(var0, 900, () -> Bots.despawn(var0, var5x));
               }
            });
         }
      } else {
         for (String var11 : var1) {
            Bots.despawn(var0, var11);
         }
      }
   }

   private static void member(MinecraftServer var0, StringBuilder var1, String var2, List<String> var3) {
      if (!var3.isEmpty()) {
         var1.append("    ").append(var2).append(": ");

         for (String var5 : var3) {
            class_3222 var6 = var0.method_3760().method_14566(var5);
            var1.append(var5);
            if (var6 != null) {
               var1.append("(").append(at(var6.method_73189())).append(" hp").append((int)var6.method_6032()).append(")");
            }

            var1.append(' ');
         }

         var1.append('\n');
      }
   }

   static {
      add(
         "observe",
         "See the world right now: every real player (position, health, dimension, game mode, what they hold), every bot group in play (type, sides, members with position and health), the director's running scenes, and whether the coded autopilot is on. Call this first, and again whenever you need fresh positions.",
         "{\"type\":\"object\",\"properties\":{}}",
         (var0, var1) -> {
            StringBuilder var2 = new StringBuilder();
            var2.append("autopilot=")
               .append(FfaLife.enabled ? "on" : "off")
               .append(" ffaPlayers=")
               .append(Free.any())
               .append(" bots=")
               .append(Bots.available() ? "available" : "missing")
               .append('\n');
            var2.append("players:\n");

            for (class_3222 var4 : var0.method_3760().method_14571()) {
               if (!Bots.isBot(var0, var4.method_7334().name())) {
                  var2.append("  ")
                     .append(var4.method_7334().name())
                     .append(" @")
                     .append(at(var4.method_73189()))
                     .append(" ")
                     .append(var4.method_51469().method_27983().method_29177())
                     .append(" hp=")
                     .append(r1(var4.method_6032()))
                     .append(" mode=")
                     .append(var4.field_13974.method_14257().method_8381())
                     .append(" ffa=")
                     .append(Free.is(var4))
                     .append(" holds=")
                     .append(var4.method_6047().method_7909().toString())
                     .append('\n');
               }
            }

            var2.append("groups:\n");

            for (FfaLife.Enc var9 : FfaLife.ENCS_VIEW()) {
               String var5 = null;

               for (Entry var7 : GROUPS.entrySet()) {
                  if (var7.getValue() == var9) {
                     var5 = (String)var7.getKey();
                  }
               }

               var2.append("  ")
                  .append(var5 != null ? "[" + var5 + "] " : "")
                  .append(var9.type.label)
                  .append(" ")
                  .append(var9.sideA)
                  .append(var9.sideB != null ? " vs " + var9.sideB : "")
                  .append(" center=")
                  .append(at(var9.center))
                  .append(" age=")
                  .append((FfaLife.ticks - var9.born) / 20L)
                  .append("s")
                  .append(var9.over ? " OVER" : "")
                  .append('\n');
               member(var0, var2, "A", var9.a);
               member(var0, var2, "B", var9.b);
            }

            var2.append("scenes: ").append(Director.scenesText()).append('\n');
            return var2.toString();
         }
      );
      add(
         "recent_events",
         "Deaths, player chat, joins and what bots said since a given event number (0 = everything kept). Use it to react to what players do and say.",
         "{\"type\":\"object\",\"properties\":{\"since\":{\"type\":\"integer\"}}}",
         (var0, var1) -> {
            List var2 = eventsSince((long)num(var1, "since", 0.0));
            return var2.isEmpty() ? "(nothing new)" : String.join("\n", var2);
         }
      );
      add(
         "terrain",
         "Read the land around a point: a grid of ground heights and surface blocks (water, sand, stone, builds), so you can pick fields, avoid lakes and find cover. step = blocks between samples.",
         "{\"type\":\"object\",\"properties\":{\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"radius\":{\"type\":\"integer\",\"description\":\"8-64\"},\"step\":{\"type\":\"integer\",\"description\":\"2-16\"},\"near_player\":{\"type\":\"string\"}},\"required\":[\"x\",\"z\"]}",
         (var0, var1) -> {
            class_3218 var2 = worldOf(var0, var1);
            int var3 = (int)num(var1, "x", 0.0);
            int var4 = (int)num(var1, "z", 0.0);
            int var5 = Math.max(8, Math.min(64, (int)num(var1, "radius", 24.0)));
            int var6 = Math.max(2, Math.min(16, (int)num(var1, "step", 6.0)));
            StringBuilder var7 = new StringBuilder("rows north->south, cols west->east, cell = height:block\n");

            for (int var8 = var4 - var5; var8 <= var4 + var5; var8 += var6) {
               for (int var9 = var3 - var5; var9 <= var3 + var5; var9 += var6) {
                  if (var2.method_14178().method_21730(var9 >> 4, var8 >> 4) == null) {
                     var7.append("?? ");
                  } else {
                     int var10 = var2.method_8624(class_2903.field_13202, var9, var8) - 1;
                     class_2680 var11 = var2.method_8320(new class_2338(var9, var10, var8));
                     String var12 = class_7923.field_41175.method_10221(var11.method_26204()).method_12832();
                     var7.append(var10).append(':').append(var12.replace("_block", "").replace("grass", "grass")).append(' ');
                  }
               }

               var7.append('\n');
            }

            return var7.toString();
         }
      );
      add(
         "raise_group",
         "Spawn your own group of fighters (real VexBot players with kits). Give it an id you choose, a side name, a size, where, and a gear tier. Add more later with the same id and side 'b' for the opposing side. Bots in a group are cleaned up automatically when nobody is near or after 'minutes'.",
         "{\"type\":\"object\",\"properties\":{\"id\":{\"type\":\"string\"},\"side\":{\"type\":\"string\",\"enum\":[\"a\",\"b\"]},\"side_name\":{\"type\":\"string\",\"description\":\"e.g. Highwater, Clown Nether, Bandits\"},\"count\":{\"type\":\"integer\",\"description\":\"1-16\"},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"gear\":{\"type\":\"string\",\"enum\":[\"leather\",\"iron\",\"diamond\",\"netherite\",\"gold\"]},\"kit\":{\"type\":\"string\",\"description\":\"optional VexBot character kit name, e.g. Parrot, Wemmbu, King\"},\"name_prefix\":{\"type\":\"string\",\"description\":\"letters only, e.g. Guard\"},\"near_player\":{\"type\":\"string\"}},\"required\":[\"id\",\"side\",\"side_name\",\"count\",\"x\",\"z\"]}",
         (var0, var1) -> {
            if (!Bots.available()) {
               return "error: VexBot is not installed";
            } else {
               class_3218 var2 = worldOf(var0, var1);
               String var3 = str(var1, "id", "g");
               boolean var4 = "b".equals(str(var1, "side", "a"));
               String var5 = str(var1, "side_name", "Army");
               int var6 = Math.max(1, Math.min(16, (int)num(var1, "count", 4.0)));
               class_243 var7 = point(var0, var1);
               if (var7 == null) {
                  return "error: x and z are required";
               } else {
                  FfaLife.Enc var8 = GROUPS.get(var3);
                  if (var8 == null || !FfaLife.ENCS_VIEW().contains(var8)) {
                     var8 = new FfaLife.Enc(FfaLife.Type.WAR, var5, null, var7, FfaLife.ticks);
                     GROUPS.put(var3, var8);
                     FfaLife.ENCS_VIEW().add(var8);
                  }

                  String var9 = str(var1, "name_prefix", var5.replaceAll("[^A-Za-z]", "")).replaceAll("[^A-Za-z]", "");
                  if (var9.isEmpty()) {
                     var9 = "Soldier";
                  }

                  var9 = var9.substring(0, Math.min(10, var9.length()));
                  String var10 = str(var1, "kit", null);
                  String[] var11 = FfaLife.soldier(str(var1, "gear", "diamond"));
                  List var12 = var4 ? var8.b : var8.a;
                  ArrayList var13 = new ArrayList();

                  for (int var14 = 0; var14 < var6; var14++) {
                     String var15 = Names.next();
                     FfaLife.TITLES.put(var15, var5 + " " + var9.toLowerCase(Locale.ROOT));
                     double var16 = (Math.PI * 2) * var14 / var6;
                     double var18 = var6 == 1 ? 0.0 : 1.5 + var6 * 0.3;
                     double var20 = var7.field_1352 + Math.cos(var16) * var18;
                     double var22 = var7.field_1350 + Math.sin(var16) * var18;
                     class_243 var24 = new class_243(var20, ground(var2, var20, var22), var22);
                     if (FfaLife.spawn(
                        var0, var2, var15, var24, var10 != null ? FfaLife.real(var0, new String[]{var10}, var11) : FfaLife.real(var0, new String[0], var11)
                     )) {
                        var12.add(var15);
                        var13.add(var15);
                     }
                  }

                  event("director raised " + var13.size() + " for " + var5 + " (" + var3 + ")");
                  return var13.isEmpty() ? "error: no bot could spawn (bot cap or VexBot busy)" : "spawned " + var13;
               }
            }
         }
      );
      add(
         "dismiss",
         "Remove bots from the world (by name) or a whole group of yours (by group id).",
         "{\"type\":\"object\",\"properties\":{\"bots\":{\"type\":\"array\",\"items\":{\"type\":\"string\"}},\"group\":{\"type\":\"string\"}}}",
         (var0, var1) -> {
            List<String> var2 = names(var1, "bots");
            String var3 = str(var1, "group", null);
            if (var3 != null && GROUPS.containsKey(var3)) {
               var2.addAll(GROUPS.get(var3).all());
            }

            for (String var5 : var2) {
               if (Bots.isBot(var0, var5)) {
                  Bots.despawn(var0, var5);
               }
            }

            return "dismissed " + var2.size();
         }
      );
      add(
         "order",
         "Command bots. action: attack (target = player or bot name), walk (to x,z), stop, look (target name, or none to clear), hold (stop hunting, keep position), follow (walk to target's current spot).",
         "{\"type\":\"object\",\"properties\":{\"bots\":{\"type\":\"array\",\"items\":{\"type\":\"string\"}},\"action\":{\"type\":\"string\",\"enum\":[\"attack\",\"walk\",\"stop\",\"look\",\"hold\",\"follow\"]},\"target\":{\"type\":\"string\"},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"}},\"required\":[\"bots\",\"action\"]}",
         (var0, var1) -> {
            String var2 = str(var1, "action", "stop");
            String var3 = str(var1, "target", null);
            class_243 var4 = point(var0, var1);
            int var5 = 0;

            for (String var7 : names(var1, "bots")) {
               class_3222 var8 = var0.method_3760().method_14566(var7);
               if (var8 != null) {
                  switch (var2) {
                     case "attack":
                        if (var3 != null && Bots.attack(var7, var3)) {
                           var5++;
                        }
                        break;
                     case "walk":
                        if (var4 != null) {
                           FfaLife.walk(
                              var0, var7, new class_243(var4.field_1352, ground(var8.method_51469(), var4.field_1352, var4.field_1350), var4.field_1350)
                           );
                           var5++;
                        }
                        break;
                     case "follow":
                        class_3222 var11 = var3 == null ? null : var0.method_3760().method_14566(var3);
                        if (var11 != null) {
                           FfaLife.walk(var0, var7, var11.method_73189());
                           var5++;
                        }
                        break;
                     case "look":
                        Director.look(var7, var3);
                        var5++;
                        break;
                     case "hold":
                        Director.hold(var7);
                        Director.stop(var7);
                        var5++;
                        break;
                     default:
                        Director.stop(var7);
                        var5++;
                  }
               }
            }

            return var2 + " given to " + var5 + " bots";
         }
      );
      add(
         "formation",
         "Place bots in a formation on the ground, all facing a point: line, block (rows), wedge, ring, or column. Use before a charge, for a parade, an honour guard, a siege ring.",
         "{\"type\":\"object\",\"properties\":{\"bots\":{\"type\":\"array\",\"items\":{\"type\":\"string\"}},\"shape\":{\"type\":\"string\",\"enum\":[\"line\",\"block\",\"wedge\",\"ring\",\"column\"]},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"face_x\":{\"type\":\"number\"},\"face_z\":{\"type\":\"number\"},\"spacing\":{\"type\":\"number\"},\"instant\":{\"type\":\"boolean\",\"description\":\"teleport into place instead of walking\"}},\"required\":[\"bots\",\"shape\",\"x\",\"z\"]}",
         (var0, var1) -> {
            List<String> var2 = names(var1, "bots");
            if (var2.isEmpty()) {
               return "error: no bots";
            } else {
               double var3 = num(var1, "x", 0.0);
               double var5 = num(var1, "z", 0.0);
               double var7 = num(var1, "face_x", var3);
               double var9 = num(var1, "face_z", var5 - 10.0);
               double[] var11 = Director.dir(new class_243(var3, 0.0, var5), new class_243(var7, 0.0, var9));
               double[] var12 = new double[]{-var11[1], var11[0]};
               double var13 = Math.max(1.2, Math.min(6.0, num(var1, "spacing", 2.0)));
               String var15 = str(var1, "shape", "line");
               boolean var16 = var1.has("instant") && var1.get("instant").getAsBoolean();
               int var17 = var2.size();
               int var18 = (int)Math.ceil(Math.sqrt(var17 * 2.0));

               for (int var19 = 0; var19 < var17; var19++) {
                  double var20;
                  double var22;
                  switch (var15) {
                     case "ring":
                        double var31 = (Math.PI * 2) * var19 / var17;
                        double var28 = Math.max(2.5, var17 * var13 / (Math.PI * 2));
                        var20 = Math.cos(var31) * var28;
                        var22 = Math.sin(var31) * var28;
                        break;
                     case "wedge":
                        int var26 = (int)Math.ceil((Math.sqrt(8.0 * var19 + 1.0) - 1.0) / 2.0);
                        int var27 = var26 * (var26 - 1) / 2 + (var26 > 0 ? 1 : 0);
                        var20 = -var26 * var13;
                        var22 = (var19 - var27 - var26 / 2.0) * var13;
                        break;
                     case "column":
                        var20 = -(var19 / 2) * var13;
                        var22 = (var19 % 2 - 0.5) * var13;
                        break;
                     case "block":
                        var20 = -(var19 / var18) * var13;
                        var22 = (var19 % var18 - (var18 - 1) / 2.0) * var13;
                        break;
                     default:
                        var20 = 0.0;
                        var22 = (var19 - (var17 - 1) / 2.0) * var13;
                  }

                  double var24 = var3 + var11[0] * var20 + var12[0] * var22;
                  double var32 = var5 + var11[1] * var20 + var12[1] * var22;
                  class_3222 var33 = var0.method_3760().method_14566((String)var2.get(var19));
                  if (var33 != null) {
                     class_243 var29 = new class_243(var24, ground(var33.method_51469(), var24, var32), var32);
                     Director.hold((String)var2.get(var19));
                     if (var16) {
                        float var30 = (float)Math.toDegrees(Math.atan2(-var11[0], var11[1]));
                        var33.method_48105(var33.method_51469(), var29.field_1352, var29.field_1351, var29.field_1350, Set.of(), var30, 0.0F, false);
                     } else {
                        FfaLife.walk(var0, (String)var2.get(var19), var29);
                     }
                  }
               }

               return var15 + " of " + var17 + " at " + r1(var3) + "," + r1(var5);
            }
         }
      );
      add(
         "say",
         "A bot speaks in chat, like a player (heard by players nearby). Write like a real Minecraft player: short, lowercase, no emojis, no narration.",
         "{\"type\":\"object\",\"properties\":{\"bot\":{\"type\":\"string\"},\"text\":{\"type\":\"string\"}},\"required\":[\"bot\",\"text\"]}",
         (var0, var1) -> {
            String var2 = str(var1, "text", "");
            if (var2.length() > 180) {
               var2 = var2.substring(0, 180);
            }

            Director.speak(var0, str(var1, "bot", ""), var2);
            return "said";
         }
      );
      add(
         "announce",
         "Show a title on screen for players (big text + optional subtitle), for war declarations and story beats. Use rarely.",
         "{\"type\":\"object\",\"properties\":{\"title\":{\"type\":\"string\"},\"subtitle\":{\"type\":\"string\"},\"player\":{\"type\":\"string\",\"description\":\"omit for everyone\"}},\"required\":[\"title\"]}",
         (var0, var1) -> {
            String var2 = str(var1, "player", "@a");
            run(var0, "title " + var2 + " times 10 60 20");
            if (var1.has("subtitle")) {
               run(
                  var0,
                  "title "
                     + var2
                     + " subtitle "
                     + JsonParser.parseString("\"\"").toString().replace("\"\"", new JsonPrimitive(str(var1, "subtitle", "")).toString())
               );
            }

            return run(var0, "title " + var2 + " title " + new JsonPrimitive(str(var1, "title", "")));
         }
      );
      add(
         "stage",
         "Start one of the built-in staged scenes near a player, the same ones the coded director runs: war (two kingdoms muster, cannons, portals, charge, capture, victory), civil, patrol, duel, hunt, assassin, bandits, resident, beggar, envoy (an envoy arrives by ghast or horse to a king's court).",
         "{\"type\":\"object\",\"properties\":{\"kind\":{\"type\":\"string\",\"enum\":[\"war\",\"civil\",\"patrol\",\"duel\",\"hunt\",\"assassin\",\"bandits\",\"resident\",\"beggar\",\"envoy\"]},\"near_player\":{\"type\":\"string\"}},\"required\":[\"kind\",\"near_player\"]}",
         (var0, var1) -> {
            class_3222 var2 = var0.method_3760().method_14566(str(var1, "near_player", ""));
            if (var2 == null) {
               return "error: no such player";
            } else {
               FfaLife.Type var3;
               try {
                  var3 = FfaLife.Type.valueOf(str(var1, "kind", "war").toUpperCase(Locale.ROOT));
               } catch (IllegalArgumentException var5) {
                  return "error: unknown kind";
               }

               return FfaLife.start(var0, var2, var3, true)
                  ? var3.label + " started near " + var2.method_7334().name()
                  : "could not start (bot cap, no open field, or bots off)";
            }
         }
      );
      add(
         "strike",
         "Fire at a point: tnt (shell, power 1-4), fireball, wither_skull, anvils, lightning, arrows (volley), orbital (the big orbital strike). Real damage, and the land repairs itself after the fight.",
         "{\"type\":\"object\",\"properties\":{\"weapon\":{\"type\":\"string\",\"enum\":[\"tnt\",\"fireball\",\"wither_skull\",\"anvils\",\"lightning\",\"arrows\",\"orbital\"]},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"count\":{\"type\":\"integer\",\"description\":\"1-12\"},\"power\":{\"type\":\"number\"},\"near_player\":{\"type\":\"string\"}},\"required\":[\"weapon\",\"x\",\"z\"]}",
         (var0, var1) -> {
            class_3218 var2 = worldOf(var0, var1);
            class_243 var3 = point(var0, var1);
            if (var3 == null) {
               return "error: x and z are required";
            } else {
               int var4 = Math.max(1, Math.min(12, (int)num(var1, "count", 3.0)));
               float var5 = (float)Math.max(0.5, Math.min(4.0, num(var1, "power", 1.6)));
               String var6 = str(var1, "weapon", "tnt");
               if ("orbital".equals(var6)) {
                  OrbitalStrikes.schedule(var2, var3, "stab", null, 3);
                  return "orbital called on " + at(var3);
               } else {
                  for (int var7 = 0; var7 < var4; var7++) {
                     double var8 = var3.field_1352 + FfaLife.R.nextGaussian() * 2.5;
                     double var10 = var3.field_1350 + FfaLife.R.nextGaussian() * 2.5;
                     String var12 = Director.f(var8) + " " + Director.f(var3.field_1351 + 22.0 + var7) + " " + Director.f(var10);
                     switch (var6) {
                        case "fireball":
                           run(var0, "summon fireball " + var12 + " {power:[0.0,-0.15,0.0],ExplosionPower:1}");
                           break;
                        case "wither_skull":
                           run(var0, "summon wither_skull " + var12 + " {power:[0.0,-0.15,0.0]}");
                           break;
                        case "anvils":
                           run(
                              var0,
                              "summon falling_block "
                                 + var12
                                 + " {BlockState:{Name:\"minecraft:anvil\"},Time:1,HurtEntities:1b,FallHurtMax:30,FallHurtAmount:2.0f}"
                           );
                           break;
                        case "lightning":
                           Regen.mark(var2, (int)var8, (int)var3.field_1351, (int)var10, 4);
                           run(var0, "summon lightning_bolt " + Director.f(var8) + " " + Director.f(var3.field_1351) + " " + Director.f(var10));
                           break;
                        case "arrows":
                           for (int var15 = 0; var15 < 4; var15++) {
                              run(var0, "summon arrow " + var12 + " {Motion:[0.0,-1.5,0.0],damage:4.0d,pickup:0b}");
                           }
                           break;
                        default:
                           run(var0, "summon tnt " + var12 + " {fuse:60,explosion_power:" + var5 + "f}");
                     }
                  }

                  return var4 + "x " + var6 + " at " + at(var3);
               }
            }
         }
      );
      add(
         "build",
         "Place blocks: a list of {x,y,z,block} (block = minecraft id with optional [states]), and/or fills {x1,y1,z1,x2,y2,z2,block}. Up to 2000 blocks per call. Use for walls, towers, bridges, camps, gallows, banners.",
         "{\"type\":\"object\",\"properties\":{\"blocks\":{\"type\":\"array\",\"items\":{\"type\":\"object\",\"properties\":{\"x\":{\"type\":\"integer\"},\"y\":{\"type\":\"integer\"},\"z\":{\"type\":\"integer\"},\"block\":{\"type\":\"string\"}},\"required\":[\"x\",\"y\",\"z\",\"block\"]}},\"fills\":{\"type\":\"array\",\"items\":{\"type\":\"object\",\"properties\":{\"x1\":{\"type\":\"integer\"},\"y1\":{\"type\":\"integer\"},\"z1\":{\"type\":\"integer\"},\"x2\":{\"type\":\"integer\"},\"y2\":{\"type\":\"integer\"},\"z2\":{\"type\":\"integer\"},\"block\":{\"type\":\"string\"}},\"required\":[\"x1\",\"y1\",\"z1\",\"x2\",\"y2\",\"z2\",\"block\"]}}}}",
         (var0, var1) -> {
            int var2 = 0;
            StringBuilder var3 = new StringBuilder();
            if (var1.has("fills")) {
               for (JsonElement var5 : var1.getAsJsonArray("fills")) {
                  JsonObject var6 = var5.getAsJsonObject();
                  long var7 = (long)(Math.abs(num(var6, "x2", 0.0) - num(var6, "x1", 0.0)) + 1.0)
                     * (long)(Math.abs(num(var6, "y2", 0.0) - num(var6, "y1", 0.0)) + 1.0)
                     * (long)(Math.abs(num(var6, "z2", 0.0) - num(var6, "z1", 0.0)) + 1.0);
                  if (var2 + var7 > 2000L) {
                     var3.append("fill too big, skipped; ");
                  } else {
                     String var9 = run(
                        var0,
                        "fill "
                           + (int)num(var6, "x1", 0.0)
                           + " "
                           + (int)num(var6, "y1", 0.0)
                           + " "
                           + (int)num(var6, "z1", 0.0)
                           + " "
                           + (int)num(var6, "x2", 0.0)
                           + " "
                           + (int)num(var6, "y2", 0.0)
                           + " "
                           + (int)num(var6, "z2", 0.0)
                           + " "
                           + str(var6, "block", "stone")
                     );
                     if (!var9.startsWith("Successfully")) {
                        var3.append(var9).append("; ");
                     }

                     var2 += (int)var7;
                  }
               }
            }

            if (var1.has("blocks")) {
               for (JsonElement var11 : var1.getAsJsonArray("blocks")) {
                  if (var2 >= 2000) {
                     var3.append("stopped at 2000 blocks; ");
                     break;
                  }

                  JsonObject var12 = var11.getAsJsonObject();
                  String var13 = run(
                     var0,
                     "setblock "
                        + (int)num(var12, "x", 0.0)
                        + " "
                        + (int)num(var12, "y", 0.0)
                        + " "
                        + (int)num(var12, "z", 0.0)
                        + " "
                        + str(var12, "block", "stone")
                  );
                  if (!var13.startsWith("Changed") && var3.length() < 400) {
                     var3.append(var13).append("; ");
                  }

                  var2++;
               }
            }

            return "placed ~" + var2 + (var3.length() > 0 ? " problems: " + var3 : "");
         }
      );
      add(
         "autopilot",
         "Turn the coded director on or off. On: it starts wars, patrols, envoys and duels by itself. Off: only you decide what happens (bots you raised stay).",
         "{\"type\":\"object\",\"properties\":{\"on\":{\"type\":\"boolean\"}},\"required\":[\"on\"]}",
         (var0, var1) -> {
            FfaLife.enabled = var1.get("on").getAsBoolean();
            return "autopilot " + (FfaLife.enabled ? "on" : "off");
         }
      );
      add(
         "command",
         "Run any server command (no leading slash) and get its output: give, effect, tp, summon, particle, playsound, weather, time, title, execute, data... The full power of the server.",
         "{\"type\":\"object\",\"properties\":{\"command\":{\"type\":\"string\"}},\"required\":[\"command\"]}",
         (var0, var1) -> {
            if (!SmpConfig.get().directorAllowCommands) {
               return "error: raw commands are turned off in the server config (directorAllowCommands)";
            } else {
               String var2 = str(var1, "command", "");
               String var3 = var2.toLowerCase(Locale.ROOT).trim();
               return !var3.startsWith("stop")
                     && !var3.startsWith("op ")
                     && !var3.startsWith("deop")
                     && !var3.startsWith("ban")
                     && !var3.startsWith("whitelist")
                     && !var3.startsWith("save-off")
                  ? run(var0, var2)
                  : "error: that command is reserved for the server owner";
            }
         }
      );
      add(
         "chronicle_read",
         "Read the world's memory (kept across restarts): factions (leader, strength, temper, loves and hates), people (bots and real players: who they are, how they feel about whom), places, plans, history. Your turn message already has a short version; read a section for all of it.",
         "{\"type\":\"object\",\"properties\":{\"section\":{\"type\":\"string\",\"description\":\"factions, people, places, plans, history, or omit for everything\"}}}",
         (var0, var1) -> Chronicle.read(str(var1, "section", null))
      );
      add(
         "chronicle_write",
         "Write to the world's memory. Use it to remember what matters: a faction's new strength or leader after a war, a grudge, an alliance, how a bot feels about a real player (friend, owes them, hates them), a promise, a plan you are building toward, a place (castle, prison, camp) and its coordinates. Any section and key you like. Empty text deletes. append=true adds to the note.",
         "{\"type\":\"object\",\"properties\":{\"section\":{\"type\":\"string\"},\"key\":{\"type\":\"string\"},\"text\":{\"type\":\"string\"},\"append\":{\"type\":\"boolean\"}},\"required\":[\"section\",\"key\",\"text\"]}",
         (var0, var1) -> Chronicle.write(
            str(var1, "section", ""), str(var1, "key", ""), str(var1, "text", ""), var1.has("append") && var1.get("append").getAsBoolean()
         )
      );
      add(
         "history",
         "Add one line to the history of the world (what happened, in a sentence). Keep it for things worth remembering later: wars, betrayals, peace deals, a player's deed.",
         "{\"type\":\"object\",\"properties\":{\"line\":{\"type\":\"string\"}},\"required\":[\"line\"]}",
         (var0, var1) -> {
            Chronicle.history(str(var1, "line", ""));
            return "written";
         }
      );
      add(
         "set_goal",
         "Give a real player an objective: shown in their objective box with an arrow and distance to x,z (mod players) or on the action bar (others). You get an 'arrived' event when they reach it. Empty text clears it.",
         "{\"type\":\"object\",\"properties\":{\"player\":{\"type\":\"string\"},\"title\":{\"type\":\"string\",\"description\":\"short header, e.g. the faction or person who asks\"},\"text\":{\"type\":\"string\"},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"from\":{\"type\":\"string\",\"description\":\"who gave it, for your own bookkeeping\"}},\"required\":[\"player\",\"text\"]}",
         (var0, var1) -> {
            class_3222 var2 = var0.method_3760().method_14566(str(var1, "player", ""));
            if (var2 == null) {
               return "error: no such player online";
            } else {
               Integer var3 = var1.has("x") ? (int)Math.floor(num(var1, "x", 0.0)) : null;
               Integer var4 = var1.has("z") ? (int)Math.floor(num(var1, "z", 0.0)) : null;
               Goals.set(var2, str(var1, "title", ""), str(var1, "text", ""), var3, var4, str(var1, "from", null));
               return str(var1, "text", "").isEmpty() ? "goal cleared" : "goal set";
            }
         }
      );
      add(
         "whisper",
         "A bot (or any named character) sends a private message to one real player, like /msg. For friendship, secrets, threats, invitations, deals.",
         "{\"type\":\"object\",\"properties\":{\"from\":{\"type\":\"string\",\"description\":\"bot name, or a character name\"},\"player\":{\"type\":\"string\"},\"text\":{\"type\":\"string\"}},\"required\":[\"from\",\"player\",\"text\"]}",
         (var0, var1) -> {
            class_3222 var2 = var0.method_3760().method_14566(str(var1, "player", ""));
            if (var2 == null) {
               return "error: no such player online";
            } else {
               String var3 = str(var1, "from", "");
               String var4 = str(var1, "text", "");
               var2.method_64398(Txt.text(var3 + " whispers to you: " + (var4.length() > 240 ? var4.substring(0, 240) : var4), class_124.field_1080));
               event("whisper " + var3 + " -> " + var2.method_7334().name() + ": " + var4);
               return "sent";
            }
         }
      );
      add(
         "send_messenger",
         "Send a few soldiers of a faction to find a real player: they spawn out of sight, walk up to the player, deliver the message in chat, and the player gets an objective with an arrow to the meeting place. Use it for invitations (a king wants to meet a friend at the castle), warnings, demands, summons to war.",
         "{\"type\":\"object\",\"properties\":{\"player\":{\"type\":\"string\"},\"faction\":{\"type\":\"string\"},\"from\":{\"type\":\"string\",\"description\":\"who sends them, e.g. 'the King of Highwater' or a bot name\"},\"message\":{\"type\":\"string\",\"description\":\"what the messenger says, in their own voice\"},\"count\":{\"type\":\"integer\",\"minimum\":1,\"maximum\":4},\"meet_x\":{\"type\":\"number\"},\"meet_z\":{\"type\":\"number\"},\"place\":{\"type\":\"string\",\"description\":\"name of the meeting place, e.g. 'the castle'\"}},\"required\":[\"player\",\"faction\",\"message\"]}",
         (var0, var1) -> {
            class_3222 var2 = var0.method_3760().method_14566(str(var1, "player", ""));
            if (var2 == null) {
               return "error: no such player online";
            } else {
               class_3218 var3 = var2.method_51469();
               String var4 = str(var1, "faction", "");
               String var5 = FfaLife.tagOf(var4);
               int var6 = (int)Math.max(1.0, Math.min(4.0, num(var1, "count", 2.0)));
               double var7 = FfaLife.R.nextDouble() * Math.PI * 2.0;
               class_243 var9 = null;

               for (int var10 = 0; var10 < 8 && var9 == null; var7 += 0.8) {
                  var9 = FfaLife.ground(var3, var2.method_23317() + Math.cos(var7) * 32.0, var2.method_23321() + Math.sin(var7) * 32.0);
                  var10++;
               }

               if (var9 == null) {
                  return "error: no ground to come from near the player";
               } else {
                  ArrayList var18 = new ArrayList();
                  class_1799[] var11 = FfaLife.real(var0, FfaLife.troop(var5), FfaLife.soldier("iron"));

                  for (int var12 = 0; var12 < var6; var12++) {
                     String var13 = FfaLife.name("Messenger" + (var5.isEmpty() ? "" : "_" + var5));
                     class_243 var14 = var9.method_1031(var12 * 1.5, 0.0, var12 % 2 * 1.5);
                     class_1799[] var15 = new class_1799[var11.length];

                     for (int var16 = 0; var16 < var11.length; var16++) {
                        var15[var16] = var11[var16] == null ? class_1799.field_8037 : var11[var16].method_7972();
                     }

                     if (FfaLife.spawn(var0, var3, var13, var14, var15)) {
                        var18.add(var13);
                        FfaLife.TITLES.put(var13, var4 + " messenger");
                     }
                  }

                  if (var18.isEmpty()) {
                     return "error: could not spawn messengers";
                  } else {
                     String var19 = var2.method_7334().name();
                     String var20 = str(var1, "message", "");
                     String var21 = str(var1, "place", "the meeting place");
                     String var22 = str(var1, "from", var4);
                     Integer var23 = var1.has("meet_x") ? (int)Math.floor(num(var1, "meet_x", 0.0)) : null;
                     Integer var17 = var1.has("meet_z") ? (int)Math.floor(num(var1, "meet_z", 0.0)) : null;
                     messenger(var0, var18, var19, var20, var22, var21, var23, var17, 0);
                     event("messengers " + var18 + " sent by " + var22 + " to " + var19);
                     return "messengers " + var18 + " are walking to " + var19 + " from " + at(var9);
                  }
               }
            }
         }
      );
      add(
         "story_state",
         "The open-world storyline: world decisions so far (who has Ten, is Cindercrest loyal, which side NULL took, who holds the spawn castle, named places) and each online player's act (1-5, 6 = finished), side and reputation.",
         "{\"type\":\"object\",\"properties\":{}}",
         (var0, var1) -> {
            StringBuilder var2 = new StringBuilder("WORLD: ").append(Campaign.WORLD).append("\nPLAYERS:\n");

            for (class_3222 var4 : var0.method_3760().method_14571()) {
               if (!Bots.isBot(var0, var4.method_7334().name())) {
                  Campaign.P var5 = Campaign.state(var4);
                  Campaign.Job var6 = Campaign.MAIN.get(var4.method_5667());
                  Campaign.Job var7 = Campaign.SIDE.get(var4.method_5667());
                  var2.append("- ")
                     .append(var4.method_7334().name())
                     .append(": act ")
                     .append(var5.act)
                     .append(", side ")
                     .append(var5.side.isEmpty() ? "none" : var5.side)
                     .append(", rep ")
                     .append(var5.rep)
                     .append(var6 == null ? "" : ", main: " + var6.title + " stage " + var6.stage)
                     .append(var7 == null ? "" : ", side quest: " + var7.title)
                     .append(", recent: ")
                     .append(var5.log.subList(Math.max(0, var5.log.size() - 3), var5.log.size()))
                     .append('\n');
               }
            }

            return var2.toString();
         }
      );
      add(
         "story_decide",
         "Make a world decision of the storyline yourself, as the bots' leaders would (keys the story reads: ten = nutopia|nether|free|dead|hidden, cindercrest = loyal|alone, null = nutopia|nether|betray|neutral|enemy, castle = a faction name; or any new key). Also used to change a player's side (player + side = nutopia|nether|free) or reputation (player + faction + rep_change).",
         "{\"type\":\"object\",\"properties\":{\"key\":{\"type\":\"string\"},\"value\":{\"type\":\"string\"},\"why\":{\"type\":\"string\"},\"player\":{\"type\":\"string\"},\"side\":{\"type\":\"string\"},\"faction\":{\"type\":\"string\"},\"rep_change\":{\"type\":\"integer\"}}}",
         (var0, var1) -> {
            StringBuilder var2 = new StringBuilder();
            String var3 = str(var1, "key", "");
            if (!var3.isBlank()) {
               Campaign.decide(var3, str(var1, "value", ""), str(var1, "why", var3 + " decided"));
               var2.append("decided ").append(var3).append(". ");
            }

            class_3222 var4 = var0.method_3760().method_14566(str(var1, "player", ""));
            if (var4 != null) {
               String var5 = str(var1, "side", "");
               if (List.of("nutopia", "nether", "free").contains(var5)) {
                  Campaign.state(var4).side = var5;
                  var2.append("side set. ");
               }

               if (var1.has("faction")) {
                  Campaign.rep(var4, str(var1, "faction", ""), (int)num(var1, "rep_change", 0.0));
                  var2.append("rep changed. ");
               }

               Campaign.save();
            }

            return var2.length() == 0 ? "error: nothing to do" : var2.toString().trim();
         }
      );
      add(
         "story_quest",
         "Give a real player a quest of your own (a king's errand, a revenge, a favour): they get it as an objective with an arrow. Either a place to reach (x,z) or a bot to kill (kill = bot name; spawn it first with your other tools), or both. reward = an item id, count = how many.",
         "{\"type\":\"object\",\"properties\":{\"player\":{\"type\":\"string\"},\"title\":{\"type\":\"string\"},\"text\":{\"type\":\"string\"},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"kill\":{\"type\":\"string\"},\"reward\":{\"type\":\"string\"},\"count\":{\"type\":\"integer\"},\"from\":{\"type\":\"string\"}},\"required\":[\"player\",\"title\",\"text\"]}",
         (var0, var1) -> {
            class_3222 var2 = var0.method_3760().method_14566(str(var1, "player", ""));
            if (var2 == null) {
               return "error: no such player online";
            } else if (Campaign.SIDE.containsKey(var2.method_5667())) {
               return "error: they already have a side quest (" + Campaign.SIDE.get(var2.method_5667()).title + ")";
            } else {
               class_243 var3 = var1.has("x") && var1.has("z") ? new class_243(num(var1, "x", 0.0), var2.method_23318(), num(var1, "z", 0.0)) : null;
               String var4 = str(var1, "kill", "");
               if (var3 == null && var4.isBlank()) {
                  return "error: give x,z or kill";
               } else if (!var4.isBlank() && Director.bot(var0, var4) == null) {
                  return "error: no bot called " + var4 + " (spawn it first)";
               } else {
                  Campaign.SIDE
                     .put(
                        var2.method_5667(),
                        new SideQuests.Custom(
                           var2.method_5667(),
                           str(var1, "title", "A favour"),
                           str(var1, "text", ""),
                           var3,
                           var4,
                           str(var1, "reward", ""),
                           (int)num(var1, "count", 1.0),
                           str(var1, "from", null)
                        )
                     );
                  return "quest given";
               }
            }
         }
      );
      add(
         "declare_war",
         "Start a war between ANY two sides (kingdoms from the chronicle or new ones you invent: rebels, a breakaway lord, a bandit horde), at any sizes. field = soldiers fighting on screen (max 14 each), reserve = men waiting behind the line who come up as the field thins (thousands are fine: the bossbar shows the counts and the rest of the front bleeds both armies). Uneven armies are good drama. The leaders parley first (threats, a peace offer that may be taken) unless you steer it with war_control. gear: netherite, diamond, iron, chainmail, leather, or kit (the faction's own soldier kit).",
         "{\"type\":\"object\",\"properties\":{\"side_a\":{\"type\":\"string\"},\"side_b\":{\"type\":\"string\"},\"field_a\":{\"type\":\"integer\"},\"field_b\":{\"type\":\"integer\"},\"reserve_a\":{\"type\":\"integer\"},\"reserve_b\":{\"type\":\"integer\"},\"near_player\":{\"type\":\"string\"},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"gear\":{\"type\":\"string\"}},\"required\":[\"side_a\",\"side_b\",\"near_player\"]}",
         (var0, var1) -> {
            class_3222 var2 = var0.method_3760().method_14566(str(var1, "near_player", ""));
            if (var2 == null) {
               return "error: near_player must be an online player";
            } else {
               class_243 var3;
               if (var1.has("x") && var1.has("z")) {
                  var3 = FfaLife.ground(var2.method_51469(), num(var1, "x", 0.0), num(var1, "z", 0.0));
               } else {
                  var3 = null;
                  double var4 = FfaLife.R.nextDouble() * Math.PI * 2.0;

                  for (int var6 = 0; var6 < 24 && var3 == null; var4 += 2.4) {
                     double var7 = 30 + var6 % 4 * 8;
                     var3 = FfaLife.ground(var2.method_51469(), var2.method_23317() + Math.cos(var4) * var7, var2.method_23321() + Math.sin(var4) * var7);
                     var6++;
                  }
               }

               if (var3 == null) {
                  return "error: no open ground there";
               } else {
                  String var9 = str(var1, "gear", "netherite").toLowerCase(Locale.ROOT);
                  if (!List.of("netherite", "diamond", "iron", "chainmail", "leather", "gold", "kit").contains(var9)) {
                     var9 = "netherite";
                  }

                  return FfaLife.customWar(
                     var0,
                     var2,
                     var3,
                     str(var1, "side_a", "A"),
                     str(var1, "side_b", "B"),
                     (int)num(var1, "field_a", 8.0),
                     (int)num(var1, "field_b", 8.0),
                     (int)num(var1, "reserve_a", 0.0),
                     (int)num(var1, "reserve_b", 0.0),
                     var9
                  );
               }
            }
         }
      );
      add(
         "war_control",
         "Steer a running war: peace (leaders agree, armies go home), surrender (that side breaks and runs), charge (end the parley, fight now), reinforce (add amount men to that side's reserve), status. side = the side's name.",
         "{\"type\":\"object\",\"properties\":{\"side\":{\"type\":\"string\"},\"action\":{\"type\":\"string\",\"enum\":[\"peace\",\"surrender\",\"charge\",\"reinforce\",\"status\"]},\"amount\":{\"type\":\"integer\"}},\"required\":[\"action\"]}",
         (var0, var1) -> Director.control(var0, str(var1, "side", null), str(var1, "action", "status"), (int)num(var1, "amount", 50.0))
      );
      add(
         "war_machine",
         "Build a war machine at x,z that fires shots at target_x,target_z, then is packed away (ground restored): tnt (cannon), volley (arrows), wither (skull launcher), auto (rapid tnt), storm (lightning), fireball (ghast fireballs), firework (rockets), anvil (anvil drop), carts (tnt minecarts).",
         "{\"type\":\"object\",\"properties\":{\"kind\":{\"type\":\"string\",\"enum\":[\"tnt\",\"volley\",\"wither\",\"auto\",\"storm\",\"fireball\",\"firework\",\"anvil\",\"carts\"]},\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"target_x\":{\"type\":\"number\"},\"target_z\":{\"type\":\"number\"},\"shots\":{\"type\":\"integer\"},\"near_player\":{\"type\":\"string\"}},\"required\":[\"kind\",\"x\",\"z\",\"target_x\",\"target_z\"]}",
         (var0, var1) -> {
            class_3218 var2 = worldOf(var0, var1);
            class_243 var3 = FfaLife.ground(var2, num(var1, "x", 0.0), num(var1, "z", 0.0));
            class_243 var4 = FfaLife.ground(var2, num(var1, "target_x", 0.0), num(var1, "target_z", 0.0));
            if (var3 != null && var4 != null) {
               Director.Kind var5;
               try {
                  var5 = Director.Kind.valueOf(str(var1, "kind", "tnt").toUpperCase(Locale.ROOT));
               } catch (Exception var7) {
                  return "error: unknown kind";
               }

               return Director.battery(var0, var2, var3, var4, var5, (int)num(var1, "shots", 6.0));
            } else {
               return "error: no ground at the machine or the target";
            }
         }
      );
      add(
         "open_portal",
         "Open a NULL portal at x,z facing toward facing_x,facing_z: netherite NULL soldiers come through one by one and attack the target (player or bot name). Give side to make them fight for a side in a running war.",
         "{\"type\":\"object\",\"properties\":{\"x\":{\"type\":\"number\"},\"z\":{\"type\":\"number\"},\"facing_x\":{\"type\":\"number\"},\"facing_z\":{\"type\":\"number\"},\"count\":{\"type\":\"integer\"},\"target\":{\"type\":\"string\"},\"side\":{\"type\":\"string\"},\"near_player\":{\"type\":\"string\"}},\"required\":[\"x\",\"z\",\"facing_x\",\"facing_z\"]}",
         (var0, var1) -> {
            class_3218 var2 = worldOf(var0, var1);
            class_243 var3 = FfaLife.ground(var2, num(var1, "x", 0.0), num(var1, "z", 0.0));
            return var3 == null
               ? "error: no ground there"
               : Director.gate(
                  var0,
                  var2,
                  var3,
                  new class_243(num(var1, "facing_x", 0.0), var3.field_1351, num(var1, "facing_z", 0.0)),
                  (int)num(var1, "count", 4.0),
                  str(var1, "target", null),
                  str(var1, "side", null)
               );
         }
      );
   }

   static final class Tool {
      final String name;
      final String description;
      final JsonObject schema;
      final BiFunction<MinecraftServer, JsonObject, String> run;

      Tool(String var1, String var2, String var3, BiFunction<MinecraftServer, JsonObject, String> var4) {
         this.name = var1;
         this.description = var2;
         this.schema = JsonParser.parseString(var3).getAsJsonObject();
         this.run = var4;
      }
   }
}
