package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Map.Entry;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_243;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

final class Talk {
   private static final Map<String, Long> SPOKE = new ConcurrentHashMap<>();
   private static final Map<String, Long> COOL = new HashMap<>();
   static final Map<String, String> FOLLOW = new HashMap<>();
   private static final Map<String, Long> FOLLOW_UNTIL = new HashMap<>();
   private static final List<Talk.Ask> WAITING = new ArrayList<>();
   private static long ticks;
   static final String[] LORE = new String[]{
      "Nutopia",
      "ClownPierce",
      "Clown",
      "Saparata",
      "Cindercrest",
      "ParrotX2",
      "Parrot",
      "SpokeIsHere",
      "Spoke",
      "NULL",
      "Yungyx",
      "Flowtives",
      "Windgrove",
      "Cloudwatch",
      "LeaderCanary",
      "Canary",
      "Monarchs",
      "minth4ra",
      "Verdaria",
      "Jaden",
      "Pirates",
      "LettuceK",
      "Lettuce",
      "CircusMaximus",
      "Highwater",
      "Nether",
      "Overworld",
      "Ten",
      "Torin",
      "Fere",
      "castle",
      "kingdom",
      "army",
      "attack",
      "follow"
   };
   static final String[][] WORDS = new String[][]{
      {"whereas", "where is"},
      {"wears", "where's"},
      {"were is", "where is"},
      {"new topia", "nutopia"},
      {"new utopia", "nutopia"},
      {"clown's", "clown"},
      {"pierce", "pierce"}
   };

   private Talk() {
   }

   static void follow(String bot, String player) {
      FOLLOW.put(bot, player);
      FOLLOW_UNTIL.put(bot, System.currentTimeMillis() + 600000L);
   }

   /** The built-in answer (no model): spoken a moment later, like a player typing. */
   static void answerCoded(MinecraftServer s, class_3222 p, String bot, String text, String act) {
      String l = coded(s, p, bot, text, act);
      if (l == null || l.isBlank()) return;
      UnstableSmp.LOG.info("[Talk] {} -> {} (built-in): {}", new Object[]{p.method_7334().name(), bot, l});
      hist(bot, p.method_7334().name(), p.method_7334().name() + ": " + text);
      hist(bot, p.method_7334().name(), bot + ": " + l);
      FfaLife.later(s, 6 + FfaLife.R.nextInt(10), () -> {
         Chat.replying = true;
         try {
            Director.speak(s, bot, l);
         } finally {
            Chat.replying = false;
         }
      });
   }

   static void spoke(String var0) {
      SPOKE.put(var0, System.currentTimeMillis());
   }

   static void heard(MinecraftServer var0, class_3222 var1, String var2, boolean var3) {
      if (var3) {
         var2 = fix(var0, var2);
         DirectorTools.event("voice <" + var1.method_7334().name() + "> " + var2);
         Brain.poke();
      }

      if (SmpConfig.get().botsAnswer && !Bots.isBot(var0, var1.method_7334().name())) {
         String var4 = addressee(var0, var1, var2, var3);
         if (var4 == null) {
            UnstableSmp.LOG.info("[Talk] {}: \"{}\" (no bot close enough to hear)", var1.method_7334().name(), var2);
         } else {
            long var5 = System.currentTimeMillis();
            if (COOL.getOrDefault(var4, 0L) <= var5) {
               COOL.put(var4, var5 + 1200L);
               Mind.heard(var0, var1, var4, var2);
               Capture.heard(var0, var1, var4, var2);
               if (Chat.ready()) {
                  boolean rally = Mind.isKing(var0, var1.method_7334().name(), var4)
                     && var2.toLowerCase(Locale.ROOT).matches("(?s).*\\b(everyone|everybody|all of you|you all|y'?all|guys|army|soldiers|men|troops|boys|team|people|knights)\\b.*");
                  Director.look(var4, var1.method_7334().name());
                  Chat.handle(var0, var1, var4, var2, var3, rally);
                  return;
               }
               String var7 = act(var0, var1, var4, var2);
               // a king talking to "everyone / my army / soldiers": every one of his people in earshot obeys
               if (var7 != null && Mind.isKing(var0, var1.method_7334().name(), var4)
                  && var2.toLowerCase(Locale.ROOT).matches("(?s).*\\b(everyone|everybody|all of you|you all|y'?all|guys|army|soldiers|men|troops|boys|team|people|knights)\\b.*")) {
                  String mySide = Mind.side(var4);
                  for (class_3222 other : var0.method_3760().method_14571()) {
                     String on = other.method_7334().name();
                     if (on.equals(var4) || !Bots.isBot(var0, on) || other.method_51469() != var1.method_51469() || other.method_5858(var1) > 48 * 48) continue;
                     if (!Mind.isKing(var0, var1.method_7334().name(), on) && !(mySide.length() > 0 && mySide.equals(Mind.side(on)))) continue;
                     Mind.heard(var0, var1, on, var2);
                     act(var0, var1, on, var2);
                     final String who = on;
                     if (FfaLife.R.nextInt(3) == 0) FfaLife.later(var0, 10 + FfaLife.R.nextInt(30), () -> Director.speak(var0, who, ph(var0, var1, who, "follow_yes")));
                  }
               }
               Director.look(var4, var1.method_7334().name());
               answer(var0, var1, var4, var2, var7); // right away: never wait for the director
            }
         }
      }
   }

