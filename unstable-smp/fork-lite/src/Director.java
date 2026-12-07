package dev.unstablesmp;

import dev.unstablefarlands.story.OrbitalStrikes;
import dev.unstablekingdoms.bots.VexBotBridge;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Map.Entry;
import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_2246;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

final class Director {
   private static final List<Director.Scene> SCENES = new ArrayList<>();
   private static final Map<String, Integer> LAST_LINE = new HashMap<>();
   private static int ids;
   static final float SHELL = 1.6F;

   private Director() {
   }

   static void tick(MinecraftServer var0) {
      Iterator var1 = SCENES.iterator();

      while (var1.hasNext()) {
         Director.Scene var2 = (Director.Scene)var1.next();

         try {
            var2.t++;
            var2.tick(var0);
         } catch (Throwable var5) {
            UnstableSmp.LOG.warn("Director scene {} failed: {}", var2.getClass().getSimpleName(), var5.toString());
            var2.done = true;
         }

         if (var2.done) {
            UnstableSmp.LOG.info("[Director] scene {} ended at t={}", var2.getClass().getSimpleName(), var2.t);

            try {
               var2.end(var0);
            } catch (Throwable var4) {
            }

            var1.remove();
         }
      }
   }

   static String scenesText() {
      if (SCENES.isEmpty()) {
         return "none";
      } else {
         StringBuilder var0 = new StringBuilder();

         for (Director.Scene var2 : SCENES) {
            var0.append(var2.getClass().getSimpleName()).append(" t=").append(var2.t / 20L).append("s");
            if (var2 instanceof Director.War var3) {
               var0.append(" ").append(var3.e.sideA).append(" vs ").append(var3.e.sideB).append(" phase=").append(var3.phase);
            }

            var0.append("; ");
         }

         return var0.toString();
      }
   }

   static void stopAll(MinecraftServer var0) {
      for (Director.Scene var2 : SCENES) {
         try {
            var2.end(var0);
         } catch (Throwable var4) {
         }
      }

      SCENES.clear();
   }

   static boolean holds(FfaLife.Enc var0) {
      for (Director.Scene var2 : SCENES) {
         if (var2 instanceof Director.War var3 && var3.e == var0) {
            return var3.holding;
         }

         if (var2 instanceof Director.Envoy var4 && var4.e == var0) {
            return true;
         }
      }

      return false;
   }

   static void war(MinecraftServer var0, FfaLife.Enc var1) {
      if (!var1.a.isEmpty() && !var1.b.isEmpty()) {
         SCENES.add(new Director.War(var1));
         UnstableSmp.LOG.info("[Director] war staged: {} vs {} at {}", new Object[]{var1.sideA, var1.sideB, var1.center});
         DirectorTools.event("war staged: " + var1.sideA + " vs " + var1.sideB + " at " + DirectorTools.at(var1.center));
      } else {
         UnstableSmp.LOG.info("[Director] war not staged: a={} b={}", var1.a, var1.b);
      }
   }

   static Director.War findWar(String var0) {
      for (Director.Scene var2 : SCENES) {
         if (var2 instanceof Director.War var3
            && !var3.done
            && (var0 == null || var0.isBlank() || var3.e.sideA.equalsIgnoreCase(var0) || var3.e.sideB.equalsIgnoreCase(var0))) {
            return var3;
         }
      }

      return null;
   }

   static String control(MinecraftServer var0, String var1, String var2, int var3) {
      Director.War var4 = findWar(var1);
      if (var4 == null) {
         return "error: no war running" + (var1 == null ? "" : " with " + var1);
      } else {
         boolean var5 = var1 != null && var4.e.sideA.equalsIgnoreCase(var1);
         switch (var2) {
            case "peace":
               if (var4.phase == 0) {
                  var4.peace = true;
                  var4.chargeAt = Math.min(var4.chargeAt, var4.t + 1L);
               } else {
                  var4.makePeace(var0);
               }

               return "peace: both armies go home";
            case "surrender":
               if (var1 == null) {
                  return "error: say which side surrenders";
               } else {
                  if (var5) {
                     var4.e.reserveA = 0;
                  } else {
                     var4.e.reserveB = 0;
                  }

                  if (var4.phase == 0) {
                     var4.charge(var0);
                  }

                  List var8 = var5 ? var4.e.a : var4.e.b;
                  List var9 = var5 ? var4.e.b : var4.e.a;
                  if (!var8.isEmpty() && !var9.isEmpty()) {
                     while (var8.size() >= var9.size() && var8.size() > 1) {
                        String var10 = (String)var8.remove(var8.size() - 1);
                        Bots.despawn(var0, var10);
                     }

                     var4.rout(var0);
                     return var1 + " broke and ran";
                  } else {
                     return "nothing to surrender";
                  }
               }
            case "charge":
               if (var4.phase == 0) {
                  var4.peace = false;
                  var4.chargeAt = var4.t + 1L;
                  return "charging";
               }

               return "already fighting";
            case "reinforce":
               if (var1 == null) {
                  return "error: say which side gets the men";
               }

               if (var5) {
                  var4.e.reserveA = var4.e.reserveA + Math.max(1, var3);
               } else {
                  var4.e.reserveB = var4.e.reserveB + Math.max(1, var3);
               }

               if (var4.startA + var4.startB < 30 && var4.e.reserveA + var4.e.reserveB >= 30) {
                  var4.startA = var4.totalA();
                  var4.startB = var4.totalB();
               }

               return var1 + " reserve now " + (var5 ? var4.e.reserveA : var4.e.reserveB);
            case "status":
               return var4.e.sideA
                  + " "
                  + var4.e.a.size()
                  + "+"
                  + var4.e.reserveA
                  + " vs "
                  + var4.e.sideB
                  + " "
                  + var4.e.b.size()
                  + "+"
                  + var4.e.reserveB
                  + " phase "
                  + var4.phase
                  + (var4.peace ? " (peace agreed)" : "");
            default:
               return "error: unknown action " + var2;
         }
      }
   }

   static String battery(MinecraftServer var0, class_3218 var1, class_243 var2, class_243 var3, Director.Kind var4, int var5) {
      double[] var6 = dir(var2, var3);
      Director.Battery var7 = new Director.Battery(new Director.Gun(var0, var1, var2, var6, var4), var3, Math.max(1, Math.min(30, var5)));
      SCENES.add(var7);
      return var4 + " set up at " + DirectorTools.at(var2) + ", " + var7.shots + " shots at " + DirectorTools.at(var3);
   }

   static String gate(MinecraftServer var0, class_3218 var1, class_243 var2, class_243 var3, int var4, String var5, String var6) {
      Director.Gate var7 = new Director.Gate(new Director.Portal(var0, var1, var2, dir(var2, var3)), var1, Math.max(1, Math.min(12, var4)), var5, var6);
      SCENES.add(var7);
      return "portal opened at " + DirectorTools.at(var2) + ", " + var7.n + " NULL coming through";
   }

   static void envoy(MinecraftServer var0, class_3218 var1, FfaLife.Enc var2, String var3, String var4) {
      SCENES.add(new Director.Envoy(var0, var1, var2, var3, var4));
   }

   static double[] dir(class_243 var0, class_243 var1) {
      double var2 = var1.field_1352 - var0.field_1352;
      double var4 = var1.field_1350 - var0.field_1350;
      double var6 = Math.max(1.0E-4, Math.hypot(var2, var4));
      return new double[]{var2 / var6, var4 / var6};
   }

   static class_243 at(class_3218 var0, class_243 var1, double[] var2, double var3, double var5) {
      double var7 = var1.field_1352 + var2[0] * var3 - var2[1] * var5;
      double var9 = var1.field_1350 + var2[1] * var3 + var2[0] * var5;
      class_243 var11 = FfaLife.ground(var0, var7, var9);
      return var11 != null ? var11 : new class_243(var7, var1.field_1351, var9);
   }

   static class_243 rank(class_3218 var0, class_243 var1, double[] var2, int var3, int var4) {
      if (var3 == 0) {
         return at(var0, var1, var2, 2.5, 0.0);
      } else {
         int var5 = var3 - 1;
         int var6 = Math.max(4, Math.min(9, (var4 - 1 + 1) / 2 + 1));
         int var7 = var5 / var6;
         int var8 = var5 % var6;
         int var9 = Math.min(var6, var4 - 1 - var7 * var6);
         double var10 = (var8 - (var9 - 1) / 2.0) * 3.0;
         return at(var0, var1, var2, -var7 * 3.0, var10);
      }
   }

   static class_243 ring(class_3218 var0, class_243 var1, int var2, int var3, double var4) {
      double var6 = (Math.PI * 2) * var2 / Math.max(1, var3);
      class_243 var8 = FfaLife.ground(var0, var1.field_1352 + Math.cos(var6) * var4, var1.field_1350 + Math.sin(var6) * var4);
      return var8 != null ? var8 : new class_243(var1.field_1352 + Math.cos(var6) * var4, var1.field_1351, var1.field_1350 + Math.sin(var6) * var4);
   }

   static class_3222 bot(MinecraftServer var0, String var1) {
      return var1 == null ? null : var0.method_3760().method_14566(var1);
   }

   static class_243 pos(class_3222 var0) {
      return new class_243(var0.method_23317(), var0.method_23318(), var0.method_23321());
   }

   static class_243 mean(MinecraftServer var0, List<String> var1, class_243 var2) {
      double var3 = 0.0;
      double var5 = 0.0;
      double var7 = 0.0;
      int var9 = 0;

      for (String var11 : var1) {
         class_3222 var12 = bot(var0, var11);
         if (var12 != null) {
            var3 += var12.method_23317();
            var5 += var12.method_23318();
            var7 += var12.method_23321();
            var9++;
         }
      }

      return var9 == 0 ? var2 : new class_243(var3 / var9, var5 / var9, var7 / var9);
   }

   static void hold(String var0) {
      try {
         VexBotBridge.clearHunt(var0);
      } catch (Throwable var2) {
      }
   }

   static void look(String var0, String var1) {
      try {
         if (var1 == null) {
            VexBotBridge.clearLookAt(var0);
         } else {
            VexBotBridge.lookAt(var0, var1);
         }
      } catch (Throwable var3) {
      }
   }

   static void stop(String var0) {
      try {
         VexBotBridge.stopWalking(var0);
      } catch (Throwable var2) {
      }
   }

   static String f(double var0) {
      return String.format(Locale.ROOT, "%.2f", var0);
   }

   static String xyz(class_243 var0) {
      return f(var0.field_1352) + " " + f(var0.field_1351) + " " + f(var0.field_1350);
   }

   static void sound(MinecraftServer var0, class_243 var1, String var2, double var3, double var5) {
      FfaLife.cmd(var0, "playsound " + var2 + " master @a " + xyz(var1) + " " + f(var3) + " " + f(var5));
   }

   static void particles(MinecraftServer var0, class_243 var1, String var2, double var3, int var5) {
      FfaLife.cmd(var0, "particle " + var2 + " " + xyz(var1) + " " + f(var3) + " " + f(var3) + " " + f(var3) + " 0.05 " + var5 + " force");
   }

   static String line(String var0, String... var1) {
      int var2 = LAST_LINE.getOrDefault(var0, -1);
      int var3 = FfaLife.R.nextInt(var1.length);
      if (var1.length > 1 && var3 == var2) {
         var3 = (var3 + 1 + FfaLife.R.nextInt(var1.length - 1)) % var1.length;
      }

      LAST_LINE.put(var0, var3);
      return var1[var3];
   }

   static void speak(MinecraftServer var0, String var1, String var2) {
      if (var2 == null || var2.isBlank()) return;
      // unprompted lines: nobody says the same thing twice, and no bot echoes what another just said
      if (!Chat.replying && Chat.repeat(var1, var2)) return;
      Chat.said(var1, var2);
      DirectorTools.event("said <" + FfaLife.title(var1) + "> " + var2);
      Talk.spoke(var1);
      class_3222 var3 = bot(var0, var1);
      if (var3 != null) {
         for (class_3222 var5 : FfaLife.watchers(var0)) {
            if (var5.method_51469() == var3.method_51469() && var5.method_5858(var3) < 8100.0) {
               var5.method_64398(Txt.text("[" + FfaLife.title(var1) + "] <" + var1 + "> " + var2, class_124.field_1068));
            }
         }

         Voice.say(var0, var1, var2);
      }
   }

