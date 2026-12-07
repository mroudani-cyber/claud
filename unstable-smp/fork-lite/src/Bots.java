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

   static void despawn(MinecraftServer var0, String var1) {
      try {
         VexBotBridge.despawn(var0, var1);
      } catch (Throwable var3) {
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
