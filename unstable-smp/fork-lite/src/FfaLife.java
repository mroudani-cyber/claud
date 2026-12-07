package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.OrbitalStrikes;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryManager;
import dev.unstablekingdoms.bots.VexBotBridge;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2246;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_2561;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3481;
import net.minecraft.class_2338.class_2339;
import net.minecraft.class_2902.class_2903;
import net.minecraft.server.MinecraftServer;

final class FfaLife {
   static final String[][] KINGDOMS = new String[][]{
      {"Nether Kingdom", "CLN"},
      {"Cindercrest", "CC"},
      {"Nutopia Alliance", "NUT"},
      {"Far Lands", "FAR"},
      {"NULL", "NUL"},
      {"LAW", "LAW"},
      {"Kingdom of the Caves", "CAV"},
      {"The Mist", "MST"},
      {"Windgrove", "WND"},
      {"Canary", "CAN"},
      {"Monarchs", "MON"},
      {"Pirates", "PIR"}
   };
   static final String[][] RULERS = new String[][]{
      {"Nether Kingdom", "ClownPierce"},
      {"Cindercrest", "Saparata"},
      {"Nutopia Alliance", "ParrotX2"},
      {"Far Lands", "ParrotX2"},
      {"NULL", "SpokeIsHere"},
      {"LAW", "LettuceK"},
      {"Kingdom of the Caves", "Yungyx"},
      {"The Mist", "Flowtives"},
      {"Windgrove", "Cloudwatch_"},
      {"Canary", "LeaderCanary"},
      {"Monarchs", "minth4ra"},
      {"Pirates", "Jaden_MAN"}
   };
   static final String[] OCCUPIED = new String[]{
      "the Spawn castle",
      "Cindercrest",
      "Highwater City",
      "Capital City",
      "the Merchant City",
      "the Northern Council halls",
      "the Steampunk city",
      "Mafia City"
   };
   private static final String[] BEG = new String[]{
      "spare some food? please...", "I lost everything in the last war", "got any bread?", "please don't hurt me, I have nothing", "a gapple... just one..."
   };
   private static final String[] TAUNT = new String[]{"you're next.", "nice armour. it's mine now.", "run.", "this is FFA, nobody is safe", "found you."};
   private static final String[] RESIDENT_LINES = new String[]{
      "welcome to my home. wipe your boots.",
      "watch out, armies pass by here a lot",
      "I heard Wemmbu is around...",
      "stay off my farm!",
      "clown's men came through here last week",
      "if it gets worse we're going to nutopia"
   };
   static boolean enabled = true;
   private static final List<FfaLife.Enc> ENCS = new ArrayList<>();
   private static final Map<String, Long> NEXT = new HashMap<>();
   private static final Map<String, Long> LAST_SAID = new HashMap<>();
   private static final Set<class_2338> HOMES_USED = new HashSet<>();
   static final Random R = new Random();
   static long ticks;
   private static int serial;
   private static final List<Object[]> LATER = new ArrayList<>();
   static FfaLife.Enc lastEnc;
   static final Map<String, String> TITLES = new HashMap<>();

   private FfaLife() {
   }

   static String ruler(String var0) {
      for (String[] var4 : RULERS) {
         if (var4[0].equals(var0)) {
            return var4[1];
         }
      }

      return null;
   }

   static String[][] rivals() {
      int var0 = R.nextInt(100);
      String[] var1 = new String[]{"Cindercrest", "Nutopia Alliance", "Far Lands", "Kingdom of the Caves", "The Mist", "Canary", "Monarchs"};
      if (var0 < 60) {
         return new String[][]{kingdom(var1[R.nextInt(var1.length)]), kingdom("Nether Kingdom")};
      } else if (var0 < 75) {
         return new String[][]{kingdom("NULL"), kingdom("LAW")};
      } else if (var0 < 85) {
         return new String[][]{kingdom("Nether Kingdom"), kingdom("NULL")};
      } else if (var0 < 92) {
         return new String[][]{kingdom("Pirates"), kingdom(var1[R.nextInt(var1.length)])};
      } else {
         String[] var2 = KINGDOMS[R.nextInt(KINGDOMS.length)];

         String[] var3;
         do {
            var3 = KINGDOMS[R.nextInt(KINGDOMS.length)];
         } while (var3 == var2);

         return new String[][]{var2, var3};
      }
   }

   static String raidTitle(String var0, String var1) {
      return var1.equals("Nether Kingdom")
         ? "RAID: " + var0 + " strikes Clown's garrison at " + OCCUPIED[R.nextInt(OCCUPIED.length)]
         : "WAR: " + var0 + " vs " + var1;
   }

   static int maxBots(MinecraftServer var0) {
      // bots don't take real player slots (Slots), so the only limit is what the machine can run
      return Math.max(0, SmpConfig.get().ffaMaxBots);
   }