   static void holdItem(MinecraftServer var0, String var1, String var2, int var3) {
      FfaLife.cmd(var0, "item replace entity " + var1 + " weapon.mainhand with " + var2 + " " + var3);
   }

   static String facing(double[] var0) {
      return Math.abs(var0[0]) > Math.abs(var0[1]) ? (var0[0] > 0.0 ? "east" : "west") : (var0[1] > 0.0 ? "south" : "north");
   }

   static double[] lob(class_243 var0, class_243 var1, int var2) {
      double var3 = 0.0;
      double var5 = 1.0;

      for (int var7 = 0; var7 < var2; var7++) {
         var3 += var5;
         var5 *= 0.98;
      }

      double var12 = 0.0;
      double var9 = 0.0;

      for (int var11 = 0; var11 < var2; var11++) {
         var9 -= 0.04;
         var12 += var9;
         var9 *= 0.98;
      }

      return new double[]{
         (var1.field_1352 - var0.field_1352) / var3, (var1.field_1351 - var0.field_1351 - var12) / var3, (var1.field_1350 - var0.field_1350) / var3
      };
   }

   static class_243 norm(class_243 var0, class_243 var1, double var2) {
      double var4 = var1.field_1352 - var0.field_1352;
      double var6 = var1.field_1351 - var0.field_1351;
      double var8 = var1.field_1350 - var0.field_1350;
      double var10 = Math.max(1.0E-4, Math.sqrt(var4 * var4 + var6 * var6 + var8 * var8));
      return new class_243(var4 / var10 * var2, var6 / var10 * var2, var8 / var10 * var2);
   }

   static String motion(class_243 var0) {
      return "Motion:[" + f(var0.field_1352) + "d," + f(var0.field_1351) + "d," + f(var0.field_1350) + "d]";
   }

   static void add(Director.Scene var0) {
      SCENES.add(var0);
   }

   static List<String> describe() {
      ArrayList var0 = new ArrayList();

      for (Director.Scene var2 : SCENES) {
         String var3 = var2.getClass().getSimpleName() + " t=" + var2.t;
         if (var2 instanceof Director.War var4) {
            var3 = var3
               + " phase="
               + new String[]{"muster/standoff", "fight", "capture", "victory"}[Math.min(3, var4.phase)]
               + " "
               + var4.e.sideA
               + " vs "
               + var4.e.sideB;
         } else if (var2 instanceof Director.Envoy var5) {
            var3 = var3 + " phase=" + var5.phase + " " + var5.guest + " -> " + var5.host;
         }

         var0.add(var3);
      }

      return var0;
   }

   static final class Battery extends Director.Scene {
      final Director.Gun g;
      final class_243 target;
      int shots;

      Battery(Director.Gun var1, class_243 var2, int var3) {
         this.g = var1;
         this.target = var2;
         this.shots = var3;
         var1.next = 40L;
      }

      @Override
      void tick(MinecraftServer var1) {
         if (this.shots > 0 && this.t >= this.g.next) {
            this.g.fire(var1, this.target, List.of(this.target));
            this.shots--;
            this.g.next = this.t + this.g.cooldown();
         }

         if (this.shots <= 0 && this.t > this.g.next + 100L) {
            this.done = true;
         }
      }

      @Override
      void end(MinecraftServer var1) {
         this.g.remove(var1);
      }
   }

   static final class Envoy extends Director.Scene {
      boolean courted;
      static final String[][] OFFERS = new String[][]{
         {"minecraft:netherite_scrap", "8", "eight netherite scrap"},
         {"minecraft:ender_pearl", "16", "a stack of pearls"},
         {"minecraft:totem_of_undying", "2", "two totems"},
         {"minecraft:enchanted_golden_apple", "3", "three god apples"},
         {"minecraft:mace", "1", "a mace"},
         {"minecraft:end_crystal", "8", "eight crystals"},
         {"minecraft:elytra", "1", "an elytra"},
         {"minecraft:diamond_block", "6", "six diamond blocks"},
         {"minecraft:trident", "1", "a trident"},
         {"minecraft:wither_skeleton_skull", "3", "three wither skulls"}
      };
      final FfaLife.Enc e;
      final class_3218 w;
      final String host;
      final String guest;
      final int id = ++Director.ids;
      final String tag;
      final boolean ghast;
      String king;
      String envoy;
      class_243 throne;
      double[] f;
      class_243 from;
      class_243 stop;
      class_243 cur;
      int phase;
      long phaseAt;
      String[] offer;
      String[] ask;
      int verdict;
      class_243 home;

      /** Is a real player near the envoy, or riding with him? */
      boolean watched(MinecraftServer var1) {
         for (class_3222 p : FfaLife.reals(var1)) {
            if (p.method_51469() == this.w && p.method_73189().method_1022(this.cur) < 96.0) return true;
         }
         return false;
      }

      Envoy(MinecraftServer var1, class_3218 var2, FfaLife.Enc var3, String var4, String var5) {
         this.e = var3;
         this.w = var2;
         this.host = var4;
         this.guest = var5;
         this.tag = "usd_env" + this.id;
         this.ghast = FfaLife.R.nextInt(100) < 45;
         this.offer = OFFERS[FfaLife.R.nextInt(OFFERS.length)];

         do {
            this.ask = OFFERS[FfaLife.R.nextInt(OFFERS.length)];
         } while (this.ask == this.offer);

         int var6 = FfaLife.R.nextInt(100);
         this.verdict = var6 < 55 ? 0 : (var6 < 80 ? 1 : 2);
      }

      @Override
      void tick(MinecraftServer var1) {
         if (!this.courted) {
            if (this.t % 5L == 1L) {
               this.court(var1);
            }

            if (!this.courted && this.t > 200L) {
               this.done = true;
            }
         } else if (this.king != null && Director.bot(var1, this.king) != null) {
            switch (this.phase) {
               case 0:
                  this.ride(var1, this.stop, this.ghast ? 0.32 : 0.45, 1);
                  break;
               case 1:
                  this.audience(var1);
                  break;
               case 2:
                  // he rides back to his own kingdom - the real place - and only leaves the story where nobody sees him
                  if (this.home == null) {
                     try {
                        this.home = Plans.siteOf(this.guest);
                     } catch (Throwable ignored) {
                     }
                     if (this.home == null) {
                        double hx = this.from.field_1352 - this.throne.field_1352, hz = this.from.field_1350 - this.throne.field_1350, hl = Math.max(1.0, Math.hypot(hx, hz));
                        this.home = new class_243(this.throne.field_1352 + hx / hl * 700.0, this.from.field_1351, this.throne.field_1350 + hz / hl * 700.0);
                     }
                     class_243 g = FfaLife.ground(this.w, this.home.field_1352, this.home.field_1350);
                     this.home = g != null ? g.method_1031(0.0, this.ghast ? 3.0 : 0.0, 0.0) : this.home;
                     FfaLife.tellNear(var1, this.cur, 40.0, Txt.text("The envoy heads home to " + this.guest + " (" + (int) this.home.field_1352 + ", " + (int) this.home.field_1350 + ")", class_124.field_1080));
                  }
                  class_243 aim = this.home;
                  if (this.ghast && this.cur.method_1022(this.home) > 60.0) aim = new class_243(this.home.field_1352, Math.max(this.home.field_1351 + 25.0, this.cur.field_1351), this.home.field_1350);
                  this.ride(var1, aim, this.ghast ? 0.8 : 0.6, 3);
                  if (this.t % 20L == 0L && !this.watched(var1)) this.phase = 4;
                  break;
               default:
                  this.done = true;
            }
         } else {
            this.done = true;
         }
      }

      void court(MinecraftServer var1) {
         if (this.e.a.isEmpty()) {
            this.done = true;
         } else {
            this.king = this.e.a.get(0);
            class_3222 var2 = Director.bot(var1, this.king);
            if (var2 != null) {
               this.courted = true;
               this.throne = Director.pos(var2);
               FfaLife.TITLES.put(this.king, "King of " + this.host);
               double var3 = FfaLife.R.nextDouble() * Math.PI * 2.0;
               this.f = new double[]{Math.cos(var3), Math.sin(var3)};
               Director.holdItem(var1, this.king, "minecraft:golden_sword", 1);
               FfaLife.cmd(var1, "item replace entity " + this.king + " armor.head with minecraft:golden_helmet 1");
               class_243 var5 = Director.at(this.w, this.throne, this.f, 30.0, 0.0);

               for (int var6 = 1; var6 < this.e.a.size(); var6++) {
                  int var7 = (var6 - 1) / 2;
                  double var8 = (var6 % 2 == 1 ? -1 : 1) * (2.4 + var7 * 1.6);
                  String var10 = this.e.a.get(var6);
                  class_243 var11 = Director.at(this.w, this.throne, this.f, 0.6 + var7 * 1.4, var8);
                  Director.hold(var10);
                  FfaLife.walk(var1, var10, var11);
                  FfaLife.later(var1, 50, () -> {
                     class_3222 var4 = Director.bot(var1, var10);
                     if (var4 != null && var4.method_5707(var11) < 25.0) {
                        FfaLife.cmd(var1, "tp " + var10 + " " + Director.xyz(var11) + " facing " + Director.xyz(var5.method_1031(0.0, 1.5, 0.0)));
                     }
                  });
               }

               this.from = Director.at(this.w, this.throne, this.f, 46.0, 0.0);
               this.stop = Director.at(this.w, this.throne, this.f, this.ghast ? 10.0 : 7.0, 0.0);
               if (this.ghast) {
                  this.from = this.from.method_1031(0.0, 18.0, 0.0);
                  this.stop = this.stop.method_1031(0.0, 1.0, 0.0);
               }

               this.cur = this.from;
               this.envoy = FfaLife.name("Envoy_" + this.guest.replace(" ", "").substring(0, Math.min(6, this.guest.replace(" ", "").length())));
               class_1799[] var12 = FfaLife.real(var1, new String[]{"Envoy", "Merchant", "Trader"}, FfaLife.soldier("gold"));
               boolean var13 = FfaLife.spawn(var1, this.w, this.envoy, this.from, var12);
               UnstableSmp.LOG
                  .info(
                     "[Director] envoy {} by {} from {} -> {} spawned={}",
                     new Object[]{this.envoy, this.ghast ? "ghast" : "horse", this.from, this.stop, var13}
                  );
               if (!var13) {
                  this.done = true;
               } else {
                  this.e.b.add(this.envoy);
                  Director.hold(this.envoy);
                  FfaLife.TITLES.put(this.envoy, "Envoy of " + this.guest);
                  String var14 = this.ghast
                     ? "minecraft:happy_ghast "
                        + Director.xyz(this.from)
                        + " {Tags:[\""
                        + this.tag
                        + "\"],PersistenceRequired:1b,equipment:{body:{id:\"minecraft:white_harness\",count:1}}}"
                     : "minecraft:horse "
                        + Director.xyz(this.from)
                        + " {Tags:[\""
                        + this.tag
                        + "\"],Tame:1b,Variant:"
                        + FfaLife.R.nextInt(7)
                        + ",PersistenceRequired:1b,equipment:{saddle:{id:\"minecraft:saddle\",count:1},body:{id:\"minecraft:golden_horse_armor\",count:1}}}";
                  FfaLife.cmd(var1, "summon " + var14);
                  String var9 = this.envoy;
                  FfaLife.later(var1, 4, () -> {
                     FfaLife.cmd(var1, "ride " + var9 + " mount @e[tag=" + this.tag + ",limit=1]");
                     Director.holdItem(var1, var9, this.offer[0], Integer.parseInt(this.offer[1]));
                  });

                  for (String var16 : this.e.a) {
                     Director.look(var16, this.envoy);
                  }

                  FfaLife.tellNear(
                     var1, this.throne, 140.0, Txt.text("⚑ An envoy from " + this.guest + " is riding to the court of " + this.host, class_124.field_1054)
                  );
               }
            }
         }
      }

