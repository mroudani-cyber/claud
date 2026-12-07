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
import net.minecraft.class_124;
import net.minecraft.server.MinecraftServer;

/**
 * One server, several worlds. Each world folder says what it is in unstablesmp-mode.txt:
 *  - story    Unstable Story (the default)
 *  - kingdoms Unstable Kingdoms
 *  - smp      your own Unstable SMP map: no story and no Kingdoms in it - kits, cannons, wars and bots
 * The server plays the world named by level-name in server.properties; /smpadmin worlds switches it.
 * The SMP map can be put back to its original copy (folder "<world>-original") every few days.
 */
final class Mode {
    enum Kind { STORY, KINGDOMS, SMP }

    static final String FILE = "unstablesmp-mode.txt";
    private static Kind current = Kind.STORY;
    private static String levelName = "world";
    private static long resetDueAt = -1; // ms; -1 = no reset planned while running
    private static boolean resetWarned;

    private Mode() {}

    static Kind current() {
        return current;
    }

    /** The story runs in this world (not Kingdoms, not the SMP map). */
    static boolean story() {
        return current == Kind.STORY && !Journey.kingdomsWorld();
    }

    static boolean smp() {
        return current == Kind.SMP;
    }

    static String level() {
        return levelName;
    }

    // ------------------------------------------------------------------ worlds on disk

    static Path root() {
        return Path.of("").toAbsolutePath();
    }

    static String readLevelName() {
        try {
            for (String line : Files.readAllLines(root().resolve("server.properties"))) {
                if (line.startsWith("level-name=")) {
                    String v = line.substring("level-name=".length()).trim();
                    return v.isEmpty() ? "world" : v;
                }
            }
        } catch (Exception ignored) {
        }
        return "world";
    }

    static boolean writeLevelName(String name) {
        Path f = root().resolve("server.properties");
        try {
            List<String> out = new ArrayList<>();
            boolean found = false;
            for (String line : Files.readAllLines(f)) {
                if (line.startsWith("level-name=")) {
                    out.add("level-name=" + name);
                    found = true;
                } else out.add(line);
            }
            if (!found) out.add("level-name=" + name);
            Files.write(f, out);
            return true;
        } catch (Exception e) {
            UnstableSmp.LOG.error("Could not write server.properties", e);
            return false;
        }
    }

    /** World folders next to the server jar (they hold a level.dat), originals left out. */
    static List<String> worlds() {
        List<String> l = new ArrayList<>();
        try (var s = Files.list(root())) {
            s.filter(d -> Files.isDirectory(d) && Files.exists(d.resolve("level.dat")) && !d.getFileName().toString().endsWith("-original"))
                .forEach(d -> l.add(d.getFileName().toString()));
        } catch (Exception ignored) {
        }
        l.sort(String.CASE_INSENSITIVE_ORDER);
        return l;
    }

    static Kind modeOf(String world) {
        Path d = root().resolve(world);
        try {
            Path f = d.resolve(FILE);
            if (Files.exists(f)) return Kind.valueOf(Files.readString(f).trim().toUpperCase(Locale.ROOT));
        } catch (Exception ignored) {
        }
        if (Files.exists(d.resolve("unstablekingdoms.flag")) || world.toLowerCase(Locale.ROOT).contains("kingdom")) return Kind.KINGDOMS;
        return Kind.STORY;
    }

    static boolean setMode(String world, Kind k) {
        Path d = root().resolve(world);
        try {
            Files.writeString(d.resolve(FILE), k.name().toLowerCase(Locale.ROOT) + "\n");
            Path flag = d.resolve("unstablekingdoms.flag"), off = d.resolve("unstablekingdoms.flag.off");
            if (k == Kind.KINGDOMS) {
                if (Files.exists(off)) Files.move(off, flag, StandardCopyOption.REPLACE_EXISTING);
                else if (!Files.exists(flag)) Files.writeString(flag, "This world is an Unstable Kingdoms world.\n");
            } else if (Files.exists(flag)) {
                Files.move(flag, off, StandardCopyOption.REPLACE_EXISTING); // Kingdoms would switch itself on otherwise
            }
            return true;
        } catch (Exception e) {
            UnstableSmp.LOG.error("Could not set the mode of {}", world, e);
            return false;
        }
    }

    // ------------------------------------------------------------------ startup (before any world loads)

