package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.class_124;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;

final class Settings {
   private static final Object[][] MINE = new Object[][]{
      {"objectiveBar", class_1802.field_8251, "Objective bar", "Story objective at the top of the screen", "(only without the mod on your game)"},
      {"missionTitles", class_1802.field_8529, "Mission titles", "Big titles when a mission starts or ends"},
      {"tpaRequests", class_1802.field_8634, "Teleport requests", "Let others send you /tpa and /tpahere"},
      {"joinRequests", class_1802.field_8575, "Party join requests", "Let others ask to join your party (/parties)"},
      {"arenaMessages", class_1802.field_8371, "Arena fight messages", "Who beat who in the colosseum"},
      {"menuSounds", class_1802.field_8643, "Menu sounds", "Clicks and dings in menus"}
   };
   private static final Map<String, String[]> INFO = new HashMap<>();
   private static final Map<String, int[]> STEPS = new HashMap<>();
   private static final int[] DEFAULT_STEPS = new int[]{0, 1, 2, 3, 5, 10, 15, 20, 30, 50, 100, 150, 200, 300};

   private Settings() {
   }

   static void register(CommandDispatcher<class_2168> var0) {
      var0.register((LiteralArgumentBuilder)class_2170.method_9247("settings").executes(var0x -> open(((class_2168)var0x.getSource()).method_9207())));
   }

   private static boolean op(class_3222 var0) {
      return class_2170.method_71774(class_2170.field_31839).test(var0.method_64396());
   }