   static void register(CommandDispatcher<class_2168> var0) {
      var0.register(
         (LiteralArgumentBuilder)((LiteralArgumentBuilder)class_2170.method_9247("storytest").requires(class_2170.method_71774(class_2170.field_31839)))
            .then(class_2170.method_9244("chapter", StringArgumentType.word()).executes(var0x -> {
               class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
               StoryChapter var2 = StoryChapter.byId(StringArgumentType.getString(var0x, "chapter"));
               if (var2 == null) {
                  Txt.tell(var1, "Unknown chapter.", class_124.field_1061);
                  return 0;
               } else {
                  if (var2.replay()) {
                     StoryManager.startReplay(var1, var2);
                  } else {
                     StoryManager.jump(var1, var2);
                  }

                  Txt.tell(var1, "Started " + var2.id(), class_124.field_1080);
                  return 1;
               }
            }))
      );
      var0.register(
         (LiteralArgumentBuilder)((LiteralArgumentBuilder)class_2170.method_9247("orbitaltest").requires(class_2170.method_71774(class_2170.field_31839)))
            .then(class_2170.method_9244("kind", StringArgumentType.word()).executes(var0x -> {
               class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();
               class_243 var2 = var1.method_73189().method_1019(var1.method_5720().method_18805(30.0, 0.0, 30.0));
               OrbitalStrikes.schedule(var1.method_51469(), var2, StringArgumentType.getString(var0x, "kind"), var1, 3);
               Txt.tell(var1, "Orbital strike in 3s.", class_124.field_1080);
               return 1;
            }))
      );
      var0.register(
         (LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)((LiteralArgumentBuilder)class_2170.method_9247(
                              "ffa"
                           )
                           .executes(var0x -> {
                              Free.enter(((class_2168)var0x.getSource()).method_9207());
                              return 1;
                           }))
                        .then(class_2170.method_9247("status").executes(var0x -> status((class_2168)var0x.getSource()))))
                     .then(class_2170.method_9247("leave").executes(var0x -> {
                        Free.leave(((class_2168)var0x.getSource()).method_9207());
                        return 1;
                     })))
                  .then(
                     ((LiteralArgumentBuilder)class_2170.method_9247("spawn").requires(class_2170.method_71774(class_2170.field_31839)))
                        .then(
                           class_2170.method_9244("type", StringArgumentType.word())
                              .executes(
                                 var0x -> {
                                    class_3222 var1 = ((class_2168)var0x.getSource()).method_9207();

                                    FfaLife.Type var2;
                                    try {
                                       var2 = FfaLife.Type.valueOf(StringArgumentType.getString(var0x, "type").toUpperCase());
                                    } catch (IllegalArgumentException var4) {
                                       Txt.tell(var1, "Types: war epic civil patrol duel hunt assassin bandits resident beggar envoy", class_124.field_1061);
                                       return 0;
                                    }

                                    boolean var3 = start(var1.method_51469().method_8503(), var1, var2, true);
                                    Txt.tell(
                                       var1,
                                       var3 ? var2.label + " started near you." : "Could not start " + var2.label + " here (bots off, cap, or no spot).",
                                       var3 ? class_124.field_1060 : class_124.field_1061
                                    );
                                    return var3 ? 1 : 0;
                                 }
                              )
                        )
                  ))
               .then(((LiteralArgumentBuilder)class_2170.method_9247("on").requires(class_2170.method_71774(class_2170.field_31839))).executes(var0x -> {
                  enabled = true;
                  ((class_2168)var0x.getSource()).method_9226(() -> Txt.text("FFA life on", class_124.field_1060), false);
                  return 1;
               })))
            .then(((LiteralArgumentBuilder)class_2170.method_9247("off").requires(class_2170.method_71774(class_2170.field_31839))).executes(var0x -> {
               enabled = false;
               clearAll(((class_2168)var0x.getSource()).method_9211());
               ((class_2168)var0x.getSource()).method_9226(() -> Txt.text("FFA life off - all FFA bots removed", class_124.field_1054), false);
               return 1;
            }))
      );
   }

   private static int status(class_2168 var0) {
      StringBuilder var1 = new StringBuilder("Unstable FFA: ");
      if (!Free.any()) {
         var1.append("nobody is in the FFA right now.");
      } else if (!Bots.available()) {
         var1.append("VexBot is not installed - no armies.");
      } else {
         var1.append(enabled ? "alive" : "off").append(" - ").append(botCount()).append(" fighters out");
         LinkedHashMap<String,Integer> var2 = new LinkedHashMap<>();

         for (FfaLife.Enc var4 : ENCS) {
            var2.merge(var4.type.label, 1, Integer::sum);
         }

         var2.forEach((var1x, var2x) -> var1.append(", ").append(var2x).append("x ").append(var1x));
      }

      String var5 = var1.toString();
      var0.method_9226(() -> Txt.text(var5, class_124.field_1065), false);
      return 1;
   }

   private static int botCount() {
      int var0 = 0;

      for (FfaLife.Enc var2 : ENCS) {
         var0 += var2.a.size() + var2.b.size();
      }

      return var0;
   }

   static List<FfaLife.Enc> ENCS_VIEW() {
      return ENCS;
   }

   static void later(MinecraftServer var0, int var1, Runnable var2) {
      LATER.add(new Object[]{ticks + var1, var2});
   }

   static void tick(MinecraftServer var0) {
      ticks++;
      if (!LATER.isEmpty()) {
         ArrayList<Runnable> var1 = new ArrayList<>();
         Iterator var2 = LATER.iterator();

         while (var2.hasNext()) {
            Object[] var3 = (Object[])var2.next();
            if ((Long)var3[0] <= ticks) {
               var2.remove();
               var1.add((Runnable)var3[1]);
            }
         }

         for (Runnable var4 : var1) {
            try {
               var4.run();
            } catch (Throwable var6) {
               UnstableSmp.LOG.warn("[FFA] scheduled action failed: {}", var6.toString());
            }
         }
      }

      if (Free.any()) {
         Director.tick(var0);
      }

      if (Free.any() && enabled) {
         if (ticks % 40L != 0L || Bots.available()) {
            if (ticks % 40L == 0L) {
               fights(var0);
            }

            if (ticks % 100L == 0L) {
               cleanup(var0);
            }

            if (ticks % 200L == 0L) {
               ambience(var0);
            }

            if (ticks % 100L == 50L) {
               spawnRolls(var0);
            }
         }
      } else {
         if (!ENCS.isEmpty()) {
            clearAll(var0);
         }
      }
   }

   static List<class_3222> watchers(MinecraftServer var0) {
      ArrayList var1 = new ArrayList();

      for (class_3222 var3 : var0.method_3760().method_14571()) {
         if (Allies.real(var0, var3)) {
            var1.add(var3);
         }
      }

      return var1;
   }

   static List<class_3222> reals(MinecraftServer var0) {
      ArrayList var1 = new ArrayList();

      for (class_3222 var3 : var0.method_3760().method_14571()) {
         if (Allies.real(var0, var3) && var3.method_5805() && !var3.method_7325()) {
            var1.add(var3);
         }
      }

      return var1;
   }

   private static void spawnRolls(MinecraftServer var0) {
      for (class_3222 var2 : reals(var0)) {
         if (var2.method_51469() == var0.method_30002() && Free.is(var2)) {
            String var3 = var2.method_7334().name();
            long var4 = NEXT.getOrDefault(var3, ticks + 400L);
            NEXT.putIfAbsent(var3, var4);
            if (ticks >= var4) {
               NEXT.put(var3, ticks + 900L + R.nextInt(1200));
               int var6 = 0;

               for (FfaLife.Enc var8 : ENCS) {
                  if (var8.center.method_1028(var2.method_23317(), var8.center.field_1351, var2.method_23321()) < 19600.0) {
                     var6++;
                  }
               }

               if (var6 < 3) {
                  start(var0, var2, pick(var2), false);
               }
            }
         }
      }
   }

   private static FfaLife.Type pick(class_3222 var0) {
      boolean var1 = var0.method_51469().method_23886();
      Object[][] var2 = new Object[][]{
         {FfaLife.Type.WAR, 18},
         {FfaLife.Type.CIVIL, 8},
         {FfaLife.Type.PATROL, 14},
         {FfaLife.Type.DUEL, 12},
         {FfaLife.Type.HUNT, 8},
         {FfaLife.Type.ASSASSIN, var1 ? 16 : 3},
         {FfaLife.Type.BANDITS, 9},
         {FfaLife.Type.RESIDENT, var1 ? 4 : 16},
         {FfaLife.Type.BEGGAR, 9},
         {FfaLife.Type.ENVOY, var1 ? 3 : 12},
         {FfaLife.Type.EPIC, 5}
      };
      int var3 = 0;

      for (Object[] var7 : var2) {
         var3 += (Integer)var7[1];
      }

      int var9 = R.nextInt(var3);

      for (Object[] var8 : var2) {
         var9 -= (Integer)var8[1];
         if (var9 < 0) {
            return (FfaLife.Type)var8[0];
         }
      }

      return FfaLife.Type.WAR;
   }

   static boolean start(MinecraftServer var0, class_3222 var1, FfaLife.Type var2, boolean var3) {
      if ((Free.is(var1) || var3 && Free.any()) && Bots.available()) {
         byte var4 = switch (var2) {
            case WAR, CIVIL -> 12;
            case PATROL -> 5;
            case DUEL -> 2;
            case HUNT -> 7;
            default -> 1;
            case BANDITS -> 3;
            case EPIC -> 20;
         };
         if (botCount() + var4 > maxBots(var0)) {
            return false;
         } else {
            class_3218 var5 = var1.method_51469();
            if (var2 == FfaLife.Type.RESIDENT) {
               return resident(var0, var5, var1);
            } else {
               int var6 = var2 == FfaLife.Type.ASSASSIN ? 22 : (var2 == FfaLife.Type.BEGGAR ? 12 : 40);
               int var7 = var2 == FfaLife.Type.ASSASSIN ? 30 : (var2 == FfaLife.Type.BEGGAR ? 20 : 65);
               boolean var8 = var2 == FfaLife.Type.WAR
                  || var2 == FfaLife.Type.CIVIL
                  || var2 == FfaLife.Type.PATROL
                  || var2 == FfaLife.Type.ENVOY
                  || var2 == FfaLife.Type.EPIC;
               class_243 var9 = var8 ? field(var5, var1) : spot(var5, var1, var6, var7);
               if (var9 == null) {
                  return false;
               } else {
                  switch (var2) {
                     case WAR:
                        String[] var24 = KINGDOMS[R.nextInt(KINGDOMS.length)];
                        String[][] var34 = rivals();
                        var24 = var34[0];
                        String[] var40 = var34[1];
                        FfaLife.Enc var43 = new FfaLife.Enc(var2, var24[0], var40[0], var9, ticks);
                        int var44 = var40[0].equals("Nether Kingdom") ? 4 + R.nextInt(3) : 6;
                        int var45 = var40[0].equals("Nether Kingdom") ? 7 + R.nextInt(3) : 6;
                        army(var0, var5, var43, var43.a, var24[1], "Knight", var9, -18, var44, real(var0, troop(var24[1]), soldier("netherite")));
                        army(var0, var5, var43, var43.b, var40[1], "Knight", var9, 18, var45, real(var0, troop(var40[1]), soldier("netherite")));
                        return begin(
                           var0,
                           var43,
                           var1,
                           raidTitle(var24[0], var40[0]),
                           "Two armies are fighting nearby - join a side or loot the losers",
                           class_124.field_1061
                        );
                     case CIVIL:
                        String[] var23 = KINGDOMS[R.nextInt(KINGDOMS.length)];
                        FfaLife.Enc var33 = new FfaLife.Enc(var2, var23[0] + " loyalists", var23[0] + " rebels", var9, ticks);
                        army(var0, var5, var33, var33.a, var23[1], "Loyal", var9, -18, 6, real(var0, troop(var23[1]), soldier("iron")));
                        army(
                           var0,
                           var5,
                           var33,
                           var33.b,
                           var23[1],
                           "Rebel",
                           var9,
                           18,
                           6,
                           real(var0, new String[]{"Normal_bandit", "SwightBanditSMP", "Bandit_NORMAL"}, soldier("chainmail"))
                        );
                        return begin(var0, var33, var1, "CIVIL WAR in " + var23[0], "The kingdom split in two - loyalists against rebels", class_124.field_1065);
                     case PATROL:
                        String[] var22 = KINGDOMS[R.nextInt(KINGDOMS.length)];
                        FfaLife.Enc var32 = new FfaLife.Enc(
                           var2, var22[0], null, new class_243(var1.method_23317(), var1.method_23318(), var1.method_23321()), ticks
                        );
                        var32.angle = Math.atan2(var9.field_1350 - var1.method_23321(), var9.field_1352 - var1.method_23317());
                        army(var0, var5, var32, var32.a, var22[1], "Guard", var9, 0, 5, real(var0, troop(var22[1]), soldier("iron")));
                        return begin(
                           var0, var32, var1, null, "A " + var22[0] + " army is patrolling the area - they attack anyone who gets close", class_124.field_1054
                        );
                     case DUEL:
                        List var21 = freePros(var0);
                        var21.removeIf(c -> Hunts.realm(((StoryCharacter) c).ign) != null);
                        if (var21.size() < 2) {
                           return false;
                        }

                        StoryCharacter var31 = null;
                        StoryCharacter var39 = null;
                        for (int i = 0; i < var21.size() && var39 == null; i++) {
                           for (int j = i + 1; j < var21.size(); j++) {
                              StoryCharacter x = (StoryCharacter) var21.get(i), y = (StoryCharacter) var21.get(j);
                              if (enemies(proSide(x.ign), proSide(y.ign))) {
                                 var31 = x;
                                 var39 = y;
                                 break;
                              }
                           }
                        }
                        if (var39 == null) {
                           return false;
                        }
                        FfaLife.Enc var42 = new FfaLife.Enc(var2, var31.displayName, var39.displayName, var9, ticks);
                        pro(var0, var5, var42, var42.a, var31, var9.method_1031(-4.0, 0.0, 0.0));
                        pro(var0, var5, var42, var42.b, var39, var9.method_1031(4.0, 0.0, 0.0));
                        return begin(
                           var0,
                           var42,
                           var1,
                           var31.displayName + " vs " + var39.displayName,
                           "Two pros are fighting nearby - the winner might come for you",
                           class_124.field_1061
                        );
                     case HUNT:
                        // a hunt is a journey with a reason, not a pro dropped next to you (see Hunts)
                        FfaLife.Enc hunt = new FfaLife.Enc(var2, "Hunt", null, var1.method_73189(), ticks);
                        if (Hunts.begin(var0, var5, var1, hunt, freePros(var0))) {
                           ENCS.add(hunt);
                           return true;
                        }
                        for (String b : hunt.a) Bots.despawnNow(var0, b);
                        return false;
                     case ASSASSIN:
                        FfaLife.Enc var19 = new FfaLife.Enc(var2, "Assassin", null, var9, ticks);
                        var19.target = var1.method_7334().name();
                        String var29 = name("Shade");
                        if (spawn(var0, var5, var29, var9, real(var0, new String[]{"invisknight", "Invisible_knight", "invisknightbot"}, assassin()))) {
                           var19.a.add(var29);
                           cmd(var0, "effect give " + var29 + " minecraft:speed 600 1 true");
                           cmd(var0, "effect give " + var29 + " minecraft:invisibility 40 0 true");
                           ENCS.add(var19);
                           Txt.tell(var1, "You feel like someone is watching you...", class_124.field_1063);
                           // an assassin comes for a reason: he says who paid and why, then strikes
                           String[] why = Roles.contract(var0, var1);
                           Director.hold(var29);
                           Director.look(var29, var19.target);
                           final class_3222 tgt = var1;
                           later(var0, 50, () -> {
                              Txt.tell(tgt, "☠ A contract is out on you: " + why[1], class_124.field_1061);
                              Director.speak(var0, var29, why[0]);
                           });
                           later(var0, 110, () -> Bots.attack(var29, tgt.method_7334().name()));
                           return true;
                        }

                        return false;
                     case BANDITS:
                        FfaLife.Enc var18 = new FfaLife.Enc(var2, "Bandits", null, var9, ticks);
                        var18.target = var1.method_7334().name();
                        army(
                           var0,
                           var5,
                           var18,
                           var18.a,
                           "",
                           "Bandit",
                           var9,
                           0,
                           3,
                           real(var0, new String[]{"Bandit_NORMAL", "Normal_bandit", "bandit", "SwightBanditSMP"}, soldier("leather"))
                        );
                        if (var18.a.isEmpty()) {
                           return false;
                        }

                        for (String var37 : var18.a) {
                           Bots.attack(var37, var18.target);
                        }

                        ENCS.add(var18);
                        say(var0, var18.a.get(0), "get them! take everything!", 120);
                        return true;
                     case RESIDENT:
                     default:
                        return false;
                     case BEGGAR:
                        FfaLife.Enc var17 = new FfaLife.Enc(var2, "Poor player", null, var9, ticks);
                        String var27 = name("Poor");
                        if (spawn(var0, var5, var27, var9, real(var0, new String[]{"mappicpoor", "spokepoor"}, beggar()))) {
                           var17.a.add(var27);
                           walk(var0, var27, new class_243(var1.method_23317(), var1.method_23318(), var1.method_23321()));
                           ENCS.add(var17);
                           return true;
                        }

                        return false;
                     case ENVOY:
                        String[] var16 = KINGDOMS[R.nextInt(KINGDOMS.length)];

                        String[] var26;
                        do {
                           var26 = KINGDOMS[R.nextInt(KINGDOMS.length)];
                        } while (var26 == var16);

                        FfaLife.Enc var36 = new FfaLife.Enc(var2, var16[0], var26[0], var9, ticks);
                        String var41 = name("King_" + var16[1]);
                        if (!spawn(var0, var5, var41, var9, real(var0, new String[]{"King", "king", "Lawdia"}, soldier("netherite")))) {
                           return false;
                        }

                        var36.a.add(var41);
                        army(var0, var5, var36, var36.a, var16[1], "Guard", var9, 0, 4, real(var0, troop(var16[1]), soldier("iron")));
                        ENCS.add(var36);
                        Director.envoy(var0, var5, var36, var16[0], var26[0]);
                        return true;
                     case EPIC:
                        String[] var10 = kingdom(R.nextBoolean() ? "Nutopia Alliance" : "Cindercrest");
                        String[] var11 = kingdom("Nether Kingdom");
                        if (R.nextInt(3) == 0) {
                           String[][] var12 = rivals();
                           var10 = var12[0];
                           var11 = var12[1];
                        }

                        FfaLife.Enc var35 = new FfaLife.Enc(var2, var10[0], var11[0], var9, ticks);
                        var35.epic = true;
                        int[] var13 = new int[]{1000, 1000, 600, 300, 150, 80};
                        var35.reserveA = var13[R.nextInt(var13.length)];
                        var35.reserveB = R.nextInt(3) == 0 ? var35.reserveA : var13[R.nextInt(var13.length)];
                        if (var11[0].equals("Nether Kingdom")) {
                           var35.reserveB = Math.max(var35.reserveB, 1000) * (1 + R.nextInt(3));
                           var35.reserveA = Math.min(var35.reserveA, 600);
                        }

                        int var14 = var35.reserveA >= var35.reserveB ? 10 : Math.max(5, 10 * var35.reserveA / Math.max(1, var35.reserveB) + 3);
                        int var15 = var35.reserveB >= var35.reserveA ? 10 : Math.max(5, 10 * var35.reserveB / Math.max(1, var35.reserveA) + 3);
                        army(var0, var5, var35, var35.a, var10[1], "Knight", var9, -22, var14, kit(var0, soldier("netherite")));
                        army(var0, var5, var35, var35.b, var11[1], "Knight", var9, 22, var15, kit(var0, soldier("netherite")));
                        return begin(
                           var0,
                           var35,
                           var1,
                           "GREAT WAR: " + var10[0] + " vs " + var11[0],
                           var35.reserveA + var14 + " against " + (var35.reserveB + var15) + ". The kingdoms march",
                           class_124.field_1061
                        );
                  }
               }
            }
         }
      } else {
         return false;
      }
   }

   static String customWar(MinecraftServer var0, class_3222 var1, class_243 var2, String var3, String var4, int var5, int var6, int var7, int var8, String var9) {
      class_3218 var10 = var1.method_51469();
      boolean var11 = var7 + var8 > 0;
      FfaLife.Enc var12 = new FfaLife.Enc(var11 ? FfaLife.Type.EPIC : FfaLife.Type.WAR, var3, var4, var2, ticks);
      var12.epic = var11;
      var12.reserveA = Math.max(0, var7);
      var12.reserveB = Math.max(0, var8);
      String var13 = tagOf(var3);
      String var14 = tagOf(var4);
      class_1799[] var15 = var9.equals("kit") ? real(var0, troop(var13), soldier("diamond")) : kit(var0, soldier(var9));
      class_1799[] var16 = var9.equals("kit") ? real(var0, troop(var14), soldier("diamond")) : kit(var0, soldier(var9));
      army(var0, var10, var12, var12.a, var13, "Knight", var2, -20, Math.max(1, Math.min(14, var5)), var15);
      army(var0, var10, var12, var12.b, var14, "Knight", var2, 20, Math.max(1, Math.min(14, var6)), var16);
      if (var13.isEmpty()) {
         titles(var12.a, var3);
      }

      if (var14.isEmpty()) {
         titles(var12.b, var4);
      }

      lastEnc = var12;
      return !begin(
            var0,
            var12,
            var1,
            (var11 ? "GREAT WAR: " : "WAR: ") + var3 + " vs " + var4,
            var5 + var12.reserveA + " against " + (var6 + var12.reserveB),
            class_124.field_1061
         )
         ? "error: nobody could be spawned there"
         : "war declared: "
            + var3
            + " ("
            + var12.a.size()
            + " on the field, "
            + var12.reserveA
            + " in reserve) vs "
            + var4
            + " ("
            + var12.b.size()
            + ", "
            + var12.reserveB
            + ") at "
            + (int)var2.field_1352
            + ","
            + (int)var2.field_1350
            + ". leaders: "
            + (var12.a.isEmpty() ? "-" : var12.a.get(0))
            + " / "
            + (var12.b.isEmpty() ? "-" : var12.b.get(0));
   }

   static void titles(List<String> var0, String var1) {
      for (int var2 = 0; var2 < var0.size(); var2++) {
         TITLES.put((String)var0.get(var2), var2 == 0 ? var1 + " commander" : var1 + " soldier");
      }
   }

   static class_1799[] kit(MinecraftServer var0, String[] var1) {
      return inv(var0, var1);
   }

   static boolean begin(MinecraftServer var0, FfaLife.Enc var1, class_3222 var2, String var3, String var4, class_124 var5) {
      if (var1.a.isEmpty() && var1.b.isEmpty()) {
         return false;
      } else {
         ENCS.add(var1);
         String var6 = ruler(var1.sideA);
         String var7 = var1.sideB == null ? null : ruler(var1.sideB);
         if (var6 != null && !var1.a.isEmpty() && (var1.type == FfaLife.Type.WAR || var1.type == FfaLife.Type.EPIC)) {
            TITLES.put(var1.a.get(0), var6 + "'s general");
         }

         if (var7 != null && !var1.b.isEmpty() && (var1.type == FfaLife.Type.WAR || var1.type == FfaLife.Type.EPIC)) {
            TITLES.put(var1.b.get(0), var7 + "'s general");
         }

         if (var1.type != FfaLife.Type.WAR && var1.type != FfaLife.Type.CIVIL && var1.type != FfaLife.Type.EPIC) {
            for (int var8 = 0; var8 < Math.max(var1.a.size(), var1.b.size()); var8++) {
               if (var8 < var1.a.size() && !var1.b.isEmpty()) {
                  Bots.attack(var1.a.get(var8), var1.b.get(var8 % var1.b.size()));
               }

               if (var8 < var1.b.size() && !var1.a.isEmpty()) {
                  Bots.attack(var1.b.get(var8), var1.a.get(var8 % var1.a.size()));
               }
            }
         } else {
            Director.war(var0, var1);
         }

         String var11 = direction(var2, var1.center);

         for (class_3222 var10 : reals(var0)) {
            if (var10.method_5707(var1.center) < 25600.0) {
               if (var3 != null) {
                  var10.method_64398(
                     Txt.text("⚔ " + var3 + " ", var5)
                        .method_10852(Txt.text("(" + var11 + ") ", class_124.field_1068))
                        .method_10852(Txt.text(var4, class_124.field_1080))
                  );
               } else {
                  var10.method_64398(Txt.text("⚑ " + var4, var5));
               }
            }
         }

         return true;
      }
   }

   private static String direction(class_3222 var0, class_243 var1) {
      double var2 = var1.field_1352 - var0.method_23317();
      double var4 = var1.field_1350 - var0.method_23321();
      int var6 = (int)Math.round(Math.hypot(var2, var4));
      String var7 = var4 < -Math.abs(var2) / 2.0 ? "north" : (var4 > Math.abs(var2) / 2.0 ? "south" : "");
      String var8 = var2 > Math.abs(var4) / 2.0 ? "east" : (var2 < -Math.abs(var4) / 2.0 ? "west" : "");
      String var9 = var7 + (!var7.isEmpty() && !var8.isEmpty() ? "-" : "") + var8;
      return var6 + " blocks " + (var9.isEmpty() ? "away" : var9);
   }

   static void army(
      MinecraftServer var0,
      class_3218 var1,
      FfaLife.Enc var2,
      List<String> var3,
      String var4,
      String var5,
      class_243 var6,
      int var7,
      int var8,
      class_1799[] var9
   ) {
      // armies don't appear on the battlefield: they set out from their own castle's side, out of sight,
      // and march in as a column (the general last); Director holds the battle until they've arrived
      class_243 march = null;
      double[] col = null;
      if (SmpConfig.get().warMarch && (var2.type == FfaLife.Type.WAR || var2.type == FfaLife.Type.EPIC)) {
         String side = var3 == var2.a ? var2.sideA : var2.sideB;
         march = staging(var0, var1, side, var6, var7);
         if (march != null) col = new double[]{var6.field_1352 - march.field_1352, var6.field_1350 - march.field_1350};
         if (col != null) {
            double l = Math.max(1.0, Math.hypot(col[0], col[1]));
            col[0] /= l;
            col[1] /= l;
         }
      }
      for (int var10 = 0; var10 < var8; var10++) {
         String var11 = name(var5 + (var4.isEmpty() ? "" : "_" + var4));
         class_243 var12 = null;

         if (march != null) {
            // a column three wide, file after file, leader at the back
            int file = var10 == 0 ? var8 : var10;
            double back = file / 3 * 2.2, side = (file % 3 - 1) * 1.8;
            for (int var13 = 0; var13 < 4 && var12 == null; var13++) {
               var12 = ground(var1, march.field_1352 - col[0] * back - col[1] * side + R.nextDouble() - 0.5,
                  march.field_1350 - col[1] * back + col[0] * side + R.nextDouble() - 0.5);
            }
         }
         for (int var13 = 0; var13 < 6 && var12 == null; var13++) {
            var12 = ground(
               var1,
               var6.field_1352 + var7 + R.nextInt(5 + var13 * 2) - 2.0 - var13,
               var6.field_1350 + (var10 - var8 / 2) * 2.5 + R.nextInt(1 + var13 * 2) - var13
            );
         }

         class_1799[] var15 = new class_1799[var9.length];

         for (int var14 = 0; var14 < var9.length; var14++) {
            var15[var14] = var9[var14] == null ? class_1799.field_8037 : var9[var14].method_7972();
         }

         if (var12 != null && spawn(var0, var1, var11, var12, var15)) {
            var3.add(var11);
         }
      }
   }

   /** Where an army sets out from: towards its own castle, far enough that nobody sees it appear. */
   static class_243 staging(MinecraftServer s, class_3218 w, String side, class_243 battle, int offset) {
      double dx = offset < 0 ? -1 : 1, dz = 0;
      class_243 home = null;
      try {
         home = Plans.siteOf(side);
      } catch (Throwable ignored) {
      }
      double far = SmpConfig.get().warMarchDistance;
      if (home != null) {
         double hx = home.field_1352 - battle.field_1352, hz = home.field_1350 - battle.field_1350, l = Math.hypot(hx, hz);
         if (l > 40) {
            dx = hx / l;
            dz = hz / l;
            far = Math.min(far, Math.max(60, l - 20));
         }
      }
      for (double d = far; d >= 50; d -= 15) {
         double x = battle.field_1352 + dx * d, z = battle.field_1350 + dz * d;
         if (!w.method_8393((int) Math.floor(x) >> 4, (int) Math.floor(z) >> 4)) continue;
         boolean seen = false;
         for (class_3222 p : reals(s)) {
            if (p.method_51469() == w && p.method_73189().method_1025(new class_243(x, p.method_23318(), z)) < 40 * 40) seen = true;
         }
         if (seen && d > 60) continue;
         class_243 g = ground(w, x, z);
         if (g != null) return g;
      }
      return null;
   }

   /** The side a pro fights for (empty = his own man, fights anyone). */
   static String proSide(String ign) {
      String l = ign == null ? "" : ign.toLowerCase(java.util.Locale.ROOT);
      if (l.startsWith("parrot") || l.startsWith("theobald") || l.startsWith("reina")) return "Nutopia Alliance";
      if (l.startsWith("saparata") || l.startsWith("flamefrags") || l.startsWith("lomedy")) return "Cindercrest";
      if (l.startsWith("clownpierce")) return "Nether Kingdom";
      if (l.startsWith("spoke")) return "NULL";
      if (l.startsWith("arachn1d")) return ""; // dethroned from the Kingdom of the Caves - his own man now
      return "";
   }

   /** Would these two sides fight? Allies and neutral kingdoms don't; lone players fight anyone. */
   static boolean enemies(String a, String b) {
      if (a.isEmpty() || b.isEmpty()) return !a.equals(b) || a.isEmpty();
      if (a.equals(b)) return false;
      for (String r : Roles.RIVALS.getOrDefault(a, new String[0])) if (r.equals(b)) return true;
      for (String r : Roles.RIVALS.getOrDefault(b, new String[0])) if (r.equals(a)) return true;
      return false;
   }

   static void pro(MinecraftServer var0, class_3218 var1, FfaLife.Enc var2, List<String> var3, StoryCharacter var4, class_243 var5) {
      String var6 = var4.ign.length() > 16 ? var4.ign.substring(0, 16) : var4.ign;
      class_243 var7 = ground(var1, var5.field_1352, var5.field_1350);
      if (var7 != null && var0.method_3760().method_14566(var6) == null) {
         String var8 = Kits.storyKit(var0, var4);
         class_1799[] var9 = null;

         try {
            var9 = var8 == null ? null : VexBotBridge.loadKit(var0, var8);
         } catch (Throwable var12) {
         }

         if (var9 == null) {
            var9 = real(var0, new String[]{"Lawdia", "Cindercrest_Soldier"}, soldier("diamond"));
         } else {
            for (int var10 = 0; var10 < var9.length; var10++) {
               if (var9[var10] == null) {
                  var9[var10] = class_1799.field_8037;
               }
            }
         }

         if (Bots.spawn(var0, var6, var7, R.nextFloat() * 360.0F, var1, var9)) {
            var3.add(var6);
            if (var4 == StoryCharacter.THEOBALD) {
               try {
                  pro(var0, var1, var2, var3, StoryCharacter.REINADROP, var5.method_1031(2.0, 0.0, 1.5));
               } catch (Throwable ignored) {
               }
            }

            try {
               VexBotBridge.skill(var6, "HARD");
            } catch (Throwable var11) {
            }
         }
      }
   }

   private static List<StoryCharacter> freePros(MinecraftServer var0) {
      ArrayList var1 = new ArrayList();
      Map var2 = Kits.real(var0);

      for (StoryCharacter var6 : Kits.PROS) {
         if (var0.method_3760().method_14566(var6.ign) == null && var2.containsKey(var6)) {
            var1.add(var6);
         }
      }

      Collections.shuffle(var1, R);
      return var1;
   }

   private static boolean resident(MinecraftServer var0, class_3218 var1, class_3222 var2) {
      class_2338 var3 = findBed(var1, var2);
      if (var3 == null) {
         return start(var0, var2, FfaLife.Type.BEGGAR, true);
      } else {
         class_243 var4 = ground(var1, var3.method_10263() + 0.5, var3.method_10260() + 1.5);
         if (var4 == null || Math.abs(var4.field_1351 - var3.method_10264()) > 4.0) {
            var4 = new class_243(var3.method_10263() + 0.5, var3.method_10264() + 0.6, var3.method_10260() + 0.5);
         }

         FfaLife.Enc var5 = new FfaLife.Enc(FfaLife.Type.RESIDENT, "Resident", null, var4, ticks);
         var5.home = var3;
         String var6 = name("Settler");
         if (!spawn(var0, var1, var6, var4, real(var0, new String[]{"yungyciv", "ReinaCivil", "BountyCivDia", "JadenEggCivBot"}, residentKit()))) {
            return false;
         } else {
            var5.a.add(var6);
            HOMES_USED.add(var3);
            ENCS.add(var5);
            return true;
         }
      }
   }

   private static class_2338 findBed(class_3218 var0, class_3222 var1) {
      int var2 = (int)Math.floor(var1.method_23317());
      int var3 = (int)Math.floor(var1.method_23318());
      int var4 = (int)Math.floor(var1.method_23321());
      ArrayList var5 = new ArrayList();
      class_2339 var6 = new class_2339();

      for (byte var7 = -56; var7 <= 56; var7 += 2) {
         for (byte var8 = -56; var8 <= 56; var8 += 2) {
            if (var0.method_8393(var2 + var7 >> 4, var4 + var8 >> 4)) {
               for (int var9 = -10; var9 <= 14; var9++) {
                  var6.method_10103(var2 + var7, var3 + var9, var4 + var8);
                  class_2680 var10 = var0.method_8320(var6);
                  if (var10.method_26164(class_3481.field_16443)) {
                     class_2338 var11 = var6.method_10062();
                     boolean var12 = false;

                     for (class_2338 var14 : HOMES_USED) {
                        if (var14.method_10262(var11) < 64.0) {
                           var12 = true;
                           break;
                        }
                     }

                     if (!var12 && var11.method_19455(new class_2338(var2, var3, var4)) > 12) {
                        var5.add(var11);
                     }
                  }
               }
            }
         }
      }

      return var5.isEmpty() ? null : (class_2338)var5.get(R.nextInt(var5.size()));
   }

   private static void fights(MinecraftServer var0) {
      for (FfaLife.Enc var2 : ENCS) {
         prune(var0, var2);
         if (!Director.holds(var2)) {
            switch (var2.type) {
               case WAR:
               case CIVIL:
               case DUEL:
               case EPIC:
                  if (var2.over || (!var2.a.isEmpty() || var2.reserveA > 0) && (!var2.b.isEmpty() || var2.reserveB > 0)) {
                     if (!var2.over && ticks % 80L == 0L) {
                        for (String var14 : var2.a) {
                           Bots.attack(var14, var2.b.get(R.nextInt(var2.b.size())));
                        }

                        for (String var15 : var2.b) {
                           Bots.attack(var15, var2.a.get(R.nextInt(var2.a.size())));
                        }
                     }
                  } else {
                     var2.over = true;
                     var2.overAt = ticks;
                     List<String> var9 = var2.a.isEmpty() ? var2.b : var2.a;
                     String var13 = var2.a.isEmpty() ? var2.sideB : var2.sideA;
                     if (!var9.isEmpty() && var13 != null) {
                        tellNear(
                           var0,
                           var2.center,
                           160.0,
                           Txt.text("⚔ " + var13 + " won the " + (var2.type == FfaLife.Type.DUEL ? "fight" : "battle") + "!", class_124.field_1065)
                        );
                        if (var2.type == FfaLife.Type.DUEL || R.nextInt(3) == 0) {
                           class_3222 var16 = nearestReal(var0, var2.center, 90.0);
                           if (var16 != null) {
                              for (String var18 : var9) {
                                 Bots.attack(var18, var16.method_7334().name());
                              }

                              say(
                                 var0,
                                 (String)var9.get(0),
                                 var2.type == FfaLife.Type.DUEL ? "who's next? " + var16.method_7334().name() + "?" : "there's another one - get them!",
                                 100
                              );
                           }
                        }
                     }
                  }
                  break;
               case PATROL:
                  patrol(var0, var2);
               case HUNT:
               case ASSASSIN:
               case BANDITS:
               case ENVOY:
               default:
                  break;
               case RESIDENT:
                  if (var2.a.isEmpty() || ticks % 200L != 0L) {
                     break;
                  }

                  String var8 = var2.a.get(0);
                  class_3222 var12 = var0.method_3760().method_14566(var8);
                  boolean var5 = var12 != null && var12.method_51469().method_23886();
                  class_243 var6 = var5
                     ? new class_243(var2.home.method_10263() + 0.5, var2.home.method_10264() + 0.6, var2.home.method_10260() + 0.5)
                     : var2.center.method_1031(R.nextInt(17) - 8, 0.0, R.nextInt(17) - 8);
                  walk(var0, var8, var6);
                  class_3222 var7 = nearestReal(var0, var2.center, 6.0);
                  if (var7 != null) {
                     say(var0, var8, RESIDENT_LINES[R.nextInt(RESIDENT_LINES.length)], 60);
                  }
                  break;
               case BEGGAR:
                  class_3222 var3 = nearestReal(var0, var2.center, 60.0);
                  if (var3 != null && !var2.a.isEmpty()) {
                     class_3222 var4 = var0.method_3760().method_14566(var2.a.get(0));
                     if (var4 != null && var4.method_5858(var3) < 25.0) {
                        say(var0, var2.a.get(0), BEG[R.nextInt(BEG.length)], 30);
                     } else if (ticks % 120L == 0L) {
                        walk(var0, var2.a.get(0), new class_243(var3.method_23317(), var3.method_23318(), var3.method_23321()));
                     }
                  }
            }
         }
      }
   }

   private static void patrol(MinecraftServer var0, FfaLife.Enc var1) {
      if (!var1.a.isEmpty()) {
         class_3222 var2 = var0.method_3760().method_14566(var1.a.get(0));
         if (var2 != null) {
            class_3222 var3 = nearestReal(var0, new class_243(var2.method_23317(), var2.method_23318(), var2.method_23321()), 12.0);
            if (var3 != null && !var3.method_68878()) {
               if (var1.target == null || !var1.target.equals(var3.method_7334().name())) {
                  var1.target = var3.method_7334().name();

                  for (String var5 : var1.a) {
                     Bots.attack(var5, var1.target);
                  }

                  say(var0, var1.a.get(0), "halt! this is " + var1.sideA + " land!", 60);
               }
            } else {
               var1.target = null;
               if (ticks % 160L == 0L) {
                  var1.angle = var1.angle + Math.toRadians(30.0);
                  double var4 = 55.0;
                  class_243 var6 = var1.center;
                  class_3222 var7 = nearestReal(var0, var6, 220.0);
                  if (var7 != null) {
                     var6 = new class_243(var7.method_23317(), var7.method_23318(), var7.method_23321());
                  }

                  class_243 var8 = ground(var2.method_51469(), var6.field_1352 + Math.cos(var1.angle) * var4, var6.field_1350 + Math.sin(var1.angle) * var4);
                  if (var8 != null) {
                     double[] var9 = Director.dir(new class_243(var2.method_23317(), var2.method_23318(), var2.method_23321()), var8);
                     walk(var0, var1.a.get(0), var8);

                     for (int var10 = 1; var10 < var1.a.size(); var10++) {
                        int var11 = (var10 + 1) / 2;
                        walk(var0, var1.a.get(var10), Director.at(var2.method_51469(), var8, var9, -var11 * 2.2, var10 % 2 == 1 ? -1.1 : 1.1));
                     }
                  }
               }
            }
         }
      }
   }

   private static void prune(MinecraftServer var0, FfaLife.Enc var1) {
      if (ticks - var1.born >= 120L) {
         for (List var3 : List.of(var1.a, var1.b)) {
            Iterator var4 = var3.iterator();

            while (var4.hasNext()) {
               String var5 = (String)var4.next();
               class_3222 var6 = var0.method_3760().method_14566(var5);
               if (var6 == null || !var6.method_5805() || var6.method_29504()) {
                  Bots.despawn(var0, var5);
                  var4.remove();
               }
            }
         }
      }
   }

   private static void cleanup(MinecraftServer var0) {
      ArrayList<class_3222> var1 = new ArrayList<>();

      for (class_3222 var3 : var0.method_3760().method_14571()) {
         if (Allies.real(var0, var3)) {
            var1.add(var3);
         }
      }

      Iterator var12 = ENCS.iterator();

      while (var12.hasNext()) {
         FfaLife.Enc var13 = (FfaLife.Enc)var12.next();
         boolean var4 = false;
         boolean close = false;

         for (String var6 : var13.all()) {
            class_3222 var7 = var0.method_3760().method_14566(var6);
            if (var7 != null) {
               for (class_3222 var9 : var1) {
                  if (var9.method_51469() == var7.method_51469() && var9.method_5858(var7) < 28900.0) {
                     var4 = true;
                     if (var9.method_5858(var7) < 3600.0) close = true;
                  }
               }
            }
         }

         long var14 = ticks - var13.born;

         long var15 = switch (var13.type) {
            case PATROL -> 7200L;
            case RESIDENT -> 36000L;
            case BEGGAR -> 3600L;
            default -> 6000L;
         };
         if (var13.epic) {
            var15 = 144000L;
         }

         if (var14 >= 200L || var13.over) {
            boolean var16 = var13.all().isEmpty() && var13.reserveA <= 0 && var13.reserveB <= 0
               || !var4
               || var14 > var15 && !close   // never time out a scene a player is standing in
               || var14 > var15 * 3
               || var13.over && ticks - var13.overAt > 900L;
            if (var16) {
               UnstableSmp.LOG
                  .info(
                     "[FFA] {} over: bots={} anyoneNear={} age={}s over={}", new Object[]{var13.type.label, var13.all().size(), var4, var14 / 20L, var13.over}
                  );

               for (String var11 : var13.all()) {
                  Bots.despawn(var0, var11);
               }

               if (var13.home != null) {
                  HOMES_USED.remove(var13.home);
               }

               var12.remove();
            }
         }
      }
   }

   private static void ambience(MinecraftServer var0) {
      for (FfaLife.Enc var2 : ENCS) {
         if ((var2.type == FfaLife.Type.WAR || var2.type == FfaLife.Type.CIVIL || var2.type == FfaLife.Type.EPIC) && !var2.over && R.nextInt(3) == 0) {
            List var3 = R.nextBoolean() ? var2.a : var2.b;
            if (!var3.isEmpty()) {
               String[] var4 = new String[]{"for " + (var3 == var2.a ? var2.sideA : var2.sideB) + "!", "hold the line!", "charge!", "don't let them through!"};
               say(var0, (String)var3.get(R.nextInt(var3.size())), var4[R.nextInt(var4.length)], 70);
            }
         }
      }
   }

   static void clearAll(MinecraftServer var0) {
      Director.stopAll(var0);

      for (FfaLife.Enc var2 : ENCS) {
         for (String var4 : var2.all()) {
            Bots.despawn(var0, var4);
         }
      }

      ENCS.clear();
      HOMES_USED.clear();
   }

   static String title(String var0) {
      String var1 = TITLES.get(var0);
      if (var1 != null) {
         return var1;
      } else {
         int var2 = var0.indexOf(95);
         if (var2 > 0) {
            String var3 = var0.substring(0, var2).replaceAll("[0-9]", "");
            String var4 = var0.substring(var2 + 1).replaceAll("[0-9]", "");

            for (String[] var8 : KINGDOMS) {
               if (var8[1].equals(var4)) {
                  return var8[0] + " " + var3.toLowerCase(Locale.ROOT);
               }
            }
         }

         return var0;
      }
   }

   static String name(String var0) {
      String var1 = Names.next();
      if (TITLES.size() > 5000) {
         TITLES.clear();
      }

      TITLES.put(var1, Names.title(var0));
      return var1;
   }

   static boolean spawn(MinecraftServer var0, class_3218 var1, String var2, class_243 var3, String[] var4) {
      return spawn(var0, var1, var2, var3, inv(var0, var4));
   }

   static boolean spawn(MinecraftServer var0, class_3218 var1, String var2, class_243 var3, class_1799[] var4) {
      return var0.method_3760().method_14566(var2) != null ? false : Bots.spawn(var0, var2, var3, R.nextFloat() * 360.0F, var1, var4);
   }

   static String[] kingdom(String var0) {
      for (String[] var4 : KINGDOMS) {
         if (var4[0].equals(var0)) {
            return var4;
         }
      }

      return KINGDOMS[0];
   }

   static String tagOf(String var0) {
      for (String[] var4 : KINGDOMS) {
         if (var0 != null && var0.startsWith(var4[0])) {
            return var4[1];
         }
      }

      return "";
   }

   static String[] troop(String var0) {
      return switch (var0) {
         case "CLN" -> new String[]{"clownsoldier"};
         case "CC" -> new String[]{"Cindercrest_Soldier", "Cindercrest_Soldier_2", "Cindercrest_Soldier_3"};
         case "NUT", "FAR", "MON", "CAN", "WND" -> new String[]{"RoyalArmyCivil", "MerchantCityVanguard"};
         case "NUL" -> new String[]{"Null", "NullSoldier", "null_soldier", "NULL_Army"};
         case "LAW" -> new String[]{"Lawdia", "lawsoliderHQ", "CMLawDiamond", "law"};
         case "CAV" -> new String[]{"Cave_Chungy", "Cave_Chungy_2", "Cave_Chungy_3"};
         case "MST" -> new String[]{"ArachnidChungie", "Arachn1d_Chungies"};
         case "PIR" -> new String[]{"Normal_bandit", "SwightBanditSMP", "Bandit_NORMAL"};
         default -> new String[]{"Lawdia"};
      };
   }

   static class_1799[] real(MinecraftServer var0, String[] var1, String[] var2) {
      ArrayList var3 = new ArrayList();

      for (String var7 : var1) {
         try {
            if (VexBotBridge.kitExists(var0, var7)) {
               var3.add(var7);
            }
         } catch (Throwable var10) {
         }
      }

      while (!var3.isEmpty()) {
         String var11 = (String)var3.remove(R.nextInt(var3.size()));

         try {
            class_1799[] var12 = VexBotBridge.loadKit(var0, var11);
            if (var12 != null) {
               for (int var13 = 0; var13 < var12.length; var13++) {
                  if (var12[var13] == null) {
                     var12[var13] = class_1799.field_8037;
                  }
               }

               return var12;
            }
         } catch (Throwable var9) {
         }
      }

      return inv(var0, var2);
   }

   static class_1799[] inv(MinecraftServer var0, String[] var1) {
      class_1799[] var2 = new class_1799[41];
      int var3 = 0;

      for (String var7 : var1) {
         String var9 = var7;
         int var8;
         if (var7.startsWith("offhand:")) {
            var9 = var7.substring(8);
            var8 = 40;
         } else {
            String var10 = var7.split("[\\[ ]", 2)[0];
            if (var10.endsWith("_helmet")) {
               var8 = 39;
            } else if (var10.endsWith("_chestplate")) {
               var8 = 38;
            } else if (var10.endsWith("_leggings")) {
               var8 = 37;
            } else if (var10.endsWith("_boots")) {
               var8 = 36;
            } else {
               if (var3 > 35) {
                  continue;
               }

               var8 = var3++;
            }
         }

         if (var2[var8] != null && !var2[var8].method_7960() && var8 >= 36) {
            if (var3 > 35) {
               continue;
            }

            var8 = var3++;
         }

         class_1799 var12 = Kits.item(var0, var9);
         if (var12 != null) {
            var2[var8] = var12;
         }
      }

      for (int var11 = 0; var11 < var2.length; var11++) {
         if (var2[var11] == null) {
            var2[var11] = class_1799.field_8037;
         }
      }

      return var2;
   }

   static String[] soldier(String var0) {
      String var1 = var0.equals("netherite")
         ? "minecraft:netherite_sword[enchantments={sharpness:5,unbreaking:3}]"
         : (
            var0.equals("diamond")
               ? "minecraft:diamond_sword[enchantments={sharpness:2}]"
               : (var0.equals("leather") ? "minecraft:stone_sword" : "minecraft:iron_sword[enchantments={sharpness:1}]")
         );
      String var2 = var0.equals("gold") ? "golden" : var0;
      return new String[]{
         "minecraft:" + var2 + "_helmet",
         "minecraft:" + var2 + "_chestplate",
         "minecraft:" + var2 + "_leggings",
         "minecraft:" + var2 + "_boots",
         var1,
         "minecraft:golden_apple 3",
         "minecraft:cooked_beef 16",
         "offhand:minecraft:shield"
      };
   }

   private static String[] assassin() {
      return new String[]{
         "minecraft:leather_helmet[dyed_color=1315860]",
         "minecraft:leather_chestplate[dyed_color=1315860]",
         "minecraft:leather_leggings[dyed_color=1315860]",
         "minecraft:leather_boots[dyed_color=1315860]",
         "minecraft:netherite_sword[enchantments={sharpness:5}]",
         "minecraft:ender_pearl 4",
         "minecraft:golden_apple 4"
      };
   }

   private static String[] beggar() {
      return new String[]{"minecraft:leather_chestplate[dyed_color=8606770]", "minecraft:wooden_sword", "minecraft:bread 1"};
   }

   private static String[] residentKit() {
      return new String[]{"minecraft:iron_chestplate", "minecraft:leather_boots", "minecraft:stone_sword", "minecraft:wheat 12", "minecraft:bread 8"};
   }

   private static class_243 spot(class_3218 var0, class_3222 var1, int var2, int var3) {
      for (int var4 = 0; var4 < 12; var4++) {
         double var5 = R.nextDouble() * Math.PI * 2.0;
         double var7 = var2 + R.nextDouble() * (var3 - var2);
         double var9 = var1.method_23317() + Math.cos(var5) * var7;
         double var11 = var1.method_23321() + Math.sin(var5) * var7;
         if (!Protect.protectedAt(var0, var9, var11)) {
            class_243 var13 = ground(var0, var9, var11);
            if (var13 != null && Math.abs(var13.field_1351 - var1.method_23318()) < 30.0) {
               return var13;
            }
         }
      }

      return null;
   }

   private static class_243 field(class_3218 var0, class_3222 var1) {
      for (int var2 = 0; var2 < 5; var2++) {
         int var3 = 40 + var2 * 25;

         for (int var4 = 0; var4 < 16; var4++) {
            double var5 = R.nextDouble() * Math.PI * 2.0;
            double var7 = var3 + R.nextDouble() * 25.0;
            double var9 = var1.method_23317() + Math.cos(var5) * var7;
            double var11 = var1.method_23321() + Math.sin(var5) * var7;
            class_243 var13 = ground(var0, var9, var11);
            if (var13 != null && !(Math.abs(var13.field_1351 - var1.method_23318()) > 40.0) && open(var0, var13)) {
               return var13;
            }
         }
      }

      return null;
   }

   private static boolean open(class_3218 var0, class_243 var1) {
      for (int var2 = 0; var2 < 16; var2++) {
         double var3 = (Math.PI * 2) * var2 / 16.0;

         for (byte var5 = 20; var5 <= 32; var5 += 6) {
            int var6 = (int)Math.floor(var1.field_1352 + Math.cos(var3) * var5);
            int var7 = (int)Math.floor(var1.field_1350 + Math.sin(var3) * var5);
            if (var0.method_8393(var6 >> 4, var7 >> 4)) {
               int var8 = var0.method_8624(class_2903.field_13203, var6, var7);
               if (!var0.method_8320(new class_2338(var6, var8 - 1, var7)).method_26227().method_15769()) {
                  return false;
               }
            }
         }
      }

      for (byte var9 = -18; var9 <= 18; var9 += 9) {
         for (byte var10 = -18; var10 <= 18; var10 += 9) {
            if (Protect.protectedAt(var0, var1.field_1352 + var9, var1.field_1350 + var10)) {
               return false;
            }

            class_243 var4 = ground(var0, var1.field_1352 + var9, var1.field_1350 + var10);
            if (var4 == null || Math.abs(var4.field_1351 - var1.field_1351) > 3.0) {
               return false;
            }

            class_2680 var11 = var0.method_8320(class_2338.method_49638(var4).method_10074());
            if (!natural(var11)) {
               return false;
            }
         }
      }

      return true;
   }

   private static boolean natural(class_2680 var0) {
      return var0.method_26164(class_3481.field_29822)
         || var0.method_26164(class_3481.field_25739)
         || var0.method_26164(class_3481.field_15466)
         || var0.method_27852(class_2246.field_10102)
         || var0.method_27852(class_2246.field_10255)
         || var0.method_27852(class_2246.field_10477)
         || var0.method_27852(class_2246.field_10491);
   }

   static class_243 ground(class_3218 var0, double var1, double var3) {
      int var5 = (int)Math.floor(var1);
      int var6 = (int)Math.floor(var3);
      if (!var0.method_8393(var5 >> 4, var6 >> 4)) {
         return null;
      } else {
         int var7 = var0.method_8624(class_2903.field_13203, var5, var6);
         class_2680 var8 = var0.method_8320(new class_2338(var5, var7 - 1, var6));
         return var8.method_26227().method_15769()
               && var7 > var0.method_31607() + 1
               && !var8.method_26164(class_3481.field_15475)
               && !var8.method_26164(class_3481.field_15503)
            ? new class_243(var5 + 0.5, var7, var6 + 0.5)
            : null;
      }
   }

   static class_3222 nearestReal(MinecraftServer var0, class_243 var1, double var2) {
      class_3222 var4 = null;
      double var5 = var2 * var2;

      for (class_3222 var8 : reals(var0)) {
         double var9 = var8.method_5707(var1);
         if (var9 < var5) {
            var5 = var9;
            var4 = var8;
         }
      }

      return var4;
   }

   static void tellNear(MinecraftServer var0, class_243 var1, double var2, class_2561 var4) {
      for (class_3222 var6 : watchers(var0)) {
         if (var6.method_5707(var1) < var2 * var2) {
            var6.method_64398(var4);
         }
      }
   }

   static void say(MinecraftServer var0, String var1, String var2, int var3) {
      Long var4 = LAST_SAID.get(var1);
      if (var4 == null || ticks - var4 >= 200L) {
         LAST_SAID.put(var1, ticks);
         class_3222 var5 = var0.method_3760().method_14566(var1);
         if (var5 != null) {
            for (class_3222 var7 : watchers(var0)) {
               if (var7.method_51469() == var5.method_51469() && var7.method_5858(var5) < (double)var3 * var3) {
                  var7.method_64398(Txt.text("<" + title(var1) + "> ", class_124.field_1068).method_10852(Txt.text(var2, class_124.field_1068)));
               }
            }
         }
      }
   }

   static void walk(MinecraftServer var0, String var1, class_243 var2) {
      class_3222 var3 = var0.method_3760().method_14566(var1);
      if (var3 != null) {
         try {
            VexBotBridge.walkTo(var1, var2, var3.method_51469().method_27983().method_29177().toString());
         } catch (Throwable var5) {
         }
      }
   }

   static void cmd(MinecraftServer var0, String var1) {
      try {
         var0.method_3734().method_44252(var0.method_3739().method_9217(), var1);
      } catch (Throwable var3) {
      }
   }

   static final class Enc {
      final FfaLife.Type type;
      final List<String> a = new ArrayList<>();
      final List<String> b = new ArrayList<>();
      final String sideA;
      final String sideB;
      final class_243 center;
      final long born;
      String target;
      double angle;
      boolean over;
      long overAt;
      class_2338 home;
      boolean epic;
      int reserveA;
      int reserveB;
      final Set<String> joinA = new HashSet<>();
      final Set<String> joinB = new HashSet<>();

      Enc(FfaLife.Type var1, String var2, String var3, class_243 var4, long var5) {
         this.type = var1;
         this.sideA = var2;
         this.sideB = var3;
         this.center = var4;
         this.born = var5;
      }

      List<String> all() {
         ArrayList var1 = new ArrayList<>(this.a);
         var1.addAll(this.b);
         return var1;
      }
   }

   static enum Type {
      WAR("Kingdom war"),
      CIVIL("Civil war"),
      PATROL("Army patrol"),
      DUEL("Pro fight"),
      HUNT("Pro hunter"),
      ASSASSIN("Assassin"),
      BANDITS("Bandits"),
      RESIDENT("Resident"),
      BEGGAR("Poor player"),
      ENVOY("Envoy"),
      EPIC("Great war");

      final String label;

      private Type(String nullxx) {
         this.label = nullxx;
      }
   }
}