      void ride(MinecraftServer var1, class_243 var2, double var3, int var5) {
         double var6 = var2.field_1352 - this.cur.field_1352;
         double var8 = var2.field_1351 - this.cur.field_1351;
         double var10 = var2.field_1350 - this.cur.field_1350;
         double var12 = Math.sqrt(var6 * var6 + var8 * var8 + var10 * var10);
         if (var12 < 0.6) {
            this.arrive(var1, var5);
         } else {
            double var14 = Math.min(1.0, var3 / var12);
            double var16 = this.cur.field_1351 + var8 * var14;
            if (!this.ghast) {
               class_243 var18 = FfaLife.ground(this.w, this.cur.field_1352 + var6 * var14, this.cur.field_1350 + var10 * var14);
               if (var18 != null) {
                  var16 = var18.field_1351;
               }
            }

            this.cur = new class_243(this.cur.field_1352 + var6 * var14, var16, this.cur.field_1350 + var10 * var14);
            if (var5 == 1 && this.t % 20L == 0L) {
               FfaLife.cmd(var1, "ride " + this.envoy + " mount @e[tag=" + this.tag + ",limit=1]");
            }

            FfaLife.cmd(
               var1,
               "tp @e[tag="
                  + this.tag
                  + ",limit=1] "
                  + Director.xyz(this.cur)
                  + " facing "
                  + Director.f(var2.field_1352)
                  + " "
                  + Director.f(this.cur.field_1351)
                  + " "
                  + Director.f(var2.field_1350)
            );
            if (!this.ghast && this.t % 7L == 0L) {
               Director.sound(var1, this.cur, "minecraft:entity.horse.gallop", 0.8, 1.0);
            }
         }
      }

      void arrive(MinecraftServer var1, int var2) {
         if (var2 == 1) {
            FfaLife.cmd(var1, "ride " + this.envoy + " dismount");
            class_243 var3 = Director.at(this.w, this.throne, this.f, 3.0, 0.0);
            FfaLife.cmd(
               var1,
               "tp "
                  + this.envoy
                  + " "
                  + Director.xyz(
                     this.ghast
                        ? Director.at(this.w, this.throne, this.f, 6.0, 0.0)
                        : (Director.bot(var1, this.envoy) != null ? Director.pos(Director.bot(var1, this.envoy)) : var3)
                  )
            );
            FfaLife.walk(var1, this.envoy, var3);
            Director.look(this.envoy, this.king);
            Director.look(this.king, this.envoy);
            this.phase = 1;
            this.phaseAt = this.t;
         } else {
            this.phase = 4;
         }
      }

      void audience(MinecraftServer var1) {
         long var2 = this.t - this.phaseAt;
         if (var2 == 60L) {
            Director.speak(
               var1,
               this.envoy,
               Director.line(
                  "envoy_open",
                  this.host + ". " + this.guest + " sends " + this.offer[2] + ".",
                  "greetings from " + this.guest + ". I bring " + this.offer[2] + ".",
                  "my king offers you " + this.offer[2] + ", " + this.host + "."
               )
            );
         } else if (var2 == 110L) {
            Director.speak(
               var1,
               this.envoy,
               Director.line("envoy_ask", "in return we want " + this.ask[2] + ".", "we ask " + this.ask[2] + " for it.", "all we need is " + this.ask[2] + ".")
            );
         } else if (var2 == 170L) {
            switch (this.verdict) {
               case 0:
                  Director.speak(var1, this.king, Director.line("king_yes", "deal.", "fair. take it.", "done. tell your king we're friends now.", "agreed."));
                  Director.holdItem(var1, this.king, this.offer[0], Integer.parseInt(this.offer[1]));
                  Director.holdItem(var1, this.envoy, this.ask[0], Integer.parseInt(this.ask[1]));
                  Director.sound(var1, this.throne, "minecraft:entity.villager.yes", 1.5, 1.0);
                  break;
               case 1:
                  Director.speak(var1, this.king, Director.line("king_no", "no. get out of my court.", "that's an insult. leave.", "not for that. go home."));
                  Director.sound(var1, this.throne, "minecraft:entity.villager.no", 1.5, 1.0);
                  break;
               default:
                  Director.speak(
                     var1, this.king, Director.line("king_seize", "you came here alone? seize him.", "guards. take him.", "your king sent a spy. grab him.")
                  );
                  int var4 = Math.max(1, this.e.a.size() - 1);
                  class_3222 var5 = Director.bot(var1, this.envoy);
                  if (var5 != null) {
                     for (int var6 = 1; var6 < this.e.a.size(); var6++) {
                        FfaLife.walk(var1, this.e.a.get(var6), Director.ring(this.w, Director.pos(var5), var6 - 1, var4, 2.8));
                        Director.look(this.e.a.get(var6), this.envoy);
                     }
                  }

                  FfaLife.cmd(var1, "effect give " + this.envoy + " minecraft:slowness 20 6 true");
            }
         } else if (var2 == 230L) {
            if (this.verdict == 2) {
               for (int var7 = 1; var7 < this.e.a.size(); var7++) {
                  Bots.attack(this.e.a.get(var7), this.envoy);
               }

               this.phase = 4;
               return;
            }

            FfaLife.walk(var1, this.envoy, this.ghast ? Director.at(this.w, this.throne, this.f, 9.5, 0.0) : Director.at(this.w, this.throne, this.f, 7.0, 0.0));
         } else if (var2 == 300L) {
            class_243 var8 = this.cur;
            FfaLife.cmd(var1, "tp " + this.envoy + " " + Director.xyz(var8.method_1031(0.0, this.ghast ? 4.5 : 1.0, 0.0)));
            FfaLife.cmd(var1, "ride " + this.envoy + " mount @e[tag=" + this.tag + ",limit=1]");
            Director.look(this.envoy, null);
            this.phase = 2;
         }
      }

      @Override
      void end(MinecraftServer var1) {
         FfaLife.cmd(var1, "tag @e[tag=" + this.tag + "] remove " + this.tag);
         if (this.envoy != null && this.verdict != 2) {
            this.e.b.remove(this.envoy);
            Bots.despawn(var1, this.envoy);
         }

         for (String var3 : this.e.a) {
            Director.look(var3, null);
         }
      }
   }

   static final class Gate extends Director.Scene {
      final Director.Portal p;
      final class_3218 w;
      final int n;
      final String target;
      final String side;
      int out;
      final List<String> army = new ArrayList<>();

      Gate(Director.Portal var1, class_3218 var2, int var3, String var4, String var5) {
         this.p = var1;
         this.w = var2;
         this.n = var3;
         this.target = var4;
         this.side = var5;
      }

      @Override
      void tick(MinecraftServer var1) {
         if (this.out < this.n && this.t > 30L && this.t % 25L == 0L) {
            String var2 = FfaLife.name("Null");
            if (FfaLife.spawn(
               var1,
               this.w,
               var2,
               this.p.mouth,
               FfaLife.real(var1, new String[]{"Null", "NullSoldier", "null_soldier", "NULL_Army"}, FfaLife.soldier("netherite"))
            )) {
               this.army.add(var2);
               if (this.side != null) {
                  FfaLife.TITLES.put(var2, this.side + " NULL");
                  Director.War var3 = Director.findWar(this.side);
                  if (var3 != null) {
                     (var3.e.sideA.equalsIgnoreCase(this.side) ? var3.e.a : var3.e.b).add(var2);
                  }
               }

               FfaLife.later(var1, 5, () -> {
                  FfaLife.cmd(var1, "effect give " + var2 + " minecraft:fire_resistance 300 0 true");
                  if (this.target != null && !this.target.isBlank()) {
                     Bots.attack(var2, this.target);
                  }
               });
            }

            this.out++;
         }

         if (this.out >= this.n && this.t > 30 + this.n * 25 + 400) {
            this.done = true;
         }
      }

      @Override
      void end(MinecraftServer var1) {
         this.p.remove(var1);
      }
   }

   static final class Gun {
      final class_3218 w;
      final Director.Kind kind;
      final Map<class_2338, class_2680> saved = new HashMap<>();
      class_243 muzzle;
      class_2338 lamp;
      Director.Portal sky;
      long next;
      static boolean stormed;

      Gun(MinecraftServer var1, class_3218 var2, class_243 var3, double[] var4, Director.Kind var5) {
         this.w = var2;
         this.kind = var5;
         int var6 = (int)Math.floor(var3.field_1352);
         int var7 = (int)Math.floor(var3.field_1351);
         int var8 = (int)Math.floor(var3.field_1350);
         if (var5 == Director.Kind.CARTS) {
            this.muzzle = var3;
         } else {
            for (int var9 = var6 - 1; var9 <= var6 + 1; var9++) {
               for (int var10 = var8 - 1; var10 <= var8 + 1; var10++) {
                  for (int var11 = var7 - 1; var11 <= var7 + 3; var11++) {
                     class_2338 var12 = new class_2338(var9, var11, var10);
                     this.saved.put(var12, var2.method_8320(var12));
                  }
               }
            }

            String var17 = Director.facing(var4);
            String var18 = Director.facing(new double[]{-var4[0], -var4[1]});
            int var19 = var6 - (int)Math.round(var4[0]);
            int var20 = var8 - (int)Math.round(var4[1]);
            String var13 = " " + var6 + " ";
            FfaLife.cmd(
               var1,
               "fill "
                  + (var6 - 1)
                  + " "
                  + (var7 - 1)
                  + " "
                  + (var8 - 1)
                  + " "
                  + (var6 + 1)
                  + " "
                  + (var7 - 1)
                  + " "
                  + (var8 + 1)
                  + " minecraft:polished_blackstone_bricks"
            );
            FfaLife.cmd(var1, "fill " + (var6 - 1) + " " + var7 + " " + (var8 - 1) + " " + (var6 + 1) + " " + (var7 + 3) + " " + (var8 + 1) + " minecraft:air");
            this.lamp = new class_2338(var19, var7, var20);
            String var14 = "setblock " + var19 + " " + var7 + " " + var20 + " minecraft:redstone_lamp";
            double var15 = 1.6;
            switch (var5) {
               case TNT:
                  set(var1, var6, var7, var8, "minecraft:obsidian");
                  set(var1, var6, var7 + 1, var8, "minecraft:dispenser[facing=" + var17 + "]");
                  FfaLife.cmd(var1, var14);
                  set(var1, var19, var7 + 1, var20, "minecraft:repeater[facing=" + var18 + "]");
                  break;
               case VOLLEY:
                  set(var1, var6, var7, var8, "minecraft:dispenser[facing=" + var17 + "]");
                  set(var1, var6, var7 + 1, var8, "minecraft:target");
                  FfaLife.cmd(var1, var14);
                  var15 = 0.6;
                  break;
               case WITHER:
                  set(var1, var6, var7, var8, "minecraft:soul_sand");
                  set(var1, var6, var7 + 1, var8, "minecraft:soul_sand");
                  set(var1, var6, var7 + 2, var8, "minecraft:wither_skeleton_skull");
                  set(var1, var19, var7 + 1, var20, "minecraft:wither_skeleton_skull");
                  FfaLife.cmd(var1, var14);
                  var15 = 2.4;
                  break;
               case AUTO:
                  set(var1, var6, var7, var8, "minecraft:iron_block");
                  set(var1, var6, var7 + 1, var8, "minecraft:dispenser[facing=" + var17 + "]");
                  set(var1, var19, var7 + 1, var20, "minecraft:observer[facing=" + var17 + "]");
                  FfaLife.cmd(var1, var14);
                  break;
               case STORM:
                  set(var1, var6, var7, var8, "minecraft:oxidized_cut_copper");
                  set(var1, var6, var7 + 1, var8, "minecraft:copper_block");
                  set(var1, var6, var7 + 2, var8, "minecraft:lightning_rod");
                  FfaLife.cmd(var1, var14);
                  var15 = 3.0;
                  break;
               case FIREBALL:
                  set(var1, var6, var7, var8, "minecraft:magma_block");
                  set(var1, var6, var7 + 1, var8, "minecraft:dispenser[facing=" + var17 + "]");
                  set(var1, var19, var7, var20, "minecraft:netherrack");
                  set(var1, var19, var7 + 1, var20, "minecraft:fire");
                  this.lamp = null;
                  break;
               case FIREWORK:
                  set(var1, var6, var7, var8, "minecraft:crafter");
                  set(var1, var6, var7 + 1, var8, "minecraft:dispenser[facing=up]");
                  FfaLife.cmd(var1, var14);
                  break;
               case ANVIL:
                  set(var1, var6, var7, var8, "minecraft:iron_block");
                  set(var1, var6, var7 + 1, var8, "minecraft:anvil");
                  set(var1, var6, var7 + 2, var8, "minecraft:iron_bars");
                  FfaLife.cmd(var1, var14);
            }

            this.muzzle = new class_243(var6 + 0.5 + var4[0] * 0.9, var7 + var15, var8 + 0.5 + var4[1] * 0.9);
            Director.particles(var1, new class_243(var6 + 0.5, var7 + 1, var8 + 0.5), "minecraft:large_smoke", 0.6, 20);
            Director.sound(var1, this.muzzle, "minecraft:block.anvil.place", 1.0, 0.7);
         }
      }

