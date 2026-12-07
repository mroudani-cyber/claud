package dev.unstablesmp;

import dev.unstablefarlands.config.FarLandsConfig;
import dev.unstablefarlands.story.Party;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

public final class Army {
   private static volatile int partySize = 1;
   private static long ticks;

   private Army() {
   }

   private static int pct() {
      return Math.max(25, Math.min(400, SmpConfig.get().armyPercent));
   }

   public static int cap(int var0) {
      return Math.max(1, Math.round(var0 * pct() / 100.0F * partyFactor()));
   }

   static void tick(MinecraftServer var0) {
      if (++ticks % 100L == 0L) {
         int var1 = 1;

         try {
            for (class_3222 var3 : var0.method_3760().method_14571()) {
               if (Allies.real(var0, var3) && Party.inParty(var3)) {
                  var1 = Math.max(var1, Party.online(var3).size());
               }
            }
         } catch (Throwable var4) {
         }

         partySize = var1;
      }
   }

   private static float partyFactor() {
      int var0 = Math.max(0, SmpConfig.get().armyPerExtraPlayer);
      return Math.min(1.5F, 1.0F + var0 * (partySize - 1) / 100.0F);
   }

   public static int crowd(int var0, Object var1) {
      return var0 > 0 && var1 != null && !"CIVILIAN".equals(var1.toString()) ? Math.max(1, Math.round(var0 * pct() / 100.0F * partyFactor())) : var0;
   }

   static void apply() {
      try {
         SmpConfig var0 = SmpConfig.get();
         FarLandsConfig var1 = FarLandsConfig.get();
         var1.maxPerSide = Math.max(4, Math.min(20, var0.soldiersPerSide));
         var1.activeSoldiers = Math.max(4, Math.min(24, var0.activeSoldiers));
         var1.nullArmyPercent = Math.max(5, Math.min(100, pct()));
         var1.maxStoryBots = Math.max(30, Math.min(70, 2 * var1.maxPerSide + 30));
         UnstableSmp.LOG
            .info(
               "Story armies: {}% size, {} per side at once, {} fighting, up to {} bots",
               new Object[]{pct(), var1.maxPerSide, var1.activeSoldiers, var1.maxStoryBots}
            );
      } catch (Throwable var2) {
         UnstableSmp.LOG.warn("Could not set the story's army settings: {}", var2.toString());
      }
   }
}