   static void tick(MinecraftServer var0) {
      ticks++;
      long var1 = System.currentTimeMillis();
      if (!WAITING.isEmpty()) {
         WAITING.removeIf(var3 -> {
            if (SPOKE.getOrDefault(var3.bot, 0L) > var3.at) {
               return true;
            } else if (var1 - var3.at > 20000L) {
               class_3222 var4 = var0.method_3760().method_14566(var3.player);
               if (var4 != null && Director.bot(var0, var3.bot) != null) {
                  answer(var0, var4, var3.bot, var3.text, var3.act);
               }

               return true;
            } else {
               return false;
            }
         });
      }

      if (ticks % 30L == 0L && !FOLLOW.isEmpty()) {
         FOLLOW.entrySet().removeIf(var3 -> {
            class_3222 var4 = Director.bot(var0, var3.getKey());
            class_3222 var5 = var0.method_3760().method_14566(var3.getValue());
            if (var4 != null && var5 != null && FOLLOW_UNTIL.getOrDefault(var3.getKey(), 0L) >= var1 && var4.method_51469() == var5.method_51469()) {
               if (var4.method_5858(var5) > 36.0) {
                  Director.hold(var3.getKey());
                  FfaLife.walk(var0, var3.getKey(), Director.pos(var5));
               } else {
                  Director.stop(var3.getKey());
               }

               return false;
            } else {
               return true;
            }
         });
      }
   }

   static String addressee(MinecraftServer var0, class_3222 var1, String var2, boolean var3) {
      String var4 = var2.toLowerCase(Locale.ROOT);
      String var5 = null;
      String var6 = null;
      double var7 = var3 ? 256.0 : 81.0;

      for (class_3222 var10 : var0.method_3760().method_14571()) {
         String var11 = var10.method_7334().name();
         if (var10 != var1 && var10.method_51469() == var1.method_51469() && Bots.isBot(var0, var11) && !(var10.method_6032() <= 0.0F)) {
            double var12 = var10.method_5858(var1);
            if (var12 < 9216.0 && mentions(var4, var11)) {
               var5 = var11;
            }

            if (var12 < var7) {
               var7 = var12;
               var6 = var11;
            }
         }
      }

      return var5 != null ? var5 : var6;
   }

   static boolean mentions(String var0, String var1) {
      String var2 = var1.toLowerCase(Locale.ROOT);
      if (var2.length() >= 3 && var0.contains(var2)) {
         return true;
      } else {
         for (String var6 : var1.split("(?<=[a-z])(?=[A-Z])|_|[0-9]+")) {
            String var7 = var6.toLowerCase(Locale.ROOT);
            if (var7.length() >= 4
               && !var7.equals("king")
               && !var7.equals("here")
               && !var7.equals("knight")
               && var0.matches("(?s).*\\b" + Pattern.quote(var7) + "\\b.*")) {
               return true;
            }
         }

         return false;
      }
   }