   static int open(class_3222 var0) {
      Gui var1 = new Gui("Settings", 4, class_124.field_1075);
      int var2 = 0;

      for (Object[] var6 : MINE) {
         String var7 = (String)var6[0];
         boolean var8 = Prefs.on(var0.method_5667(), var7);
         String[] var9 = new String[var6.length - 2];

         for (int var10 = 3; var10 < var6.length; var10++) {
            var9[var10 - 3] = (String)var6[var10];
         }

         var9[var9.length - 1] = "Click to turn " + (var8 ? "off" : "on");
         class_1799 var12 = Gui.item((class_1792)var6[1], var6[2] + ": " + (var8 ? "ON" : "OFF"), var8 ? class_124.field_1060 : class_124.field_1061, var9);
         var1.set(var1.inner(var2++), var8 ? Gui.glow(var12) : var12, var1x -> {
            boolean var2x = Prefs.toggle(var1x.method_5667(), var7);
            if (var7.equals("sidebar") && !var2x) {
               Sidebar.hide(var1x);
            }

            open(var1x);
         });
      }

      boolean var11 = Essentials.afk(var0.method_5667());
      var1.set(
         var1.inner(7),
         Gui.item(
            class_1802.field_8557,
            "AFK: " + (var11 ? "YES" : "no"),
            var11 ? class_124.field_1054 : class_124.field_1080,
            "AFK players don't hold up ready checks",
            "Click to switch - /afk"
         ),
         var0x -> {
            var0x.method_7346();
            var0x.method_51469().method_8503().method_3734().method_44252(var0x.method_64396(), "afk");
         }
      );
      var1.set(var1.inner(8), Gui.item(class_1802.field_8789, "Homes", class_124.field_1065, "/sethome [name], /home [name], /homes"), var0x -> {
         var0x.method_7346();
         var0x.method_51469().method_8503().method_3734().method_44252(var0x.method_64396(), "homes");
      });
      if (op(var0)) {
         var1.set(
            var1.bottom(4),
            Gui.glow(Gui.item(class_1802.field_8782, "Server settings", class_124.field_1061, "Every option of the server", "Operators only")),
            Settings::server
         );
      }

      var1.set(var1.bottom(8), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
      var1.open(var0);
      return 1;
   }

   private static void info(String var0, String var1, String var2, int... var3) {
      INFO.put(var0, new String[]{var1, var2});
      if (var3.length > 0) {
         STEPS.put(var0, var3);
      }
   }

   static void server(class_3222 var0) {
      server(var0, 0);
   }

   static void server(class_3222 var0, int var1) {
      if (op(var0)) {
         SmpConfig var2 = SmpConfig.get();
         ArrayList var3 = new ArrayList();

         for (Field var7 : SmpConfig.class.getFields()) {
            if (!Modifier.isStatic(var7.getModifiers()) && (var7.getType() == boolean.class || var7.getType() == int.class || var7.getType() == String.class)) {
               var3.add(var7);
            }
         }

         byte var15 = 28;
         int var16 = Math.max(1, (var3.size() + var15 - 1) / var15);
         int var17 = Math.max(0, Math.min(var1, var16 - 1));
         Gui var18 = new Gui("All settings " + (var17 + 1) + "/" + var16, 6, class_124.field_1061);

         for (int var8 = 0; var8 < var15 && var17 * var15 + var8 < var3.size(); var8++) {
            Field var9 = (Field)var3.get(var17 * var15 + var8);
            String[] var10 = INFO.getOrDefault(var9.getName(), new String[]{var9.getName(), "config: " + var9.getName()});

            try {
               class_1799 var11;
               if (var9.getType() == boolean.class) {
                  boolean var12 = var9.getBoolean(var2);
                  var11 = Gui.item(
                     var12 ? class_1802.field_8839 : class_1802.field_8197,
                     var10[0] + ": " + (var12 ? "ON" : "OFF"),
                     var12 ? class_124.field_1060 : class_124.field_1061,
                     var10[1],
                     "Click to turn " + (var12 ? "off" : "on")
                  );
                  if (var12) {
                     var11 = Gui.glow(var11);
                  }
               } else if (var9.getType() == int.class) {
                  var11 = Gui.item(class_1802.field_8557, var10[0] + ": " + var9.getInt(var2), class_124.field_1065, var10[1], "Click for the next value");
               } else {
                  String var19 = String.valueOf(var9.get(var2));
                  boolean var13 = var9.getName().toLowerCase().contains("webhook");
                  var11 = Gui.item(
                     class_1802.field_8407,
                     var10[0],
                     class_124.field_1080,
                     "= " + (var19.isEmpty() ? "(empty)" : (var13 ? "(set)" : (var19.length() > 30 ? var19.substring(0, 29) + "…" : var19))),
                     "Text: edit config/unstablesmp.json",
                     "then Reload from file"
                  );
               }

               var18.set(var18.inner(var8), var11, var9.getType() == String.class ? null : var2x -> change(var2x, var9, var17));
            } catch (Exception var14) {
               UnstableSmp.LOG.warn("Settings: can't show {}", var9.getName());
            }
         }

         if (var17 > 0) {
            var18.set(var18.bottom(0), Gui.item(class_1802.field_8107, "Previous page", class_124.field_1068), var1x -> server(var1x, var17 - 1));
         }

         if (var17 < var16 - 1) {
            var18.set(var18.bottom(8), Gui.item(class_1802.field_8107, "Next page", class_124.field_1068), var1x -> server(var1x, var17 + 1));
         }

         var18.set(
            var18.bottom(2), Gui.item(class_1802.field_8674, "Reload from file", class_124.field_1054, "After editing config/unstablesmp.json"), var1x -> {
               var1x.method_51469().method_8503().method_3734().method_44252(var1x.method_64396(), "smpadmin reload");
               server(var1x, var17);
            }
         );
         var18.set(var18.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), AdminMenu::open);
         var18.set(var18.bottom(6), Gui.item(class_1802.field_8251, "Worlds", class_124.field_1075), Worlds::open);
         var18.open(var0);
      }
   }

   private static void change(class_3222 var0, Field var1, int var2) {
      if (op(var0)) {
         SmpConfig var3 = SmpConfig.get();

         try {
            String var4;
            if (var1.getType() == boolean.class) {
               var1.setBoolean(var3, !var1.getBoolean(var3));
               var4 = var1.getBoolean(var3) ? "ON" : "OFF";
            } else {
               int[] var5 = STEPS.getOrDefault(var1.getName(), DEFAULT_STEPS);
               int var6 = var1.getInt(var3);
               int var7 = var5[0];

               for (int var11 : var5) {
                  if (var11 > var6) {
                     var7 = var11;
                     break;
                  }
               }

               var1.setInt(var3, var7);
               SmpConfig.save();
               var4 = String.valueOf(var1.getInt(var3));
            }

            SmpConfig.save();
            if (Mode.story()) {
               Army.apply();
            }

            UnstableSmp.LOG.info("[Settings] {} set {} to {}", new Object[]{var0.method_7334().name(), var1.getName(), var4});
            Txt.tell(var0, INFO.getOrDefault(var1.getName(), new String[]{var1.getName()})[0] + " is now " + var4 + " (saved).", class_124.field_1060);
         } catch (Exception var12) {
            Txt.tell(var0, "Couldn't change that: " + var12.getMessage(), class_124.field_1061);
         }

         server(var0, var2);
      }
   }