    /** Called from onInitialize: decide the mode and, for the SMP map, reset it if it's time. */
    static void early() {
        levelName = readLevelName();
        current = modeOf(levelName);
        UnstableSmp.LOG.info("Unstable SMP: world '{}' runs as {}", levelName, current);
        if (current == Kind.SMP) {
            keepStoryOut();
            try {
                resetIfDue();
            } catch (Throwable t) {
                UnstableSmp.LOG.error("Map reset failed - the map was left as it is", t);
            }
        }
    }

    /** UnstableStory turns itself off when this is set (it's how it stays out of Kingdoms worlds). */
    static void keepStoryOut() {
        if (current == Kind.SMP) System.setProperty("unstablekingdoms.active", "true");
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
        } catch (Exception e) {
            return -1;
        }
    }

    static long nextReset() {
        int days = SmpConfig.get().mapResetDays;
        long last = lastReset();
        return days <= 0 || last < 0 ? -1 : last + days * 86_400_000L;
    }

    private static void resetIfDue() throws IOException {
        SmpConfig c = SmpConfig.get();
        if (c.mapResetDays <= 0 || !levelName.equals(c.mapResetWorld)) return;
        Path world = root().resolve(levelName), orig = original();
        if (!Files.exists(orig)) {
            UnstableSmp.LOG.warn("Map reset: saving the original copy of '{}' to '{}' (first time only - this can take a few minutes)...", levelName, orig.getFileName());
            copy(world, orig);
            Files.writeString(stamp(), String.valueOf(System.currentTimeMillis()));
            UnstableSmp.LOG.warn("Map reset: original saved. '{}' resets to it every {} days.", levelName, c.mapResetDays);
            return;
        }
        long next = nextReset();
        if (next < 0) {
            Files.writeString(stamp(), String.valueOf(System.currentTimeMillis()));
            return;
        }
        if (System.currentTimeMillis() < next) return;
        UnstableSmp.LOG.warn("Map reset: putting '{}' back to its original copy (this can take a few minutes)...", levelName);
        delete(world);
        copy(orig, world);
        // the copy keeps its mode
        Files.writeString(world.resolve(FILE), "smp\n");
        Files.writeString(stamp(), String.valueOf(System.currentTimeMillis()));
        UnstableSmp.LOG.warn("Map reset: done.");
    }

    private static void copy(Path from, Path to) throws IOException {
        Files.walkFileTree(from, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult preVisitDirectory(Path dir, BasicFileAttributes a) throws IOException {
                Files.createDirectories(to.resolve(from.relativize(dir).toString()));
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult visitFile(Path file, BasicFileAttributes a) throws IOException {
                if (!file.getFileName().toString().equals("session.lock"))
                    Files.copy(file, to.resolve(from.relativize(file).toString()), StandardCopyOption.REPLACE_EXISTING);
                return FileVisitResult.CONTINUE;
            }
        });
    }

    private static void delete(Path dir) throws IOException {
        if (!Files.exists(dir)) return;
        Files.walkFileTree(dir, new SimpleFileVisitor<>() {
            @Override
            public FileVisitResult visitFile(Path file, BasicFileAttributes a) throws IOException {
                Files.delete(file);
                return FileVisitResult.CONTINUE;
            }

            @Override
            public FileVisitResult postVisitDirectory(Path d, IOException e) throws IOException {
                Files.delete(d);
                return FileVisitResult.CONTINUE;
            }
        });
    }

    // ------------------------------------------------------------------ while running

    /** Every second: keep the story out, and restart for the map reset when it's due (5 minutes' warning). */
    static void tick(MinecraftServer server, long ticks) {
        if (ticks % 20 != 0 || current != Kind.SMP) return;
        keepStoryOut();
        if (!levelName.equals(SmpConfig.get().mapResetWorld)) return;
        long next = nextReset();
        if (next < 0) return;
        long now = System.currentTimeMillis();
        if (resetDueAt < 0 && now >= next - 5 * 60_000L) {
            resetDueAt = Math.max(next, now + 5 * 60_000L);
            resetWarned = false;
        }
        if (resetDueAt < 0) return;
        long left = resetDueAt - now;
        if (!resetWarned && left <= 5 * 60_000L) {
            resetWarned = true;
            server.method_3760().method_43514(Txt.text("[Unstable SMP] The map resets in 5 minutes - everything goes back to how it started.", class_124.field_1065), false);
        }
        if (left <= 60_000L && left > 59_000L)
            server.method_3760().method_43514(Txt.text("[Unstable SMP] The map resets in 1 minute.", class_124.field_1061), false);
        if (left <= 15_000L) {
            resetDueAt = Long.MAX_VALUE; // once
            Restart.schedule(server, "Map reset");
        }
    }
}