      static void set(MinecraftServer var0, int var1, int var2, int var3, String var4) {
         FfaLife.cmd(var0, "setblock " + var1 + " " + var2 + " " + var3 + " " + var4);
      }

      int cooldown() {
         return switch (this.kind) {
            case TNT -> 70;
            case VOLLEY -> 90;
            case WITHER -> 100;
            case AUTO -> 110;
            case STORM -> 160;
            case FIREBALL -> 80;
            case FIREWORK -> 90;
            case ANVIL -> 120;
            case CARTS -> 140;
         };
      }

      void flash(MinecraftServer var1) {
         if (this.lamp != null) {
            class_2338 var2 = this.lamp;
            set(var1, var2.method_10263(), var2.method_10264(), var2.method_10260(), "minecraft:redstone_lamp[lit=true]");
            FfaLife.later(var1, 12, () -> set(var1, var2.method_10263(), var2.method_10264(), var2.method_10260(), "minecraft:redstone_lamp[lit=false]"));
         }
      }

      void fire(MinecraftServer var1, class_243 var2, List<class_243> var3) {
         this.flash(var1);
         class_243 var4 = this.muzzle;
         switch (this.kind) {
            case TNT:
               class_243 var16 = var2.method_1031(FfaLife.R.nextGaussian() * 2.0, 0.0, FfaLife.R.nextGaussian() * 2.0);
               int var21 = 38 + FfaLife.R.nextInt(6);
               double[] var24 = Director.lob(var4, var16, var21);
               FfaLife.cmd(
                  var1,
                  "summon minecraft:tnt "
                     + Director.xyz(var4)
                     + " {fuse:"
                     + var21
                     + "s,explosion_power:1.6f,Motion:["
                     + Director.f(var24[0])
                     + "d,"
                     + Director.f(var24[1])
                     + "d,"
                     + Director.f(var24[2])
                     + "d]}"
               );
               Director.sound(var1, var4, "minecraft:entity.generic.explode", 1.2, 1.6);
               Director.particles(var1, var4, "minecraft:flame", 0.3, 25);
               Director.particles(var1, var4, "minecraft:large_smoke", 0.4, 15);
               break;
            case VOLLEY:
               Director.sound(var1, var4, "minecraft:block.dispenser.launch", 2.0, 0.8);

               for (int var15 = 0; var15 < 10; var15++) {
                  class_243 var20 = var2.method_1031(FfaLife.R.nextGaussian() * 2.5, 0.0, FfaLife.R.nextGaussian() * 2.5);
                  double[] var23 = Director.lob(var4, var20, 26);
                  FfaLife.cmd(
                     var1,
                     "summon minecraft:arrow "
                        + Director.xyz(var4)
                        + " {pickup:0b,damage:3.0d,Motion:["
                        + Director.f(var23[0] * 1.25)
                        + "d,"
                        + Director.f(var23[1] * 1.05)
                        + "d,"
                        + Director.f(var23[2] * 1.25)
                        + "d]}"
                  );
               }
               break;
            case WITHER:
               Director.sound(var1, var4, "minecraft:entity.wither.shoot", 2.0, 0.9);

               for (int var14i = 0; var14i < 3; var14i++) { int var14 = var14i;
                  FfaLife.later(
                     var1,
                     var14 * 5,
                     () -> {
                        class_243 var4x = var2.method_1031(FfaLife.R.nextGaussian() * 1.5, 1.0, FfaLife.R.nextGaussian() * 1.5);
                        boolean var5x = FfaLife.R.nextInt(4) == 0;
                        FfaLife.cmd(
                           var1,
                           "summon minecraft:wither_skull "
                              + Director.xyz(var4)
                              + " {dangerous:"
                              + (var5x ? "1b" : "0b")
                              + ",acceleration_power:0.08d,"
                              + Director.motion(Director.norm(var4, var4x, 0.6))
                              + "}"
                        );
                        if (var14 == 0) {
                           Director.particles(var1, var4, "minecraft:soul_fire_flame", 0.3, 20);
                        }
                     }
                  );
               }
               break;
            case AUTO:
               for (int var13i = 0; var13i < 6; var13i++) { int var13 = var13i;
                  FfaLife.later(
                     var1,
                     var13 * 4,
                     () -> {
                        class_243 var4x = var2.method_1031(FfaLife.R.nextGaussian() * 3.0, 0.0, FfaLife.R.nextGaussian() * 3.0);
                        double[] var5x = Director.lob(var4, var4x, 24);
                        FfaLife.cmd(
                           var1,
                           "summon minecraft:tnt "
                              + Director.xyz(var4)
                              + " {fuse:24s,explosion_power:1.6f,Motion:["
                              + Director.f(var5x[0])
                              + "d,"
                              + Director.f(var5x[1])
                              + "d,"
                              + Director.f(var5x[2])
                              + "d]}"
                        );
                        Director.sound(var1, var4, "minecraft:block.dispenser.launch", 1.5, 1.4 + var13 * 0.05);
                        Director.particles(var1, var4, "minecraft:smoke", 0.2, 8);
                     }
                  );
               }
               break;
            case STORM:
               if (!stormed) {
                  stormed = true;
                  FfaLife.cmd(var1, "weather thunder 90");
                  FfaLife.later(var1, 1800, () -> stormed = false);
               }

               Director.sound(var1, var4, "minecraft:item.trident.thunder", 3.0, 0.8);
               Director.particles(var1, var4, "minecraft:electric_spark", 0.5, 40);
               List var12 = var3.isEmpty() ? List.of(var2) : var3;

               for (int var19 = 0; var19 < 3; var19++) {
                  class_243 var22 = (class_243)var12.get(FfaLife.R.nextInt(var12.size()));
                  Regen.mark(this.w, (int)Math.floor(var22.field_1352), (int)Math.floor(var22.field_1351), (int)Math.floor(var22.field_1350), 5);
                  FfaLife.later(var1, 6 + var19 * 7, () -> FfaLife.cmd(var1, "summon minecraft:lightning_bolt " + Director.xyz(var22)));
               }
               break;
            case FIREBALL:
               Director.sound(var1, var4, "minecraft:entity.ghast.shoot", 2.0, 0.8);
               class_243 var11 = var2.method_1031(FfaLife.R.nextGaussian(), 1.0, FfaLife.R.nextGaussian());
               FfaLife.cmd(
                  var1,
                  "summon minecraft:fireball "
                     + Director.xyz(var4)
                     + " {ExplosionPower:1b,acceleration_power:0.1d,"
                     + Director.motion(Director.norm(var4, var11, 0.5))
                     + "}"
               );
               break;
            case FIREWORK:
               int[] var10 = new int[]{16711680, 16753920, 65535, 16777215, 10494192};

               for (int var18i = 0; var18i < 5; var18i++) { int var18 = var18i;
                  FfaLife.later(
                     var1,
                     var18 * 3,
                     () -> {
                        class_243 var5x = var2.method_1031(FfaLife.R.nextGaussian() * 2.0, 1.5, FfaLife.R.nextGaussian() * 2.0);
                        int var6x = var10[FfaLife.R.nextInt(var10.length)];
                        FfaLife.cmd(
                           var1,
                           "summon minecraft:firework_rocket "
                              + Director.xyz(var4)
                              + " {ShotAtAngle:1b,LifeTime:"
                              + (18 + var18)
                              + ","
                              + Director.motion(Director.norm(var4, var5x, 1.6))
                              + ",FireworksItem:{id:\"minecraft:firework_rocket\",count:1,components:{\"minecraft:fireworks\":{flight_duration:1b,explosions:[{shape:\"large_ball\",colors:[I;"
                              + var6x
                              + "]},{shape:\"burst\",colors:[I;"
                              + var6x
                              + "]}]}}}}"
                        );
                     }
                  );
               }

               Director.sound(var1, var4, "minecraft:entity.firework_rocket.launch", 2.0, 0.9);
               break;
            case ANVIL:
               Director.sound(var1, var4, "minecraft:block.anvil.use", 2.0, 0.6);
               List var9 = var3.isEmpty() ? List.of(var2) : var3;

               for (int var17 = 0; var17 < 4; var17++) {
                  class_243 var7 = (class_243)var9.get(FfaLife.R.nextInt(var9.size()));
                  Regen.mark(this.w, (int)Math.floor(var7.field_1352), (int)Math.floor(var7.field_1351), (int)Math.floor(var7.field_1350), 4);
                  FfaLife.cmd(
                     var1,
                     "summon minecraft:falling_block "
                        + Director.f(var7.field_1352 + FfaLife.R.nextGaussian())
                        + " "
                        + Director.f(var7.field_1351 + 22.0 + var17 * 2)
                        + " "
                        + Director.f(var7.field_1350 + FfaLife.R.nextGaussian())
                        + " {BlockState:{Name:\"minecraft:damaged_anvil\"},Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:1b,FallHurtAmount:3.0f,FallHurtMax:24}"
                  );
               }
               break;
            case CARTS:
               if (this.sky == null) {
                  class_243 var5 = new class_243(var2.field_1352, var2.field_1351 + 20.0, var2.field_1350);
                  this.sky = new Director.Portal(var1, this.w, var5, new double[]{1.0, 0.0});
                  this.muzzle = this.sky.mouth.method_1031(0.0, -2.6, 0.0);
                  Director.sound(var1, var5, "minecraft:entity.wither.spawn", 1.0, 1.4);
               }

               class_243 var8 = this.muzzle;

               for (int var6 = 0; var6 < 8; var6++) {
                  FfaLife.later(
                     var1,
                     var6 * 5,
                     () -> FfaLife.cmd(
                        var1,
                        "summon minecraft:tnt_minecart "
                           + Director.xyz(var8)
                           + " {explosion_power:1.6f,fuse:"
                           + (30 + FfaLife.R.nextInt(20))
                           + ",TNTFuse:"
                           + (30 + FfaLife.R.nextInt(20))
                           + ","
                           + Director.motion(new class_243(FfaLife.R.nextGaussian() * 0.25, 0.0, FfaLife.R.nextGaussian() * 0.25))
                           + "}"
                     )
                  );
               }

               Director.sound(var1, var8, "minecraft:block.portal.travel", 0.6, 1.6);
         }
      }

      void remove(MinecraftServer var1) {
         for (Entry var3 : this.saved.entrySet()) {
            this.w.method_8652((class_2338)var3.getKey(), (class_2680)var3.getValue(), 18);
         }

         Regen.original(this.w, this.saved);
         if (this.sky != null) {
            this.sky.remove(var1);
         }
      }
   }

   static enum Kind {
      TNT,
      VOLLEY,
      WITHER,
      AUTO,
      STORM,
      FIREBALL,
      FIREWORK,
      ANVIL,
      CARTS;
   }

