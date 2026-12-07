package dev.unstablesmp;

import dev.unstablekingdoms.bots.VexBotBridge;
import net.minecraft.class_1799;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

final class Bots {
   private Bots() {
   }

   static boolean available() {
      try {
         return VexBotBridge.available();
      } catch (Throwable var1) {
         return false;
      }
   }

   private static long lastWarn;
   private static long lastGc;

   /** True when the heap is too full to safely add another fake player. */
   static boolean lowMemory() {
      Runtime rt = Runtime.getRuntime();
      long used = rt.totalMemory() - rt.freeMemory();
      return used > rt.maxMemory() * 0.80;
   }

   static boolean spawn(MinecraftServer var0, String var1, class_243 var2, float var3, class_3218 var4, class_1799[] var5) {
      if (Pregen.locked()) return false;   // the world is still being built: nobody spawns
      if (lowMemory()) {
         long now = System.currentTimeMillis();
         if (now - lastGc > 30000L) {
            lastGc = now;
            System.gc();
         }
         if (lowMemory()) {
            if (now - lastWarn > 60000L) {
               lastWarn = now;
               UnstableSmp.LOG.warn("Memory is over 80% - not spawning more bots for now");
            }
            return false;
         }
      }
      try {
         return VexBotBridge.spawnWith(var0, var1, var2, var3, var5, var4.method_27983().method_29177().toString());
      } catch (Throwable var7) {
         UnstableSmp.LOG.warn("Bot {} could not spawn: {}", var1, var7.toString());
         return false;
      }
   }

   // bots that are done but still in someone's sight: they walk off and vanish only where nobody sees it
   private static final java.util.Map<String, Long> LEAVING = new java.util.concurrent.ConcurrentHashMap<>();
   private static long ticks;

   /** Removes a bot - but never in front of a real player: if anyone is near, the bot first walks away. */
   static void despawn(MinecraftServer var0, String var1) {
      class_3222 b = player(var0, var1);
      if (b != null && b.method_5805() && !Pregen.locked() && seen(var0, b)) {
         if (!LEAVING.containsKey(var1)) {
            LEAVING.put(var1, ticks);
            FfaLife.cmd(var0, "ride " + var1 + " dismount");
            Director.hold(var1);
            Director.look(var1, null);
            away(var0, b, var1);
         }
         return;
      }
      despawnNow(var0, var1);
   }

   /** Immediately, wherever it is (duplicates, the keep-alive bot, failed setups). */
   static void despawnNow(MinecraftServer var0, String var1) {
      LEAVING.remove(var1);
      try {
         VexBotBridge.despawn(var0, var1);
      } catch (Throwable var3) {
      }
   }

   static boolean leaving(String name) {
      return LEAVING.containsKey(name);
   }

   private static boolean seen(MinecraftServer s, class_3222 b) {
      for (class_3222 p : s.method_3760().method_14571()) {
         if (p == b || p.method_51469() != b.method_51469() || isBot(s, p.method_7334().name())) continue;
         if (p.method_5858(b) < 80 * 80) return true;
      }
      return false;
   }

   private static void away(MinecraftServer s, class_3222 b, String name) {
      class_3222 near = null;
      double nd = Double.MAX_VALUE;
      for (class_3222 p : s.method_3760().method_14571()) {
         if (p == b || p.method_51469() != b.method_51469() || isBot(s, p.method_7334().name())) continue;
         double d = p.method_5858(b);
         if (d < nd) {
            nd = d;
            near = p;
         }
      }
      double dx = 1, dz = 0;
      if (near != null) {
         dx = b.method_23317() - near.method_23317();
         dz = b.method_23321() - near.method_23321();
         double l = Math.hypot(dx, dz);
         if (l < 0.5) {
            double a = FfaLife.R.nextDouble() * Math.PI * 2;
            dx = Math.cos(a);
            dz = Math.sin(a);
         } else {
            dx /= l;
            dz /= l;
         }
      }
      FfaLife.walk(s, name, new class_243(b.method_23317() + dx * 120, b.method_23318(), b.method_23321() + dz * 120));
   }

   static void tick(MinecraftServer s) {
      ticks++;
      if (LEAVING.isEmpty() || ticks % 20 != 0) return;
      for (java.util.Map.Entry<String, Long> e : new java.util.ArrayList<>(LEAVING.entrySet())) {
         String n = e.getKey();
         class_3222 b = player(s, n);
         if (b == null) {
            LEAVING.remove(n);
            continue;
         }
         long age = ticks - e.getValue();
         if (!b.method_5805() || !seen(s, b) || age > 20 * 240) {
            despawnNow(s, n);
         } else if (age % 200 == 0) {
            away(s, b, n);
         }
      }
   }

   static boolean attack(String var0, String var1) {
      try {
         return VexBotBridge.attack(var0, var1);
      } catch (Throwable var3) {
         return false;
      }
   }

   static boolean walkTo(String var0, class_243 var1) {
      try {
         return VexBotBridge.walkTo(var0, var1, "unstablesmp");
      } catch (Throwable var3) {
         return false;
      }
   }

   static boolean walking(String var0) {
      try {
         return VexBotBridge.walking(var0);
      } catch (Throwable var2) {
         return false;
      }
   }

   static class_3222 player(MinecraftServer var0, String var1) {
      try {
         return VexBotBridge.bot(var0, var1);
      } catch (Throwable var3) {
         return null;
      }
   }

   static boolean isBot(MinecraftServer var0, String var1) {
      try {
         return VexBotBridge.isBot(var0, var1);
      } catch (Throwable var3) {
         return false;
      }
   }

   static class_1799[] soldierKit(MinecraftServer var0, String var1) {
      class_1799[] var2 = new class_1799[41];
      var2[0] = Kits.item(var0, var1);
      var2[1] = Kits.item(var0, "minecraft:golden_apple 16");
      var2[39] = Kits.item(var0, Kits.HELMET);
      var2[38] = Kits.item(var0, Kits.CHEST);
      var2[37] = Kits.item(var0, Kits.LEGS);
      var2[36] = Kits.item(var0, Kits.BOOTS);
      var2[40] = Kits.item(var0, "minecraft:shield");
      return var2;
   }
}