   static String act(MinecraftServer var0, class_3222 var1, String var2, String var3) {
      String var4 = var3.toLowerCase(Locale.ROOT);
      String var5 = var1.method_7334().name();
      boolean king = Mind.isKing(var0, var5, var2);
      double aff = Mind.aff(var2, var5);
      boolean orders = var4.matches("(?s).*\\b(follow|come|stay|stop|attack|kill|fight|mine|dig|chop|build|guard|go to|go home|serve|bow|kneel|salute|dance|jump|crouch)\\b.*");
      // strangers and enemies don't take orders; kings always get obeyed
      if (orders && !king && (aff < -20 || aff < 5 && Mind.goodMood(var2) == false && FfaLife.R.nextInt(3) == 0)) {
         return "refuse";
      }
      if (orders) {
         try {
            String plan = Plans.order(var0, var1, var2, var3);
            if (plan != null) {
               if (!plan.equals("gesture")) {
                  FOLLOW.remove(var2);
                  Director.stop(var2);
               }
               return "plan " + plan;
            }
         } catch (Throwable ignored) {
         }
      }
      if (var4.matches("(?s).*\\b(follow me|come with me|with me|escort me|protect me|guard me)\\b.*")) {
         FOLLOW.put(var2, var5);
         FOLLOW_UNTIL.put(var2, System.currentTimeMillis() + 600000L);
         return "follow";
      } else if (var4.matches("(?s).*\\b(stop|stay|wait here|hold on|halt|stand down)\\b.*")) {
         FOLLOW.remove(var2);
         Director.stop(var2);
         Director.hold(var2);
         return "stop";
      } else if (var4.matches("(?s).*\\b(come here|over here|get over here)\\b.*")) {
         FfaLife.walk(var0, var2, Director.pos(var1));
         return "come";
      } else {
         Matcher var6 = Pattern.compile("\\b(attack|kill|fight|get|hit)\\s+([A-Za-z0-9_]{3,16})").matcher(var3);
         if (var6.find()) {
            class_3222 var7 = var0.method_3760().method_14566(var6.group(2));
            if (var7 == null) {
               for (class_3222 var9 : var0.method_3760().method_14571()) {
                  if (var9 != var1 && mentions(var6.group(2).toLowerCase(Locale.ROOT), var9.method_7334().name()) && var9.method_5858(var1) < 4096.0) {
                     var7 = var9;
                  }
               }
            }

            if (var7 != null && var7 != var1 && !var7.method_7334().name().equals(var2)) {
               Director.stop(var2);
               Bots.attack(var2, var7.method_7334().name());
               return "attack " + var7.method_7334().name();
            }
         }

         if (var4.matches("(?s).*\\b(any work|any jobs?|quest|mission|need help|can i help|task|bounty)\\b.*")) {
            if (!Campaign.SIDE.containsKey(var1.method_5667()) && !Campaign.OFFER.containsKey(var1.method_5667()) && Campaign.state(var1).act >= 2) {
               Campaign.Job var10 = SideQuests.make(var0, var1, Campaign.state(var1));
               if (var10 != null) {
                  Campaign.OFFER.put(var1.method_5667(), var10);
                  FfaLife.later(
                     var0,
                     30,
                     () -> {
                        Campaign.tell(var1, "§6✉ " + var2 + " offers: §f" + var10.title, class_124.field_1065);
                        var1.method_64398(
                           Txt.button("  [Accept]", "/quest accept", class_124.field_1060)
                              .method_10852(Txt.button("  [Ignore]", "/quest ignore", class_124.field_1080))
                        );
                     }
                  );
                  return "quest " + var10.title;
               }
            }

            return "noquest";
         } else {
            return null;
         }
      }
   }

   static void answer(MinecraftServer var0, class_3222 var1, String var2, String var3, String var4) {
      if (SmpConfig.get().localModelChat && Local.ready()) {
         String var8 = persona(var0, var2, var1);
         String var6 = var1.method_7334().name()
            + " says to you: \""
            + var3
            + "\""
            + (var4 == null ? "" : "\n(you just did this because they asked: " + var4 + ")");
         Thread var7 = new Thread(
            () -> {
               String var7x;
               try {
                  var7x = clean(Local.line(var8, var6));
               } catch (Exception var9) {
                  UnstableSmp.LOG.warn("[Talk] local model failed: {}", var9.toString());
                  var7x = null;
               }

               String var8x = var7x;
               var0.execute(
                  () -> {
                     if (Director.bot(var0, var2) != null) {
                        String var6xx = var8x != null && !var8x.isBlank() ? var8x : coded(var0, var1, var2, var3, var4);
                        if (var6xx == null || var6xx.isBlank()) return;
                        hist(var2, var1.method_7334().name(), var1.method_7334().name() + ": " + var3);
                        hist(var2, var1.method_7334().name(), var2 + ": " + var6xx);
                        UnstableSmp.LOG
                           .info("[Talk] {} -> {} ({}): {}", new Object[]{var1.method_7334().name(), var2, var8x == null ? "built-in" : "local model", var6xx});
                        Director.speak(var0, var2, var6xx);
                     }
                  }
               );
            },
            "UnstableSMP-Talk"
         );
         var7.setDaemon(true);
         var7.start();
      } else {
         answerCoded(var0, var1, var2, var3, var4);
      }
   }