   static final class Portal {
      final class_3218 w;
      final Map<class_2338, class_2680> saved = new HashMap<>();
      final class_243 mouth;

      Portal(MinecraftServer var1, class_3218 var2, class_243 var3, double[] var4) {
         this.w = var2;
         boolean var5 = Math.abs(var4[1]) > Math.abs(var4[0]);
         int var6 = (int)Math.floor(var3.field_1352);
         int var7 = (int)Math.floor(var3.field_1351);
         int var8 = (int)Math.floor(var3.field_1350);
         int var9 = var5 ? var6 - 1 : var6;
         int var10 = var5 ? var6 + 2 : var6;
         int var11 = var5 ? var8 : var8 - 1;
         int var12 = var5 ? var8 : var8 + 2;

         for (int var13 = var9; var13 <= var10; var13++) {
            for (int var14 = var11; var14 <= var12; var14++) {
               for (int var15 = var7 - 1; var15 <= var7 + 4; var15++) {
                  class_2338 var16 = new class_2338(var13, var15, var14);
                  this.saved.put(var16, var2.method_8320(var16));
               }
            }
         }

         FfaLife.cmd(var1, "fill " + var9 + " " + (var7 - 1) + " " + var11 + " " + var10 + " " + (var7 + 4) + " " + var12 + " minecraft:obsidian");
         int var17 = var5 ? var9 + 1 : var9;
         int var18 = var5 ? var10 - 1 : var10;
         int var19 = var5 ? var11 : var11 + 1;
         int var20 = var5 ? var12 : var12 - 1;
         FfaLife.cmd(
            var1,
            "fill "
               + var17
               + " "
               + var7
               + " "
               + var19
               + " "
               + var18
               + " "
               + (var7 + 2)
               + " "
               + var20
               + " minecraft:nether_portal[axis="
               + (var5 ? "x" : "z")
               + "]"
         );
         this.mouth = new class_243(var5 ? var6 + 1.0 : var6 + 0.5, var7, var5 ? var8 + 0.5 : var8 + 1.0);
         Director.particles(var1, this.mouth.method_1031(0.0, 1.5, 0.0), "minecraft:reverse_portal", 1.2, 120);
         Director.sound(var1, this.mouth, "minecraft:block.portal.trigger", 1.5, 0.6);
         Director.sound(var1, this.mouth, "minecraft:block.respawn_anchor.charge", 2.0, 0.7);
      }

      void remove(MinecraftServer var1) {
         Director.particles(var1, this.mouth.method_1031(0.0, 1.5, 0.0), "minecraft:portal", 1.0, 60);
         Director.sound(var1, this.mouth, "minecraft:block.respawn_anchor.deplete", 1.5, 0.8);

         for (Entry var3 : this.saved.entrySet()) {
            if (this.w.method_8320((class_2338)var3.getKey()).method_26204() == class_2246.field_10316) {
               this.w.method_8652((class_2338)var3.getKey(), (class_2680)var3.getValue(), 18);
            }
         }

         for (Entry var5 : this.saved.entrySet()) {
            this.w.method_8652((class_2338)var5.getKey(), (class_2680)var5.getValue(), 18);
         }

         Regen.original(this.w, this.saved);
      }
   }

   static final class Ride extends Director.Scene {
      final String bot;
      final String tag = "usd_ride" + ++Director.ids;
      final boolean ghast;
      final class_3218 w;
      final List<class_243> route;
      final double speed;
      final boolean dismount;
      class_243 cur;
      int leg;

      Ride(MinecraftServer var1, class_3218 var2, String var3, boolean var4, List<class_243> var5, double var6, boolean var8) {
         this.w = var2;
         this.bot = var3;
         this.ghast = var4;
         this.route = var5;
         this.speed = var6;
         this.dismount = var8;
         this.cur = (class_243)var5.get(0);
         FfaLife.cmd(var1, "tp " + var3 + " " + Director.xyz(this.cur));
         String var9 = var4
            ? "minecraft:happy_ghast "
               + Director.xyz(this.cur)
               + " {Tags:[\""
               + this.tag
               + "\"],PersistenceRequired:1b,equipment:{body:{id:\"minecraft:white_harness\",count:1}}}"
            : "minecraft:horse "
               + Director.xyz(this.cur)
               + " {Tags:[\""
               + this.tag
               + "\"],Tame:1b,PersistenceRequired:1b,equipment:{saddle:{id:\"minecraft:saddle\",count:1}}}";
         FfaLife.cmd(var1, "summon " + var9);
         FfaLife.cmd(var1, "ride " + var3 + " mount @e[tag=" + this.tag + ",limit=1]");
         Director.hold(var3);
      }

      @Override
      void tick(MinecraftServer var1) {
         if (Director.bot(var1, this.bot) == null) {
            this.done = true;
         } else {
            this.leg = Math.max(this.leg, 1);
            if (this.leg >= this.route.size()) {
               this.done = true;
            } else {
               class_243 var2 = this.route.get(this.leg);
               double var3 = var2.field_1352 - this.cur.field_1352;
               double var5 = var2.field_1351 - this.cur.field_1351;
               double var7 = var2.field_1350 - this.cur.field_1350;
               double var9 = Math.sqrt(var3 * var3 + var5 * var5 + var7 * var7);
               if (var9 < 0.6) {
                  this.leg++;
               } else {
                  double var11 = Math.min(1.0, this.speed / var9);
                  double var13 = this.cur.field_1351 + var5 * var11;
                  if (!this.ghast) {
                     class_243 var15 = FfaLife.ground(this.w, this.cur.field_1352 + var3 * var11, this.cur.field_1350 + var7 * var11);
                     if (var15 != null) {
                        var13 = var15.field_1351;
                     }
                  }

                  this.cur = new class_243(this.cur.field_1352 + var3 * var11, var13, this.cur.field_1350 + var7 * var11);
                  FfaLife.cmd(
                     var1,
                     "tp @e[tag="
                        + this.tag
                        + ",limit=1] "
                        + Director.xyz(this.cur)
                        + " facing "
                        + Director.f(var2.field_1352)
                        + " "
                        + Director.f(this.cur.field_1351)
                        + " "
                        + Director.f(var2.field_1350)
                  );
                  if (!this.ghast && this.t % 7L == 0L) {
                     Director.sound(var1, this.cur, "minecraft:entity.horse.gallop", 0.8, 1.0);
                  }
               }
            }
         }
      }

      @Override
      void end(MinecraftServer var1) {
         if (this.dismount) {
            FfaLife.cmd(var1, "ride " + this.bot + " dismount");
            FfaLife.cmd(var1, "tag @e[tag=" + this.tag + "] remove " + this.tag);
         }
      }
   }

   abstract static class Scene {
      long t;
      boolean done;

      abstract void tick(MinecraftServer var1);

      void end(MinecraftServer var1) {
      }
   }

   static final class Summon extends Director.Scene {
      final class_3218 w;
      final class_243 o;
      final double[] f;
      final int count;
      final String kit;
      final List<String> into;
      final String faceAt;
      final int closeAfter;
      final List<Director.Portal> gates = new ArrayList<>();
      final List<String> spawned = new ArrayList<>();
      int made;

      Summon(class_3218 var1, class_243 var2, double[] var3, int var4, String var5, List<String> var6, String var7, int var8) {
         this.w = var1;
         this.o = var2;
         this.f = var3;
         this.count = Math.max(1, Math.min(8, var4));
         this.kit = var5;
         this.into = var6;
         this.faceAt = var7;
         this.closeAfter = var8;
      }

      @Override
      void tick(MinecraftServer var1) {
         if (this.made < this.count && this.t % 30L == 1L) {
            double var2 = (this.made - (this.count - 1) / 2.0) * 5.0;
            Director.Portal var4 = new Director.Portal(var1, this.w, Director.at(this.w, this.o, this.f, 0.0, var2), this.f);
            this.gates.add(var4);
            String var5 = FfaLife.name("Null");
            String[] var6 = this.kit == null ? new String[]{"Null", "NullSoldier", "null_soldier", "NULL_Army"} : new String[]{this.kit};
            if (FfaLife.spawn(var1, this.w, var5, var4.mouth, FfaLife.real(var1, var6, FfaLife.soldier("netherite")))) {
               this.spawned.add(var5);
               if (this.into != null) {
                  this.into.add(var5);
               }

               Director.hold(var5);
               class_243 var7 = Director.at(this.w, this.o, this.f, 5.0, var2);
               String var8 = this.faceAt;
               FfaLife.later(var1, 4, () -> {
                  FfaLife.cmd(var1, "effect give " + var5 + " minecraft:fire_resistance 120 0 true");
                  FfaLife.walk(var1, var5, var7);
                  if (var8 != null) {
                     Director.look(var5, var8);
                  }
               });
            }

            this.made++;
         }

         if (this.made >= this.count && this.t > this.count * 30L + this.closeAfter) {
            this.done = true;
         }
      }

      @Override
      void end(MinecraftServer var1) {
         for (Director.Portal var3 : this.gates) {
            var3.remove(var1);
         }
      }
   }

   static final class War extends Director.Scene {
      final FfaLife.Enc e;
      boolean holding = true;
      boolean mustered;
      int phase;
      class_3218 w;
      class_243 mid;
      double[] fa;
      class_243 lineA;
      class_243 lineB;
      boolean summon;
      boolean summonA;
      int portals;
      int called;
      long chargeAt;
      final List<Director.Portal> gates = new ArrayList<>();
      final List<Director.Gun> gunsA = new ArrayList<>();
      final List<Director.Gun> gunsB = new ArrayList<>();
      boolean orbitalUsed;
      String prisoner;
      long captureAt = -1L;
      long winAt = -1L;
      boolean captured;
      boolean routed;
      boolean peace;
      boolean escA;
      boolean escB;
      int fieldA;
      int fieldB;
      int startA;
      int startB;
      long nextTalk;
      final String bar = "unstablesmp:war" + ++Director.ids;
      boolean barUp;
      final Map<String, class_243> slots = new HashMap<>();
      int marchWait;

      War(FfaLife.Enc var1) {
         this.e = var1;
      }

      String leadA() {
         return this.e.a.isEmpty() ? null : this.e.a.get(0);
      }

      String leadB() {
         return this.e.b.isEmpty() ? null : this.e.b.get(0);
      }

      @Override
      void tick(MinecraftServer var1) {
         if (FfaLife.ENCS_VIEW().indexOf(this.e) < 0) {
            this.done = true;
         } else if (!this.mustered) {
            if (this.t % 5L == 1L) {
               this.muster(var1);
            }

            if (!this.mustered && this.t > 200L) {
               this.done = true;
            }
         } else {
            if (this.t == 60L && this.w != null) {
               this.artillery(var1);
            }

            if (this.phase == 0 && this.t == 149L && SmpConfig.get().warMarch && this.marchWait < 20 * 120 && !this.arrived(var1)) {
               // the armies are still marching in from their castles: hold the clock until the lines are formed
               this.marchWait++;
               this.t--;
               if (this.marchWait % 100 == 1) {
                  this.stageRanks(var1, this.e.a, this.lineA, this.fa);
                  this.stageRanks(var1, this.e.b, this.lineB, new double[]{-this.fa[0], -this.fa[1]});
               }
               return;
            }
            if (this.phase == 0 && this.t == 150L) {
               this.standoff(var1);
            } else if (this.phase == 0 && this.summon && this.t >= 210L && this.called < this.portals && (this.t - 210L) % 30L == 0L) {
               this.callOne(var1);
            } else if (this.phase == 0 && this.t >= this.chargeAt && this.chargeAt > 0L) {
               if (this.peace) {
                  this.makePeace(var1);
               } else {
                  this.charge(var1);
               }
            } else if (this.phase == 1) {
               this.fight(var1);
            } else if (this.phase == 2) {
               this.capture(var1);
            } else if (this.phase == 3) {
               this.victory(var1);
            }
         }
      }

