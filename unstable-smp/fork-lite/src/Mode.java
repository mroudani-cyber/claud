package dev.unstablesmp;

import java.io.IOException;
import java.nio.file.FileVisitResult;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.SimpleFileVisitor;
import java.nio.file.StandardCopyOption;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.stream.Stream;
import net.minecraft.class_124;
import net.minecraft.server.MinecraftServer;

final class Mode {
   static final String FILE = "unstablesmp-mode.txt";
   private static Mode.Kind current = Mode.Kind.SMP;
   private static String levelName = "world";
   private static long resetDueAt = -1L;
   private static boolean resetWarned;

   private Mode() {
   }

   static Mode.Kind current() {
      return current;
   }

   // The scripted story is gone in every world: Kingdoms worlds run as an open FFA too.
   static boolean story() {
      return false;
   }

   static boolean smp() {
      return true;
   }

   static String level() {
      return levelName;
   }

   static Path root() {
      return Path.of("").toAbsolutePath();
   }

   static String readLevelName() {
      try {
         for (String var1 : Files.readAllLines(root().resolve("server.properties"))) {
            if (var1.startsWith("level-name=")) {
               String var2 = var1.substring("level-name=".length()).trim();
               return var2.isEmpty() ? "world" : var2;
            }
         }
      } catch (Exception var3) {
      }

      return "world";
   }

   static boolean writeLevelName(String var0) {
      Path var1 = root().resolve("server.properties");

      try {
         ArrayList var2 = new ArrayList();
         boolean var3 = false;

         for (String var5 : Files.readAllLines(var1)) {
            if (var5.startsWith("level-name=")) {
               var2.add("level-name=" + var0);
               var3 = true;
            } else {
               var2.add(var5);
            }
         }

         if (!var3) {
            var2.add("level-name=" + var0);
         }

         Files.write(var1, var2);
         return true;
      } catch (Exception var6) {
         UnstableSmp.LOG.error("Could not write server.properties", var6);
         return false;
      }
   }

   static List<String> worlds() {
      ArrayList<String> var0 = new ArrayList<>();

      try (Stream<Path> var1 = Files.list(root())) {
         var1.filter(var0x -> Files.isDirectory(var0x) && Files.exists(var0x.resolve("level.dat")) && !var0x.getFileName().toString().endsWith("-original"))
            .forEach(var1x -> var0.add(var1x.getFileName().toString()));
      } catch (Exception var6) {
      }

      var0.sort(String.CASE_INSENSITIVE_ORDER);
      return var0;
   }

   static Mode.Kind modeOf(String var0) {
      Path var1 = root().resolve(var0);

      try {
         Path var2 = var1.resolve("unstablesmp-mode.txt");
         if (Files.exists(var2)) {
            Mode.Kind k = Mode.Kind.valueOf(Files.readString(var2).trim().toUpperCase(Locale.ROOT));
            return k == Mode.Kind.STORY ? Mode.Kind.SMP : k;
         }
      } catch (Exception var3) {
      }

      return !Files.exists(var1.resolve("unstablekingdoms.flag")) && !var0.toLowerCase(Locale.ROOT).contains("kingdom") ? Mode.Kind.SMP : Mode.Kind.KINGDOMS;
   }

   static boolean setMode(String var0, Mode.Kind var1) {
      if (var1 == Mode.Kind.STORY) {
         var1 = Mode.Kind.SMP;
      }

      Path var2 = root().resolve(var0);

      try {
         Files.writeString(var2.resolve("unstablesmp-mode.txt"), var1.name().toLowerCase(Locale.ROOT) + "\n");
         Path var3 = var2.resolve("unstablekingdoms.flag");
         Path var4 = var2.resolve("unstablekingdoms.flag.off");
         if (var1 == Mode.Kind.KINGDOMS) {
            if (Files.exists(var4)) {
               Files.move(var4, var3, StandardCopyOption.REPLACE_EXISTING);
            } else if (!Files.exists(var3)) {
               Files.writeString(var3, "This world is an Unstable Kingdoms world.\n");
            }
         } else if (Files.exists(var3)) {
            Files.move(var3, var4, StandardCopyOption.REPLACE_EXISTING);
         }

         return true;
      } catch (Exception var5) {
         UnstableSmp.LOG.error("Could not set the mode of {}", var0, var5);
         return false;
      }
   }

   static void early() {
      levelName = readLevelName();
      current = modeOf(levelName);
      // the story mod reads this: anything but SMP switches its chapters, titles and missions back on
      System.setProperty("unstablesmp.mode", "SMP");
      if (current == Mode.Kind.SMP) {
         Path var0 = Path.of(levelName);
         boolean var1 = !Files.exists(var0.resolve("level.dat"));
         boolean var2 = Files.exists(var0.resolve("unstablekingdoms.flag"));
         if (!var1 && !var2) {
            System.clearProperty("uk.force");
         } else {
            System.setProperty("uk.force", "1");
         }
      } else {
         System.setProperty("uk.force", "1");
      }

      UnstableSmp.LOG.info("Unstable SMP: world '{}' runs as {}", levelName, current);
      if (current == Mode.Kind.SMP) {
         keepStoryOut();

         try {
            resetIfDue();
         } catch (Throwable var3) {
            UnstableSmp.LOG.error("Map reset failed - the map was left as it is", var3);
         }
      }
   }