   static String fix(MinecraftServer var0, String var1) {
      String var2 = " "
         + var1.toLowerCase(Locale.ROOT)
            .replaceAll("^(oh|o|hoo|who) (are|r) (you|u)\\b", "who are you")
            .replaceAll("^(oh|ho|how) (are|r) (you|u) (doing|doin)", "how are you doing")
         + " ";

      for (String[] var6 : WORDS) {
         var2 = var2.replace(" " + var6[0] + " ", " " + var6[1] + " ");
      }

      ArrayList<String> var23 = new ArrayList<>(List.of(LORE));

      for (class_3222 var26 : var0.method_3760().method_14571()) {
         var23.add(var26.method_7334().name());
      }

      String[] var25 = var2.trim().split("\\s+");
      StringBuilder var27 = new StringBuilder();
      int var28 = 0;

      while (var28 < var25.length) {
         String var7 = null;
         int var8 = 1;
         double var9 = 1.0;

         for (int var11 = 3; var11 >= 1; var11--) {
            if (var28 + var11 <= var25.length) {
               String var12 = String.join("", Arrays.copyOfRange(var25, var28, var28 + var11)).replaceAll("[^a-z0-9]", "");
               if (var12.length() >= 4) {
                  for (String var14 : var23) {
                     String var15 = var14.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]", "");
                     if (var15.length() >= 4 && Math.abs(var15.length() - var12.length()) <= 3 && (var11 <= 1 || !exactIn(var25, var28, var11, var15))) {
                        double var16 = (double)lev(var12, var15) / Math.max(var15.length(), var12.length());
                        String var18 = skel(var12);
                        String var19 = skel(var15);
                        double var20 = var19.length() < 3 ? 1.0 : (double)lev(var18, var19) / Math.max(var18.length(), var19.length());
                        boolean var22 = var16 <= (var11 == 1 ? 0.25 : 0.34) || var11 > 1 && var20 <= 0.25 && var16 <= 0.45;
                        if (var16 < var9 && var22) {
                           var9 = var16;
                           var7 = var14;
                           var8 = var11;
                        }
                     }
                  }
               }
            }
         }

         var27.append(var27.length() > 0 ? " " : "").append(var7 != null ? var7.toLowerCase(Locale.ROOT) : var25[var28]);
         var28 += var7 != null ? var8 : 1;
      }