      void muster(MinecraftServer var1) {
         class_3222 var2 = Director.bot(var1, this.leadA() != null ? this.leadA() : this.leadB());
         if (var2 != null) {
            this.mustered = true;
            this.t = 1L;
            this.w = var2.method_51469();
            class_243 var3 = Director.mean(var1, this.e.a, this.e.center);
            class_243 var4 = Director.mean(var1, this.e.b, this.e.center);
            this.mid = SmpConfig.get().warMarch
               ? this.e.center   // armies march in from far away: the battle is where the war was declared
               : new class_243((var3.field_1352 + var4.field_1352) / 2.0, this.e.center.field_1351, (var3.field_1350 + var4.field_1350) / 2.0);
            this.fa = Director.dir(var3, var4);
            double[] var5 = new double[]{-this.fa[0], -this.fa[1]};
            this.lineA = Director.at(this.w, this.mid, this.fa, -10.0, 0.0);
            this.lineB = Director.at(this.w, this.mid, var5, -10.0, 0.0);
            this.stageRanks(var1, this.e.a, this.lineA, this.fa);
            this.stageRanks(var1, this.e.b, this.lineB, var5);
            this.summon = false && this.e.type == FfaLife.Type.WAR
               && (
                  this.e.sideA.contains("Nether")
                     || this.e.sideB.contains("Nether")
                     || this.e.sideA.equals("NULL")
                     || this.e.sideB.equals("NULL")
                     || FfaLife.R.nextInt(100) < 35
               );
            this.summonA = this.e.sideA.contains("Nether")
               || this.e.sideA.equals("NULL")
               || !this.e.sideB.contains("Nether") && !this.e.sideB.equals("NULL") && FfaLife.R.nextBoolean();
            this.portals = this.summon ? 3 + FfaLife.R.nextInt(3) : 0;
            this.chargeAt = this.summon ? 210L + this.portals * 30L + 70L : 230L;
            this.fieldA = this.e.a.size();
            this.fieldB = this.e.b.size();
            this.startA = this.fieldA + this.e.reserveA;
            this.startB = this.fieldB + this.e.reserveB;
            this.chargeAt = Math.max(this.chargeAt, 330L);
         }
      }

      int totalA() {
         return this.e.a.size() + Math.max(0, this.e.reserveA);
      }

      int totalB() {
         return this.e.b.size() + Math.max(0, this.e.reserveB);
      }

      void parley(MinecraftServer var1) {
         String var2 = this.leadA();
         String var3 = this.leadB();
         if (var2 != null && var3 != null) {
            String var4 = this.e.sideA;
            String var5 = this.e.sideB;
            int var6 = this.totalA();
            int var7 = this.totalB();
            boolean var8 = this.e.reserveA > 0 || this.e.reserveB > 0;
            String var9 = var8 ? String.valueOf(var6) : "every";
            boolean var10 = var7 * 10 < var6 * 7;
            boolean var11 = var6 * 10 < var7 * 7;
            ArrayList var12 = new ArrayList();
            var12.add(
               new String[]{
                  var2,
                  Director.line(
                     "war_open",
                     "this land belongs to " + var4 + ". walk away.",
                     "last chance. drop your swords.",
                     var5 + " has taken enough from us.",
                     "you crossed our border. you pay for it.",
                     "lay down your arms and nobody dies.",
                     "you were warned. twice.",
                     "I have " + var9 + " sword" + (var8 ? "s" : "") + " behind me. think hard."
                  )
               }
            );
            int var13 = FfaLife.R.nextInt(100);
            int var14 = var10 ? 45 : (var11 ? 15 : 22);
            if (var13 < var14) {
               var12.add(
                  new String[]{
                     var3,
                     Director.line(
                        "offer",
                        "we don't have to do this. split the land at the river and go home.",
                        "how about this. we pay tribute, you leave our farms alone.",
                        "nobody here wants to die for a hill. let's talk.",
                        "look at them. half of these guys have families in the village. truce?",
                        "name your price. I'd rather pay than bury my men."
                     )
                  }
               );
               boolean var15 = FfaLife.R.nextInt(100) < (var11 ? 70 : (var10 ? 35 : 45));
               if (var15) {
                  var12.add(
                     new String[]{
                        var2,
                        Director.line(
                           "accept",
                           "...fine. but if I see one of yours on my side, it's war.",
                           "deal. this time.",
                           "smart. take your men and go.",
                           "ok. you live today. don't make me regret it."
                        )
                     }
                  );
                  var12.add(new String[]{var3, Director.line("accept_b", "it's settled then.", "pull back. we're done here.", "you heard him. we go home.")});
                  this.peace = true;
               } else {
                  var12.add(
                     new String[]{
                        var2,
                        Director.line(
                           "refuse",
                           "peace? after what you did? no.",
                           "you had your chance last time.",
                           "tribute won't bring back my brother.",
                           "no deals. not with you.",
                           "too late for that."
                        )
                     }
                  );
                  var12.add(
                     new String[]{
                        var3,
                        Director.line(
                           "refused", "then you chose this. not me.", "fine. remember I asked.", "ok. then " + var5 + " fights to the last.", "your funeral."
                        )
                     }
                  );
                  var12.add(
                     new String[]{
                        var3,
                        Director.line(
                           "rally",
                           "GLORY TO " + var5.toUpperCase(Locale.ROOT) + "!",
                           "for " + var5 + "! hold the line!",
                           "shields up. they come to us.",
                           "nobody runs. NOBODY."
                        )
                     }
                  );
               }
            } else if (var10) {
               var12.add(
                  new String[]{
                     var3,
                     Director.line(
                        "defiant_weak",
                        "count us all you want. we've held worse.",
                        "more of you just means more loot.",
                        "we're few. we're not stupid. come find out.",
                        "outnumbered? we've been outnumbered since day one."
                     )
                  }
               );
               var12.add(new String[]{var2, Director.line("mock", "brave. dumb, but brave.", "I'll write that on your grave.", "ok. remember you said that.")});
            } else {
               var12.add(
                  new String[]{
                     var3,
                     Director.line(
                        "war_reply",
                        "then come and take it.",
                        "big words. let's see.",
                        "you'll be begging by sundown.",
                        "we've buried better armies than yours.",
                        "nobody is backing down today.",
                        "say that again when your king is on the ground."
                     )
                  }
               );
               var12.add(
                  new String[]{
                     var2,
                     Director.line(
                        "rally", "GLORY TO " + var4.toUpperCase(Locale.ROOT) + "!", "for " + var4 + "!", "ready yourselves.", "you heard him. weapons out."
                     )
                  }
               );
            }

            long var21 = 0L;

            for (String[] var18 : (Iterable<String[]>) (Iterable) (var12)) {
               String var19 = var18[0];
               String var20 = var18[1];
               FfaLife.later(var1, (int)var21, () -> {
                  if (!this.done && this.phase == 0) {
                     Director.speak(var1, var19, var20);
                  }
               });
               var21 += 25 + Math.min(40, var20.length() / 2);
            }

            DirectorTools.event(
               "parley " + var4 + " / " + var5 + ": " + (this.peace ? "peace agreed" : "no peace") + " (strength " + var6 + " vs " + var7 + ")"
            );
         }
      }

      void makePeace(MinecraftServer var1) {
         this.phase = 3;
         this.winAt = this.t;
         this.holding = true;
         Director.sound(var1, this.mid, "minecraft:block.bell.use", 3.0, 0.8);

         for (class_3222 var3 : FfaLife.watchers(var1)) {
            if (var3.method_51469() == this.w && Director.pos(var3).method_1025(this.mid) < 22500.0) {
               var3.method_64398(Txt.text(this.e.sideA + " and " + this.e.sideB + " made peace. The armies go home.", class_124.field_1060));
            }
         }

         this.e.reserveA = 0;
         this.e.reserveB = 0;

         for (List var9 : List.of(this.e.a, this.e.b)) {
            double[] var4 = var9 == this.e.a ? new double[]{-this.fa[0], -this.fa[1]} : this.fa;

            for (String var6 : (Iterable<String>) (Iterable) (new ArrayList(var9))) {
               class_3222 var7 = Director.bot(var1, var6);
               Director.look(var6, null);
               if (var7 != null) {
                  FfaLife.walk(var1, var6, Director.at(this.w, Director.pos(var7), var4, 45.0, FfaLife.R.nextInt(11) - 5));
               }

               FfaLife.later(var1, 260, () -> Bots.despawn(var1, var6));
            }
         }

         DirectorTools.event("peace: " + this.e.sideA + " and " + this.e.sideB + " went home without a fight");
         this.e.over = true;
         this.e.overAt = FfaLife.ticks;
      }

      void reinforce(MinecraftServer var1, boolean var2) {
         List var3 = var2 ? this.e.a : this.e.b;
         List var4 = var2 ? this.e.b : this.e.a;
         int var5 = var2 ? this.e.reserveA : this.e.reserveB;
         int var6 = var2 ? this.fieldA : this.fieldB;
         int var7 = Math.min(3, Math.min(var5, var6 - var3.size()));
         if (var7 > 0 && !var4.isEmpty()) {
            String var8 = var2 ? this.e.sideA : this.e.sideB;
            String var9 = FfaLife.tagOf(var8);
            double[] var10 = var2 ? this.fa : new double[]{-this.fa[0], -this.fa[1]};
            class_243 var11 = Director.at(this.w, var2 ? this.lineA : this.lineB, var10, -16.0, FfaLife.R.nextInt(15) - 7);
            ArrayList var12 = new ArrayList();
            FfaLife.army(
               var1,
               this.w,
               this.e,
               var12,
               var9,
               "Knight",
               var11,
               0,
               var7,
               this.e.epic ? FfaLife.kit(var1, FfaLife.soldier("netherite")) : FfaLife.real(var1, FfaLife.troop(var9), FfaLife.soldier("diamond"))
            );
            if (var9.isEmpty()) {
               for (String var14 : (Iterable<String>) (Iterable) (var12)) {
                  FfaLife.TITLES.put(var14, var8 + " soldier");
               }
            }

            if (var2) {
               this.e.reserveA = this.e.reserveA - var12.size();
            } else {
               this.e.reserveB = this.e.reserveB - var12.size();
            }

            var3.addAll(var12);

            for (String var16 : (Iterable<String>) (Iterable) (var12)) {
               FfaLife.later(var1, 5, () -> {
                  FfaLife.cmd(var1, "clear " + var16 + " minecraft:totem_of_undying");
                  if (!var4.isEmpty()) {
                     Bots.attack(var16, (String)var4.get(FfaLife.R.nextInt(var4.size())));
                  }
               });
            }
         }
      }

      void front() {
         if (this.e.reserveA > 0 || this.e.reserveB > 0) {
            double var1 = Math.max(0.5, Math.min(2.0, (double)this.totalB() / Math.max(1, this.totalA())));
            double var3 = Math.max(0.5, Math.min(2.0, (double)this.totalA() / Math.max(1, this.totalB())));
            if (this.e.reserveA > 0) {
               this.e.reserveA = Math.max(0, this.e.reserveA - (int)Math.round(FfaLife.R.nextDouble() * 2.0 * this.startA / 180.0 * var1));
            }

            if (this.e.reserveB > 0) {
               this.e.reserveB = Math.max(0, this.e.reserveB - (int)Math.round(FfaLife.R.nextDouble() * 2.0 * this.startB / 180.0 * var3));
            }
         }
      }

      void showBar(MinecraftServer var1) {
         if (this.startA + this.startB >= 30) {
            if (!this.barUp) {
               this.barUp = true;
               FfaLife.cmd(var1, "bossbar add " + this.bar + " \"war\"");
               FfaLife.cmd(var1, "bossbar set " + this.bar + " color red");
               FfaLife.cmd(var1, "bossbar set " + this.bar + " style notched_10");
            }

            int var2 = this.totalA();
            int var3 = this.totalB();
            FfaLife.cmd(var1, "bossbar set " + this.bar + " name \"" + this.e.sideA + " " + var2 + "  ⚔  " + var3 + " " + this.e.sideB + "\"");
            FfaLife.cmd(var1, "bossbar set " + this.bar + " max " + Math.max(1, var2 + var3));
            FfaLife.cmd(var1, "bossbar set " + this.bar + " value " + var2);
            FfaLife.cmd(var1, "execute positioned " + Director.xyz(this.mid) + " run bossbar set " + this.bar + " players @a[distance=..180]");
         }
      }