   static void keepStoryOut() {
      if (current == Mode.Kind.SMP) {
         System.setProperty("unstablekingdoms.active", "true");
      }
   }

   private static Path original() {
      return root().resolve(SmpConfig.get().mapResetWorld + "-original");
   }

   private static Path stamp() {
      return root().resolve("unstablesmp-map-reset.txt");
   }

   private static long lastReset() {
      try {
         return Long.parseLong(Files.readString(stamp()).trim());
      } catch (Exception var1) {
         return -1L;
      }
   }

   static long nextReset() {
      int var0 = SmpConfig.get().mapResetDays;
      long var1 = lastReset();
      return var0 > 0 && var1 >= 0L ? var1 + var0 * 86400000L : -1L;
   }

   private static void resetIfDue() throws IOException {
      SmpConfig var0 = SmpConfig.get();
      if (var0.mapResetDays > 0 && levelName.equals(var0.mapResetWorld)) {
         Path var1 = root().resolve(levelName);
         Path var2 = original();
         if (!Files.exists(var2)) {
            UnstableSmp.LOG
               .warn("Map reset: saving the original copy of '{}' to '{}' (first time only - this can take a few minutes)...", levelName, var2.getFileName());
            copy(var1, var2);
            Files.writeString(stamp(), String.valueOf(System.currentTimeMillis()));
            UnstableSmp.LOG.warn("Map reset: original saved. '{}' resets to it every {} days.", levelName, var0.mapResetDays);
         } else {
            long var3 = nextReset();
            if (var3 < 0L) {
               Files.writeString(stamp(), String.valueOf(System.currentTimeMillis()));
            } else if (System.currentTimeMillis() >= var3) {
               UnstableSmp.LOG.warn("Map reset: putting '{}' back to its original copy (this can take a few minutes)...", levelName);
               delete(var1);
               copy(var2, var1);
               Files.writeString(var1.resolve("unstablesmp-mode.txt"), "smp\n");
               Files.writeString(stamp(), String.valueOf(System.currentTimeMillis()));
               UnstableSmp.LOG.warn("Map reset: done.");
            }
         }
      }
   }

   private static void copy(final Path var0, final Path var1) throws IOException {
      Files.walkFileTree(var0, new SimpleFileVisitor<Path>() {
         public FileVisitResult preVisitDirectory(Path var1x, BasicFileAttributes var2) throws IOException {
            Files.createDirectories(var1.resolve(var0.relativize(var1x).toString()));
            return FileVisitResult.CONTINUE;
         }

         public FileVisitResult visitFile(Path var1x, BasicFileAttributes var2) throws IOException {
            if (!var1x.getFileName().toString().equals("session.lock")) {
               Files.copy(var1x, var1.resolve(var0.relativize(var1x).toString()), StandardCopyOption.REPLACE_EXISTING);
            }

            return FileVisitResult.CONTINUE;
         }
      });
   }

   private static void delete(Path var0) throws IOException {
      if (Files.exists(var0)) {
         Files.walkFileTree(var0, new SimpleFileVisitor<Path>() {
            public FileVisitResult visitFile(Path var1, BasicFileAttributes var2) throws IOException {
               Files.delete(var1);
               return FileVisitResult.CONTINUE;
            }

            public FileVisitResult postVisitDirectory(Path var1, IOException var2) throws IOException {
               Files.delete(var1);
               return FileVisitResult.CONTINUE;
            }
         });
      }
   }

   static void tick(MinecraftServer var0, long var1) {
      if (var1 % 20L == 0L && current == Mode.Kind.SMP) {
         keepStoryOut();
         if (levelName.equals(SmpConfig.get().mapResetWorld)) {
            long var3 = nextReset();
            if (var3 >= 0L) {
               long var5 = System.currentTimeMillis();
               if (resetDueAt < 0L && var5 >= var3 - 300000L) {
                  resetDueAt = Math.max(var3, var5 + 300000L);
                  resetWarned = false;
               }

               if (resetDueAt >= 0L) {
                  long var7 = resetDueAt - var5;
                  if (!resetWarned && var7 <= 300000L) {
                     resetWarned = true;
                     var0.method_3760()
                        .method_43514(
                           Txt.text("[Unstable SMP] The map resets in 5 minutes - everything goes back to how it started.", class_124.field_1065), false
                        );
                  }

                  if (var7 <= 60000L && var7 > 59000L) {
                     var0.method_3760().method_43514(Txt.text("[Unstable SMP] The map resets in 1 minute.", class_124.field_1061), false);
                  }

                  if (var7 <= 15000L) {
                     resetDueAt = Long.MAX_VALUE;
                     Restart.schedule(var0, "Map reset");
                  }
               }
            }
         }
      }
   }

   static enum Kind {
      STORY,
      KINGDOMS,
      SMP;
   }
}