      return var27.toString();
   }

   static String skel(String var0) {
      String var1 = var0.replaceAll("(?<=.)[aeiouyhw]", "");
      return var1.replaceAll("(.)\\1+", "$1");
   }

   private static boolean exactIn(String[] var0, int var1, int var2, String var3) {
      for (int var4 = var1; var4 < var1 + var2; var4++) {
         if (var0[var4].replaceAll("[^a-z0-9]", "").equals(var3)) {
            return true;
         }
      }

      return false;
   }

   static int lev(String var0, String var1) {
      int[] var2 = new int[var1.length() + 1];
      int[] var3 = new int[var1.length() + 1];
      int var4 = 0;

      while (var4 <= var1.length()) {
         var2[var4] = var4++;
      }

      for (int var6 = 1; var6 <= var0.length(); var6++) {
         var3[0] = var6;

         for (int var5 = 1; var5 <= var1.length(); var5++) {
            var3[var5] = Math.min(Math.min(var3[var5 - 1] + 1, var2[var5] + 1), var2[var5 - 1] + (var0.charAt(var6 - 1) == var1.charAt(var5 - 1) ? 0 : 1));
         }

         int[] var7 = var2;
         var2 = var3;
         var3 = var7;
      }

      return var2[var1.length()];
   }

   static String clean(String var0) {
      if (var0 == null) {
         return null;
      } else {
         String var1 = var0.split("\n")[0].trim().replaceAll("^[\"']+|[\"']+$", "").replaceAll("^\\w{2,16}:\\s*", "").replaceAll("[*_]", "");
         return var1.length() > 180 ? var1.substring(0, 180) : var1;
      }
   }

   static final Map<String, java.util.Deque<String>> HISTORY = new java.util.concurrent.ConcurrentHashMap<>();

   static void hist(String bot, String player, String line) {
      java.util.Deque<String> d = HISTORY.computeIfAbsent(bot + "|" + player, k -> new java.util.concurrent.ConcurrentLinkedDeque<>());
      d.addLast(line);
      while (d.size() > 8) {
         d.pollFirst();
      }
   }

   static String relation(String bot, class_3222 player) {
      String k = Roles.kingdom(player);
      String t = Roles.title(player);
      String bt = FfaLife.title(bot);
      if (k != null && bt != null && bt.contains(k)) {
         return " They are YOUR " + (t == null ? "leader" : t) + ": you serve them. Be loyal, respectful and ready to fight for them; sometimes call them my king.";
      } else if (k != null && bt != null) {
         for (String r : Roles.RIVALS.getOrDefault(k, new String[0])) {
            if (bt.contains(r)) {
               return " Your kingdom is at war with theirs. Be hostile, cocky and taunting, but still answer.";
            }
         }
      }
      return t == null ? "" : " They are the " + t + ".";
   }

   static String persona(MinecraftServer var0, String var1, class_3222 var2) {
      String role = Roles.title(var2);
      java.util.Deque<String> h = HISTORY.get(var1 + "|" + var2.method_7334().name());
      return "You are "
         + var1
         + " ("
         + FfaLife.title(var1)
         + "), a player on a Minecraft FFA server where kingdoms fight: the Nether Kingdom (ClownPierce), Cindercrest (Saparata), the Nutopia Alliance (ParrotX2), NULL (SpokeIsHere), the LAW, the Pirates and more. Lately: "
         + Roles.recent()
         + ". The player talking to you is "
         + var2.method_7334().name()
         + (role == null ? "" : ", the " + role)
         + "."
         + relation(var1, var2)
         + (Mind.isKing(var0, var2.method_7334().name(), var1) ? " They are YOUR king: you obey them, speak with respect, and you'd die for them." : "")
         + " " + Mind.brief(var1, var2.method_7334().name())
         + Capture.context(var1, var2)
         + (h == null || h.isEmpty() ? "" : " The conversation so far: " + String.join(" / ", h) + ".")
         + " Answer what they actually said, like a real Minecraft player in chat: " + (Capture.longer(var1, var2) ? "one or two sentences (under 35 words)," : "ONE short line (under 15 words),")
         + " lowercase, your own personality, no emojis, no asterisks, no quotes, never repeat an earlier line, never say you are an AI.";
   }

   static String personaOld(MinecraftServer var0, String var1, class_3222 var2) {
      String var3 = Campaign.state(var2).side;
      return "You are "
         + var1
         + " ("
         + FfaLife.title(var1)
         + "), a player on the Unstable SMP Minecraft server. The world: ClownPierce's Nether Kingdom invaded the overworld and holds the spawn castle (Saparata's Cindercrest castle). Nutopia is the last free city, where ParrotX2 leads the army and Saparata's people hide. SpokeIsHere leads NULL. Everyone hunts a player called Ten. Story so far: "
         + Campaign.WORLD.entrySet().stream().filter(var0x -> !var0x.getKey().contains(":")).map(var0x -> var0x.getKey() + "=" + var0x.getValue()).toList()
         + ". The player talking to you is "
         + var2.method_7334().name()
         + (var3.isEmpty() ? "" : ", who sided with " + var3)
         + ". Answer like a real Minecraft player in chat: ONE short line, lowercase, no emojis, no actions in asterisks, no quotes, never say you are an AI. Stay in character.";
   }

   static String ph(MinecraftServer s, class_3222 p, String bot, String cat) {
      String l = Phrases.say(bot, cat, Mind.vars(s, bot, p));
      return l == null || l.isBlank() ? Phrases.say(bot, "generic", Mind.vars(s, bot, p)) : l;
   }

   static String coded(MinecraftServer var0, class_3222 var1, String var2, String var3, String var4) {
      String var5 = var3.toLowerCase(Locale.ROOT).trim();
      String var6 = var1.method_7334().name();
      String var7 = FfaLife.title(var2).toLowerCase(Locale.ROOT);
      boolean var8 = var7.contains("nether") || var7.contains("clown");
      if (var4 != null) {
         if (var4.equals("follow")) {
            return Director.line("t_follow", "right behind you.", "lead the way.", "ok, i'm with you.", "on you, " + var6.toLowerCase(Locale.ROOT) + ".");
         }

         if (var4.equals("stop")) {
            return Director.line("t_stop", "holding here.", "ok, i'll wait.", "fine. standing still.");
         }

         if (var4.equals("come")) {
            return Director.line("t_come", "coming.", "omw.", "on my way.");
         }

         if (var4.startsWith("attack ")) {
            return Director.line("t_attack", "on it.", "they're dead.", "say less.", "going for " + var4.substring(7).toLowerCase(Locale.ROOT) + ".");
         }

         if (var4.equals("refuse")) {
            return ph(var0, var1, var2, "follow_no");
         }

         if (var4.startsWith("plan ")) {
            String p = var4.substring(5);
            return switch (p) {
               case "mine" -> Director.line("t_mine", "on it, going mining.", "fine, i'll dig.", "pickaxe out. let's go.", "i'll get you some ores.");
               case "build" -> Director.line("t_build", "alright, building a base.", "i'll put up a house over there.", "give me a few minutes, building.");
               case "nospot" -> Director.line("t_nospot", "can't build here, it's all uneven.", "no good spot around here.", "where though? it's all hills.");
               case "guard" -> Director.line("t_guard", "nobody gets past me.", "holding this spot.", "i'll stand guard.", "guarding. go.");
               case "home" -> Director.line("t_home", "heading home.", "finally, some rest.", "going back.");
               case "travel" -> Director.line("t_travel", "long walk. see you there.", "on my way.", "alright, heading out.");
               case "gesture" -> "";
               default -> ph(var0, var1, var2, "follow_yes");
            };
         }

         if (var4.startsWith("quest ")) {
            return Director.line("t_quest", "actually yeah, there's something. you in?", "there's work if you want it.", "funny you ask. got a job for you.");
         }

         if (var4.equals("noquest")) {
            return Campaign.state(var1).act < 2 ? "get to nutopia first. then we talk." : "you've already got work. finish that.";
         }
      }

      double aff = Mind.aff(var2, var6);
      String kg = Roles.kingdom(var1);
      String bside = Mind.side(var2);
      boolean myKing = kg != null && kg.equals(bside);
      boolean rivalKing = false;
      if (kg != null && !bside.isEmpty()) {
         for (String rv : Roles.RIVALS.getOrDefault(bside, new String[0])) {
            if (rv.equals(kg)) rivalKing = true;
         }
      }
      if (var5.matches("(?s).*\\b(bye|cya|goodbye|see ya|see you|gtg|later)\\b.*") && var5.length() < 30) {
         return ph(var0, var1, var2, "bye");
      } else if (var5.matches("(?s).*\\b(sorry|my bad|apologi[sz]e)\\b.*")) {
         return ph(var0, var1, var2, aff < -40 ? "disagree" : "forgive");
      } else if (var5.matches("(?s).*\\b(nice|cool|awesome|legend|respect|good job|gg|love you|you'?re (great|good|the best))\\b.*") && var5.length() < 40) {
         return ph(var0, var1, var2, "complimented");
      } else if (var5.matches("(?s).*\\b(lol|lmao|haha|hahaha|xd)\\b.*") && var5.length() < 25) {
         return ph(var0, var1, var2, "laugh");
      } else if (var5.matches("(?s).*\\b(joke|funny|make me laugh)\\b.*")) {
         return ph(var0, var1, var2, "joke");
      } else if (var5.matches("(?s).*\\b(food|hungry|eat|starving)\\b.*")) {
         return ph(var0, var1, var2, aff > 10 ? "offer_food" : "refuse");
      } else if (var5.matches("(?s).*\\b(trade|buy|sell|deal)\\b.*")) {
         return ph(var0, var1, var2, "trade");
      } else if (var5.matches("(?s).*\\b(secret|tell me something|gossip|rumou?r|tea)\\b.*")) {
         return ph(var0, var1, var2, aff > 25 ? "secret" : "gossip");
      } else if (var5.matches("(?s).*\\b(fight|1v1|duel|pvp)\\b.*")) {
         return ph(var0, var1, var2, "challenge");
      } else if (var5.matches("(?s).*\\b(help|save me|protect)\\b.*")) {
         return ph(var0, var1, var2, aff < -20 ? "refuse" : "help_yes");
      } else if (var5.matches("(?s).*\\b(story|lore|history|what happened before)\\b.*")) {
         return ph(var0, var1, var2, "lore");
      } else if (var5.matches("(?s).*\\b(bored|boring)\\b.*")) {
         return ph(var0, var1, var2, "bored");
      } else if (var5.matches("(?s).*\\b(scared|afraid|dangerous)\\b.*")) {
         return ph(var0, var1, var2, "dread");
      } else if (var5.matches("(?s).*\\b(dance|party)\\b.*")) {
         return ph(var0, var1, var2, "dance");
      } else if (var5.matches("(?s).*\\b(hi|hello|hey|yo|sup|hiya|howdy|greetings)\\b.*") && var5.length() < 25) {
         return ph(var0, var1, var2, myKing ? "greet_king" : rivalKing ? "greet_rival_king" : aff > 25 ? "greet_friend" : aff < -25 ? "greet_enemy" : "greet");
      } else if (var5.matches("(?s).*\\bwho (are|r) (you|u)\\b.*") || var5.matches("(?s).*\\byour name\\b.*")) {
         return "i'm " + var2.toLowerCase(Locale.ROOT) + ". " + FfaLife.title(var2).toLowerCase(Locale.ROOT) + ".";
      } else if (var5.matches("(?s).*\\bwhere\\b.*")) {
         for (Entry var10 : Campaign.WORLD.entrySet()) {
            if (((String)var10.getKey()).startsWith("place:")) {
               String var17 = ((String)var10.getKey()).substring(6);
               if (mentions(var5, var17) || var5.contains(var17.toLowerCase(Locale.ROOT).split(" ")[0])) {
                  String[] var12 = ((String)var10.getValue()).split(",");
                  return var17.toLowerCase(Locale.ROOT)
                     + "'s at "
                     + var12[0]
                     + ", "
                     + var12[1]
                     + ". "
                     + dir(var0, var2, Double.parseDouble(var12[0]), Double.parseDouble(var12[1]))
                     + ".";
               }
            }
         }

         if (var5.contains("castle") || var5.contains("spawn")) {
            class_243 var15 = Campaign.spawnCastle(var0);
            return "the castle's at spawn, "
               + (int)var15.field_1352
               + ", "
               + (int)var15.field_1350
               + ". "
               + ("Nutopia Alliance".equals(Campaign.WORLD.get("castle")) ? "ours again." : "clown's men are all over it.");
         } else if (!var5.contains("nutopia") && !var5.contains("newtopia")) {
            return Director.line("t_where", "no idea honestly.", "couldn't tell you.", "ask someone at nutopia.");
         } else {
            class_243 var16 = Campaign.nutopia(var0);
            return "nutopia's at " + (int)var16.field_1352 + ", " + (int)var16.field_1350 + ". " + dir(var0, var2, var16.field_1352, var16.field_1350) + ".";
         }
      } else if (var5.contains("clown")) {
         return var8
            ? Director.line(
               "t_clown_n", "the king sees everything. watch your mouth.", "clown built an empire. what did you build?", "long live the nether king."
            )
            : Director.line(
               "t_clown",
               "clown took everything. not for long.",
               "he's got a hundred thousand men and still can't take nutopia.",
               "one day he pays for the castle."
            );
      } else if (var5.contains("ten")) {
         String var13 = Campaign.WORLD.getOrDefault("ten", "hidden");

         return switch (var13) {
            case "nutopia" -> "ten's safe in nutopia. keep it quiet.";
            case "nether" -> "clown has ten. that's bad for all of us.";
            case "dead" -> "ten's gone. don't bring it up.";
            case "free" -> "ten disappeared. smart kid.";
            default -> "everyone wants ten. word is the caves know something.";
         };
      } else if (var5.contains("spoke") || var5.contains("null")) {
         return Director.line("t_null", "spoke doesn't do favours. he does prices.", "null portals open where you least want them.", "never trust null. ever.");
      } else if (var5.contains("parrot")) {
         return Director.line(
            "t_parrot",
            "parrot's holding nutopia together with his bare hands.",
            "first king of unstable. still the best of them.",
            "parrot? he's at nutopia, planning the next raid."
         );
      } else if (!var5.contains("saparata") && !var5.contains("cindercrest")) {
         if (var5.matches("(?s).*\\b(what'?s (going on|happening|up)|news|what happened|whats new)\\b.*")) {
            String var9 = Chronicle.lastHistory();
            return var9 == null
               ? "same as always. clown's winning, we're surviving."
               : "you didn't hear? " + var9.replaceAll("^\\[[^]]*]\\s*", "").toLowerCase(Locale.ROOT);
         } else if (var5.matches("(?s).*\\b(king|ruler|who rules|in charge)\\b.*")) {
            return "clown rules the overworld now. parrot leads nutopia. saparata's still king of cindercrest, if you ask him.";
         } else if (var5.matches("(?s).*\\b(join|recruit|enlist|sign up)\\b.*")) {
            return var8 ? "kneel to clown and you'll eat well." : "parrot takes anyone who can swing a sword. go to nutopia.";
         } else if (var5.matches("(?s).*\\b(thanks|thank you|ty|thx)\\b.*")) {
            return ph(var0, var1, var2, "thanks");
         } else if (var5.matches("(?s).*\\b(noob|trash|bad|ez|idiot|stupid|loser|dumb)\\b.*")) {
            return ph(var0, var1, var2, "insulted");
         } else if (var5.matches("(?s).*\\b(how are you|how r u|you ok|you good)\\b.*")) {
            return ph(var0, var1, var2, Mind.goodMood(var2) ? "how_good" : "how_bad");
         } else {
            return var5.endsWith("?")
               ? ph(var0, var1, var2, var5.length() < 6 ? "confused" : "unknown")
               : (myKing
                  ? Director.line("t_king", "as you say, my king.", "we're with you.", "say the word and we march.", "long live the king.", "understood.", "i'll tell the others.")
                  : ph(var0, var1, var2, aff > 30 ? (FfaLife.R.nextInt(3) == 0 ? "generic" : "agree") : aff < -30 ? "disagree" : FfaLife.R.nextInt(4) == 0 ? "agree" : "generic"));
         }
      } else {
         return "Saparata".equals(var2)
            ? "that castle is mine. i'll take it back."
            : Director.line("t_saps", "saparata wants his castle back more than anything.", "cindercrest burns hot. hope he stays on our side.");
      }
   }

   static void register(CommandDispatcher<class_2168> var0) {
      var0.register(
         (LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)class_2170.method_9247("voicetest")
                  .requires(class_2170.method_71774(class_2170.field_31839)))
               .executes(var0x -> test(((class_2168)var0x.getSource()).method_9207(), "hey, where is nutopia?")))
            .then(
               class_2170.method_9244("words", StringArgumentType.greedyString())
                  .executes(var0x -> test(((class_2168)var0x.getSource()).method_9207(), StringArgumentType.getString(var0x, "words")))
            )
      );
   }

   static int test(class_3222 var0, String var1) {
      MinecraftServer var2 = var0.method_51469().method_8503();
      if (var1.equals("status")) {
         Campaign.tell(
            var0,
            "voice chat: "
               + (Voice.out == null ? "not running" : "running")
               + " | you: "
               + (Voice.out != null && Voice.out.connected(var0.method_5667()) ? "connected" : "not connected"),
            class_124.field_1075
         );

         for (Voice.Tts var4 : Voice.TTS) {
            Campaign.tell(var0, " speak: " + var4.name() + " " + (var4.ready() ? "ready" : "off"), class_124.field_1080);
         }

         for (Voice.Stt var7 : Voice.STT) {
            Campaign.tell(var0, " listen: " + var7.name() + " " + (var7.ready() ? "ready" : "off"), class_124.field_1080);
         }

         Campaign.tell(var0, " brain: " + Brain.status + " | local model: " + Local.status, class_124.field_1080);
         return 1;
      } else {
         Campaign.tell(var0, "speaking: \"" + var1 + "\"", class_124.field_1080);
         Thread var3 = new Thread(
            () -> {
               long var3x = System.currentTimeMillis();
               short[] var5 = Voice.tts(var1, 7);
               long var6 = System.currentTimeMillis();
               String var8 = null;
               String var9 = null;
               String var10 = null;
               if (var5 != null) {
                  byte[] var11 = new byte[var5.length * 2];

                  for (int var12 = 0; var12 < var5.length; var12++) {
                     var11[var12 * 2] = (byte)var5[var12];
                     var11[var12 * 2 + 1] = (byte)(var5[var12] >> 8);
                  }

                  for (Voice.Stt var13 : Voice.STT) {
                     if (var13.ready()) {
                        try {
                           var8 = var13.text(var11);
                           var10 = var13.name();
                           break;
                        } catch (Throwable var17) {
                           var9 = var13.name() + ": " + var17;
                        }
                     }
                  }
               }

               long var18 = System.currentTimeMillis();
               String var20 = var8;
               String var14 = var9;
               String var15 = var10;
               int var16 = var5 == null ? 0 : var5.length * 1000 / 48000;
               var2.execute(
                  () -> {
                     Campaign.tell(
                        var0,
                        "voice: " + (var5 == null ? "FAILED" : var16 + " ms of audio by " + Voice.status + " in " + (var6 - var3x) + " ms"),
                        class_124.field_1075
                     );
                     Campaign.tell(
                        var0,
                        "heard: "
                           + (
                              var20 == null
                                 ? "nothing" + (var14 == null ? " (no recognizer ready)" : " (" + var14 + ")")
                                 : "\"" + var20 + "\" by " + var15 + " in " + (var18 - var6) + " ms"
                           ),
                        class_124.field_1075
                     );
                     UnstableSmp.LOG
                        .info("[Voice] test: tts {} ms audio ({} ms), stt '{}' by {} ({} ms)", new Object[]{var16, var6 - var3x, var20, var15, var18 - var6});
                     if (Voice.out != null && var5 != null) {
                        class_3222 var13x = null;

                        for (class_3222 var15x : var2.method_3760().method_14571()) {
                           if (Bots.isBot(var2, var15x.method_7334().name())
                              && var15x.method_51469() == var0.method_51469()
                              && (var13x == null || var15x.method_5858(var0) < var13x.method_5858(var0))) {
                              var13x = var15x;
                           }
                        }

                        if (var13x != null) {
                           Voice.out.play(var13x, var5, SmpConfig.get().voiceRange);
                        }
                     }

                     if (var20 != null && !var20.isBlank()) {
                        heard(var2, var0, var20, true);
                     }
                  }
               );
            },
            "UnstableSMP-VoiceTest"
         );
         var3.setDaemon(true);
         var3.start();
         return 1;
      }
   }

   private static String dir(MinecraftServer var0, String var1, double var2, double var4) {
      class_3222 var6 = Director.bot(var0, var1);
      if (var6 == null) {
         return "out that way";
      } else {
         double var7 = var2 - var6.method_23317();
         double var9 = var4 - var6.method_23321();
         String[] var11 = new String[]{"south", "south-west", "west", "north-west", "north", "north-east", "east", "south-east"};
         int var12 = (int)Math.round(Math.atan2(-var7, var9) / (Math.PI / 4));
         return "head " + var11[Math.floorMod(var12, 8)] + ", about " + (int)Math.hypot(var7, var9) + " blocks";
      }
   }

   private record Ask(String bot, String player, String text, String act, long at) {
   }
}