      void banter(MinecraftServer var1) {
         String var2 = this.leadA();
         String var3 = this.leadB();
         int var4 = this.totalA();
         int var5 = this.totalB();
         boolean var6 = var4 >= var5;
         String var7 = var6 ? var2 : var3;
         String var8 = var6 ? var3 : var2;
         String var9 = var6 ? this.e.sideA : this.e.sideB;
         String var10 = var6 ? this.e.sideB : this.e.sideA;
         int var11 = FfaLife.R.nextInt(4);
         if (var11 == 0 && var7 != null) {
            Director.speak(
               var1,
               var7,
               Director.line(
                  "ahead",
                  "they're breaking! push!",
                  "GLORY TO " + var9.toUpperCase(Locale.ROOT) + "!",
                  "keep the pressure on!",
                  "look at them run.",
                  "one more push and it's over.",
                  "you should've taken the deal, " + var10 + "."
               )
            );
         } else if (var11 == 1 && var8 != null) {
            Director.speak(
               var1,
               var8,
               Director.line(
                  "behind",
                  "hold the line! HOLD!",
                  "send the reserves up, now!",
                  "we're losing too many. tighten up.",
                  "don't you dare run.",
                  "for " + var10 + ". for everyone we lost.",
                  "regroup on me!"
               )
            );
         } else if (var11 == 2 && var8 != null && var7 != null) {
            Director.speak(
               var1,
               var8,
               Director.line(
                  "to_enemy",
                  "is this what you wanted?",
                  "you'll pay for every one of them.",
                  "this isn't over. not even close.",
                  "you think numbers win wars?",
                  "I'll remember your face."
               )
            );
            FfaLife.later(
               var1,
               50,
               () -> Director.speak(
                  var1,
                  var7,
                  Director.line(
                     "to_enemy_reply",
                     "you could've walked away.",
                     "it was over when you said no.",
                     "say that when you're kneeling.",
                     "yeah yeah. keep swinging."
                  )
               )
            );
         } else if (var7 != null) {
            Director.speak(
               var1,
               var7,
               Director.line("orders", "archers, on the left!", "watch the flank!", "get those cannons firing!", "focus their leader!", "pearl in behind them!")
            );
         }
      }

      void escalate(MinecraftServer var1) {
         int var2 = this.totalA();
         int var3 = this.totalB();
         boolean var4 = this.startA > 0 && var2 * 10 < this.startA * 7 || var2 * 10 < var3 * 7 && this.startA + this.startB < 30;
         boolean var5 = this.startB > 0 && var3 * 10 < this.startB * 7 || var3 * 10 < var2 * 7 && this.startA + this.startB < 30;
         if (var4 && !this.escA || var5 && !this.escB) {
            boolean var6 = var4 && !this.escA;
            if (var6) {
               this.escA = true;
            } else {
               this.escB = true;
            }

            String var7 = var6 ? this.leadA() : this.leadB();
            String var8 = var6 ? this.e.sideA : this.e.sideB;
            List var9 = var6 ? this.gunsA : this.gunsB;
            double[] var10 = var6 ? this.fa : new double[]{-this.fa[0], -this.fa[1]};
            class_243 var11 = var6 ? this.lineA : this.lineB;
            if (var7 != null) {
               Director.speak(
                  var1,
                  var7,
                  Director.line(
                     "escalate",
                     "bring everything. EVERYTHING.",
                     "roll out the big cannons.",
                     "open the portals. all of them.",
                     "light it all up, I don't care.",
                     "time to stop playing fair."
                  )
               );
            }

            Director.Kind[] var12 = !var8.contains("Clown") && !var8.contains("Nether")
               ? new Director.Kind[]{Director.Kind.TNT, Director.Kind.STORM, Director.Kind.CARTS}
               : new Director.Kind[]{Director.Kind.WITHER, Director.Kind.FIREBALL, Director.Kind.CARTS};

            for (int var13 = 0; var13 < var12.length; var13++) {
               class_243 var14 = Director.at(this.w, var11, var10, -12.0, (var13 - 1) * 6.0);
               if (Math.abs(var14.field_1351 - var11.field_1351) <= 5.0) {
                  Director.Gun var15 = new Director.Gun(var1, this.w, var14, var10, var12[var13]);
                  var15.next = this.t + 40L;
                  var9.add(var15);
               }
            }

            if (this.summonA == var6 && this.summon && this.called < this.portals + 3) {
               this.portals += 2;
               this.callOne(var1);
            }

            DirectorTools.event("escalation: " + var8 + " brought out heavy machines");
         }
      }

      void artillery(MinecraftServer var1) {
         if (true) return; // no instant rows of identical pre-built cannons (and no fireworks) in battles
         double[] var2 = new double[]{-this.fa[0], -this.fa[1]};
         this.place(var1, this.gunsA, this.lineA, this.fa, this.e.a.size(), this.e.sideA);
         this.place(var1, this.gunsB, this.lineB, var2, this.e.b.size(), this.e.sideB);
      }

      void place(MinecraftServer var1, List<Director.Gun> var2, class_243 var3, double[] var4, int var5, String var6) {
         int var7 = Math.max(2, 1 + var5 / 2);
         ArrayList var8 = new ArrayList<>(
            List.of(Director.Kind.TNT, Director.Kind.AUTO, Director.Kind.VOLLEY, Director.Kind.FIREBALL, Director.Kind.ANVIL, Director.Kind.FIREWORK)
         );
         if (!var6.contains("Clown") && !var6.contains("NULL") && !var6.contains("Nether")) {
            var8.addAll(List.of(Director.Kind.STORM, Director.Kind.TNT, Director.Kind.CARTS, Director.Kind.WITHER));
         } else {
            var8.addAll(List.of(Director.Kind.WITHER, Director.Kind.WITHER, Director.Kind.CARTS, Director.Kind.FIREBALL));
         }

         Collections.shuffle(var8, FfaLife.R);

         for (int var9 = 0; var9 < var7; var9++) {
            Director.Kind var10 = (Director.Kind)var8.get(var9 % var8.size());
            int var11 = var9 / 5;
            int var12 = var9 % 5;
            int var13 = Math.min(5, var7 - var11 * 5);
            double var14 = (var12 - (var13 - 1) / 2.0) * 5.5;
            class_243 var16 = Director.at(this.w, var3, var4, -6.5 - var11 * 5.0, var14);
            if (!(Math.abs(var16.field_1351 - var3.field_1351) > 5.0)) {
               var2.add(new Director.Gun(var1, this.w, var16, var4, var10));
            }
         }
      }

      void barrage(MinecraftServer var1, List<Director.Gun> var2, List<String> var3, List<String> var4) {
         if (!var3.isEmpty()) {
            ArrayList var5 = new ArrayList();

            for (String var7 : var3) {
               class_3222 var8 = Director.bot(var1, var7);
               if (var8 != null) {
                  var5.add(Director.pos(var8));
               }
            }

            if (!var5.isEmpty()) {
               for (Director.Gun var16 : var2) {
                  if (this.t >= var16.next) {
                     class_243 var17 = (class_243)var5.get(0);
                     int var9 = -1;

                     for (class_243 var11 : (Iterable<class_243>) (Iterable) (var5)) {
                        int var12 = 0;

                        for (class_243 var14 : (Iterable<class_243>) (Iterable) (var5)) {
                           if (var11.method_1025(var14) < 25.0) {
                              var12++;
                           }
                        }

                        if (var12 > var9) {
                           var9 = var12;
                           var17 = var11;
                        }
                     }

                     class_243 var18 = FfaLife.R.nextInt(3) == 0 ? (class_243)var5.get(FfaLife.R.nextInt(var5.size())) : var17;
                     boolean var19 = false;

                     for (String var21 : var4) {
                        class_3222 var22 = Director.bot(var1, var21);
                        if (var22 != null && Director.pos(var22).method_1025(var18) < 25.0) {
                           var19 = true;
                           break;
                        }
                     }

                     if (var19) {
                        var16.next = this.t + 15L;
                     } else {
                        var16.fire(var1, var18, var5);
                        var16.next = this.t + var16.cooldown() + FfaLife.R.nextInt(50);
                     }
                  }
               }
            }
         }
      }

      /** True when most soldiers of both armies stand near their battle line. */
      boolean arrived(MinecraftServer var1) {
         int n = 0, in = 0;
         for (String b : this.e.a) {
            class_3222 p = Director.bot(var1, b);
            if (p == null) continue;
            n++;
            if (p.method_73189().method_1025(this.lineA) < 26 * 26) in++;
         }
         for (String b : this.e.b) {
            class_3222 p = Director.bot(var1, b);
            if (p == null) continue;
            n++;
            if (p.method_73189().method_1025(this.lineB) < 26 * 26) in++;
         }
         return n == 0 || in >= n * 0.7;
      }

      void stageRanks(MinecraftServer var1, List<String> var2, class_243 var3, double[] var4) {
         for (int var5 = 0; var5 < var2.size(); var5++) {
            // the general / king walks behind his soldiers, not in front of them
            int slot = SmpConfig.get().warMarch && var2.size() > 2 ? (var5 == 0 ? var2.size() - 1 : var5 - 1) : var5;
            class_243 var6 = Director.rank(this.w, var3, var4, slot, var2.size());
            this.slots.put((String)var2.get(var5), var6);
            Director.hold((String)var2.get(var5));
            FfaLife.walk(var1, (String)var2.get(var5), var6);
         }
      }

      void dress(MinecraftServer var1, List<String> var2, class_243 var3) {
         for (String var5 : var2) {
            class_243 var6 = this.slots.get(var5);
            class_3222 var7 = Director.bot(var1, var5);
            if (var6 != null && var7 != null && !(var7.method_5707(var6) > 36.0)) {
               FfaLife.cmd(var1, "tp " + var5 + " " + Director.xyz(var6) + " facing " + Director.xyz(var3.method_1031(0.0, 1.5, 0.0)));
            }
         }
      }

      void standoff(MinecraftServer var1) {
         this.dress(var1, this.e.a, this.lineB);
         this.dress(var1, this.e.b, this.lineA);
         String var2 = this.leadA();
         String var3 = this.leadB();

         for (String var5 : this.e.a) {
            Director.look(var5, var3);
         }

         for (String var7 : this.e.b) {
            Director.look(var7, var2);
         }

         this.parley(var1);
         Director.sound(var1, this.mid, "minecraft:entity.warden.heartbeat", 3.0, 0.6);
      }

      void callOne(MinecraftServer var1) {
         List var2 = this.summonA ? this.e.a : this.e.b;
         double[] var3 = this.summonA ? this.fa : new double[]{-this.fa[0], -this.fa[1]};
         class_243 var4 = this.summonA ? this.lineA : this.lineB;
         if (this.called == 0 && !var2.isEmpty()) {
            Director.speak(var1, (String)var2.get(0), Director.line("null_call", "NULL. now.", "open the gates.", "bring them through.", "call the NULL."));
         }

         double var5 = (this.called - (this.portals - 1) / 2.0) * 5.0;
         class_243 var7 = Director.at(this.w, var4, var3, -18.0, var5);
         this.gates.add(new Director.Portal(var1, this.w, var7, var3));
         String var8 = FfaLife.name("Null");
         class_243 var9 = this.gates.get(this.gates.size() - 1).mouth;
         if (FfaLife.spawn(
            var1, this.w, var8, var9, FfaLife.real(var1, new String[]{"Null", "NullSoldier", "null_soldier", "NULL_Army"}, FfaLife.soldier("netherite"))
         )) {
            var2.add(var8);
            Director.hold(var8);
            class_243 var10 = Director.at(this.w, var4, var3, -3.2, var5);
            String var11 = this.summonA ? this.leadB() : this.leadA();
            FfaLife.later(var1, 4, () -> {
               FfaLife.cmd(var1, "effect give " + var8 + " minecraft:fire_resistance 120 0 true");
               FfaLife.walk(var1, var8, var10);
               Director.look(var8, var11);
            });
         }

         this.called++;
      }