   static {
      info("essentials", "Essentials", "/spawn /home /tpa /back /afk");
      info("protectBuilds", "Protect arena + lobby", "Only operators build there");
      info("protectPartyAndAllies", "Ally protection", "Allies can't hurt each other");
      info("partyFriendlyFire", "Party friendly fire", "Party members can hit (never deadly)");
      info("allowArenaDuels", "Story arena duels", "Allies can fight in the story's arena");
      info("characterLook", "Character look", "Players look like their character");
      info("missionTitles", "Mission titles", "Start / complete titles and results");
      info("readyCheck", "Ready check", "READY / NOT YET before a mission");
      info("objectiveBar", "Objective bar", "For players without the mod");
      info("saveParties", "Save parties", "Parties survive restarts");
      info("autoUpdate", "Auto-update", "Download new versions by itself");
      info("updatePrereleases", "Test versions", "Also take pre-releases");
      info("requireStoryForKingdoms", "Story before Kingdoms", "Kingdoms only after finishing the story");
      info("armyPercent", "Army size %", "Story crowds and waves", 25, 50, 75, 100);
      info("soldiersPerSide", "Soldiers per side", "Alive at once on each side", 6, 8, 12, 16, 20);
      info("activeSoldiers", "Fighting soldiers", "Lower it if the server lags", 8, 12, 16, 20, 24);
      info("armyPerExtraPlayer", "Army +% per player", "Extra per extra party member", 0, 5, 10, 15, 25);
      info("bossExtraTotemsPerPlayer", "Boss totems / player", "Extra boss totems per member", 0, 1, 2, 3);
      info("bossExtraTotemsMax", "Boss totems max", "Cap on extra boss totems", 0, 3, 6, 10);
      info("backupsToKeep", "Backups kept", "Newest backups kept", 5, 10, 20, 50);
      info("maxHomes", "Homes per player", "/sethome limit", 0, 1, 3, 5, 10);
      info("teleportDelay", "Teleport countdown (s)", "Stand still before teleporting", 0, 3, 5, 10);
      info("teleportCooldown", "Teleport cooldown (s)", "Between two teleports", 0, 5, 15, 30, 60);
      info("combatTagSeconds", "Combat tag (s)", "No teleporting after a PvP hit", 0, 10, 15, 30);
      info("tpaTimeout", "/tpa expires (s)", "Requests time out", 30, 60, 120);
      info("afkMinutes", "AFK after (min)", "Mark players AFK", 0, 5, 10, 15);
      info("menuClickCooldownMs", "Menu click cooldown (ms)", "Stops spam-clicking", 0, 150, 250, 500);
      info("mapResetDays", "Map reset (days)", "SMP map back to its original", 0, 1, 2, 3, 4, 7, 14);
      info("kitCooldownMinutes", "Kit cooldown (min)", "Between two /kits", 0, 1, 3, 5, 10, 30);
      info("weaponCooldownSeconds", "Cannon cooldown (s)", "Orbital, wither, wolf, arrow", 5, 10, 20, 30, 60);
      info("orbitalPower", "Orbital strike size", "TNT rings of an orbital strike", 2, 4, 6, 8, 10);
      info("warArmySize", "War army size", "Bots on each side of a war", 0, 3, 5, 8, 10);
      info("warMinutes", "War length (min)", "A war ends after this", 3, 5, 10, 15);
      info("citizenBots", "Citizen bots", "Poor players living on the map", 0, 1, 2, 3, 5);
      info("roamerBots", "Strong roaming bots", "Geared bots travelling the map", 0, 1, 2);
      info("roamersAttack", "Roamers attack players", "Strong bots fight players they meet");
      info("smpCannonsBreakBlocks", "Cannons break blocks", "Orbital / wither damage the map");
   }
}