      void charge(MinecraftServer var1) {
         this.phase = 1;
         this.holding = false;

         for (Director.Gun var3 : this.gunsA) {
            var3.next = this.t;
         }

         for (Director.Gun var8 : this.gunsB) {
            var8.next = this.t + 8L;
         }

         Director.sound(var1, this.mid, "minecraft:event.raid.horn", 6.0, 1.0);

         for (String var9 : this.e.all()) {
            FfaLife.cmd(var1, "clear " + var9 + " minecraft:totem_of_undying");
            FfaLife.cmd(var1, "clear " + var9 + " minecraft:enchanted_golden_apple");
            FfaLife.cmd(var1, "clear " + var9 + " minecraft:golden_apple");
            FfaLife.cmd(var1, "give " + var9 + " minecraft:golden_apple 2");
         }

         String var7 = this.leadA();
         if (var7 != null) {
            Director.speak(var1, var7, Director.line("charge", "CHARGE!", "for " + this.e.sideA + "!", "now! hit them!", "forward!", "no mercy!"));
         }

         for (String var4 : this.e.all()) {
            Director.look(var4, null);
         }

         for (int var11 = 0; var11 < this.e.a.size(); var11++) {
            if (!this.e.b.isEmpty()) {
               Bots.attack(this.e.a.get(var11), this.e.b.get(var11 % this.e.b.size()));
            }
         }

         for (int var12 = 0; var12 < this.e.b.size(); var12++) {
            if (!this.e.a.isEmpty()) {
               Bots.attack(this.e.b.get(var12), this.e.a.get(var12 % this.e.a.size()));
            }
         }
      }

      void fight(MinecraftServer var1) {
         this.barrage(var1, this.gunsA, this.e.b, this.e.a);
         this.barrage(var1, this.gunsB, this.e.a, this.e.b);
         if (!this.orbitalUsed && this.t - this.chargeAt > 200L && FfaLife.R.nextInt(1200) == 0) {
            this.orbitalUsed = true;
            boolean var2 = this.e.a.size() <= this.e.b.size();
            List var3 = var2 ? this.e.b : this.e.a;
            String var4 = var2 ? this.leadA() : this.leadB();
            class_3222 var5 = Director.bot(var1, var4);
            if (var5 != null && var3.size() >= 3) {
               Director.speak(var1, var4, Director.line("orbital", "orbital. now.", "light them up.", "stand back.", "sending one down."));
               OrbitalStrikes.schedule(this.w, Director.mean(var1, var3, this.mid), "stab", var5, 3);
            }
         }

         if (this.t % 10L == 0L) {
            if (this.t % 40L == 0L) {
               this.reinforce(var1, true);
               this.reinforce(var1, false);
            }

            if (this.t % 100L == 0L) {
               this.front();
               this.escalate(var1);
            }

            if (this.t % 20L == 0L) {
               this.showBar(var1);
            }

            if (this.t >= this.nextTalk) {
               if (this.nextTalk > 0L) {
                  this.banter(var1);
               }

               this.nextTalk = this.t + 400L + FfaLife.R.nextInt(300);
            }

            List var11 = this.e.a;
            List var12 = this.e.b;
            boolean var13 = this.e.reserveA > 0 || this.e.reserveB > 0;
            boolean var14 = var13
               ? this.t - this.chargeAt > 1800L
                  && (this.totalA() * 10 < this.startA * 4 || this.totalB() * 10 < this.startB * 4 || this.t - this.chargeAt > 30000L)
               : this.t - this.chargeAt > 3000L;
            if (!this.routed && !this.captured && var14 && !var11.isEmpty() && !var12.isEmpty()) {
               this.rout(var1);
            } else {
               if (!this.captured
                  && (var11.size() == 1 && var12.size() >= 3 && this.e.reserveA <= 0 || var12.size() == 1 && var11.size() >= 3 && this.e.reserveB <= 0)) {
                  boolean var6 = var11.size() == 1;
                  this.prisoner = var6 ? (String)var11.get(0) : (String)var12.get(0);
                  class_3222 var7 = Director.bot(var1, this.prisoner);
                  if (var7 != null && var7.method_6032() > 2.0F) {
                     this.captured = true;
                     this.phase = 2;
                     this.holding = true;
                     this.captureAt = this.t;
                     List var8 = var6 ? var12 : var11;
                     Director.hold(this.prisoner);
                     Director.stop(this.prisoner);
                     FfaLife.cmd(var1, "effect give " + this.prisoner + " minecraft:slowness 30 6 true");
                     FfaLife.cmd(var1, "effect give " + this.prisoner + " minecraft:weakness 30 4 true");
                     FfaLife.cmd(var1, "effect give " + this.prisoner + " minecraft:resistance 12 4 true");
                     Director.holdItem(var1, this.prisoner, "minecraft:air", 1);
                     class_243 var9 = Director.pos(var7);

                     for (int var10 = 0; var10 < var8.size(); var10++) {
                        Director.hold((String)var8.get(var10));
                        FfaLife.walk(var1, (String)var8.get(var10), Director.ring(this.w, var9, var10, var8.size(), var8.size() > 6 ? 4.2 : 3.2));
                        Director.look((String)var8.get(var10), this.prisoner);
                     }

                     Director.look(this.prisoner, (String)var8.get(0));
                     Director.speak(
                        var1,
                        (String)var8.get(0),
                        Director.line("capture", "on your knees.", "surrounded. it's over.", "don't move.", "take his sword.", "look at me.")
                     );
                     Director.sound(var1, var9, "minecraft:block.chain.place", 2.0, 0.6);
                  }
               }

               if (var11.isEmpty() && this.e.reserveA <= 0 || var12.isEmpty() && this.e.reserveB <= 0) {
                  this.startVictory(var1);
               }
            }
         }
      }

      void rout(MinecraftServer var1) {
         this.routed = true;
         double var2 = 0.0;
         double var4 = 0.0;

         for (String var7 : this.e.a) {
            class_3222 var8 = Director.bot(var1, var7);
            var2 += var8 == null ? 0.0 : var8.method_6032();
         }

         for (String var19 : this.e.b) {
            class_3222 var20 = Director.bot(var1, var19);
            var4 += var20 == null ? 0.0 : var20.method_6032();
         }

         double var18 = this.startA > 0 ? (double)this.totalA() / this.startA : this.e.a.size();
         double var21 = this.startB > 0 ? (double)this.totalB() / this.startB : this.e.b.size();
         boolean var10 = this.startA + this.startB >= 30 ? var18 < var21 : this.totalA() < this.totalB() || this.totalA() == this.totalB() && var2 < var4;
         if (var10) {
            this.e.reserveA = 0;
         } else {
            this.e.reserveB = 0;
         }

         List var11 = var10 ? this.e.a : this.e.b;
         List var12 = var10 ? this.e.b : this.e.a;
         Director.speak(
            var1, (String)var11.get(0), Director.line("rout", "fall back! FALL BACK!", "we can't hold. run!", "retreat, retreat!", "back to the walls!")
         );
         double[] var13 = var10 ? new double[]{-this.fa[0], -this.fa[1]} : this.fa;

         for (String var15 : (Iterable<String>) (Iterable) (new ArrayList(var11))) {
            class_3222 var16 = Director.bot(var1, var15);
            Director.stop(var15);
            if (var16 != null) {
               FfaLife.cmd(var1, "effect give " + var15 + " minecraft:speed 12 1 true");
               FfaLife.walk(var1, var15, Director.at(this.w, Director.pos(var16), var13, 50.0, FfaLife.R.nextInt(13) - 6));
            }

            FfaLife.later(var1, 240, () -> Bots.despawn(var1, var15));
         }

         var11.clear();

         for (String var23 : (Iterable<String>) (Iterable) (var12)) {
            Director.stop(var23);
         }

         if (!var12.isEmpty()) {
            FfaLife.later(
               var1,
               30,
               () -> Director.speak(
                  var1,
                  (String)var12.get(0),
                  Director.line("chase", "let them run.", "and don't come back!", "that's right, run home!", "hold here. the field is ours.")
               )
            );
         }
      }

      void capture(MinecraftServer var1) {
         long var2 = this.t - this.captureAt;
         List var4 = this.e.a.contains(this.prisoner) ? this.e.b : this.e.a;
         if (!var4.isEmpty() && Director.bot(var1, this.prisoner) != null) {
            if (var2 == 50L) {
               Director.speak(
                  var1,
                  this.prisoner,
                  Director.line("plea", "wait. wait, I surrender.", "ok ok, you win.", "please. I'll tell you where our base is.", "just make it quick.")
               );
            } else if (var2 == 110L) {
               boolean var5 = FfaLife.R.nextInt(100) < 35;
               if (var5) {
                  Director.speak(
                     var1,
                     (String)var4.get(0),
                     Director.line("spare", "go. tell your king what you saw.", "run home. bring a message.", "you live today. don't come back.")
                  );
                  List var6 = this.e.a.contains(this.prisoner) ? this.e.a : this.e.b;
                  var6.remove(this.prisoner);
                  class_3222 var7 = Director.bot(var1, this.prisoner);
                  if (var7 != null) {
                     FfaLife.walk(var1, this.prisoner, Director.at(this.w, Director.pos(var7), Director.dir(this.mid, Director.pos(var7)), 45.0, 0.0));
                     String var8 = this.prisoner;
                     FfaLife.later(var1, 200, () -> Bots.despawn(var1, var8));
                  }

                  this.startVictory(var1);
               } else {
                  Director.speak(var1, (String)var4.get(0), Director.line("execute", "wrong answer.", "no.", "goodbye.", "should have stayed home."));
                  Bots.attack((String)var4.get(0), this.prisoner);
               }
            } else if (var2 > 110L && var2 % 20L == 0L && Director.bot(var1, this.prisoner) == null) {
               this.startVictory(var1);
            } else if (var2 > 300L) {
               for (String var10 : (Iterable<String>) (Iterable) (var4)) {
                  Bots.attack(var10, this.prisoner);
               }
            }
         } else {
            this.startVictory(var1);
         }
      }

      void startVictory(MinecraftServer var1) {
         if (this.phase != 3) {
            this.phase = 3;
            this.holding = true;
            this.winAt = this.t;
            List var2 = this.e.a.isEmpty() ? this.e.b : this.e.a;
            String var3 = this.e.a.isEmpty() ? this.e.sideB : this.e.sideA;
            if (!var2.isEmpty()) {
               class_243 var4 = Director.mean(var1, var2, this.mid);
               class_3222 var5 = FfaLife.nearestReal(var1, var4, 120.0);
               double[] var6 = var5 != null ? Director.dir(var4, Director.pos(var5)) : this.fa;

               for (int var7 = 0; var7 < var2.size(); var7++) {
                  Director.hold((String)var2.get(var7));
                  FfaLife.walk(var1, (String)var2.get(var7), Director.rank(this.w, var4, var6, var7, var2.size()));
                  Director.look((String)var2.get(var7), null);
               }

               Director.speak(
                  var1,
                  (String)var2.get(0),
                  Director.line("victory", "it's ours.", var3 + " stands.", "that's how it's done.", "clean it up. take their gear.", "who's next?")
               );
               Director.sound(var1, var4, "minecraft:ui.toast.challenge_complete", 2.0, 1.0);
            }
         }
      }

      void victory(MinecraftServer var1) {
         if (this.t - this.winAt > 160L) {
            this.holding = false;
            this.done = true;
         }
      }

      @Override
      void end(MinecraftServer var1) {
         if (this.barUp) {
            FfaLife.cmd(var1, "bossbar remove " + this.bar);
         }

         if (this.mid != null) {
            Regen.settle(this.w, this.mid, 90, 40);
         }

         for (Director.Portal var3 : this.gates) {
            var3.remove(var1);
         }

         this.gates.clear();

         for (Director.Gun var6 : this.gunsA) {
            var6.remove(var1);
         }

         for (Director.Gun var7 : this.gunsB) {
            var7.remove(var1);
         }

         this.gunsA.clear();
         this.gunsB.clear();
      }
   }
}
