package dev.unstablesmp;

import com.google.gson.JsonObject;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.unstablefarlands.story.Party;
import java.lang.reflect.Method;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Stream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2186;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/**
 * Gameplay extras around the stories (none of them touch the story itself):
 *  - /pc and /ac   party chat and ally chat
 *  - rejoin        a party member who logs back in mid-mission is put back next to
 *                  the party with their kit (the story's own catch-up)
 *  - Discord       optional webhook: story finished, updates
 *  - backups       story/party/ally data zipped on every start and daily
 *  - /smpadmin     reload, backup, update, mark story finished
 */
final class Extras {
    private static final Set<UUID> ONLINE = new HashSet<>();
    private static final Map<UUID, Long> CATCH_UP = new HashMap<>();
    private static long ticks;
    private static Method catchUp;

    private Extras() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("pc").then(class_2170.method_9244("message", StringArgumentType.greedyString())
            .executes(c -> partyChat(c.getSource().method_9207(), StringArgumentType.getString(c, "message")))));
        d.register(class_2170.method_9247("ac").then(class_2170.method_9244("message", StringArgumentType.greedyString())
            .executes(c -> allyChat(c.getSource().method_9207(), StringArgumentType.getString(c, "message")))));

        d.register(class_2170.method_9247("smpadmin").requires(class_2170.method_71774(class_2170.field_31839))
            .executes(c -> AdminMenu.open(c.getSource().method_9207()))
            .then(Builder.adminNode())
            .then(class_2170.method_9247("reload").executes(c -> {
                SmpConfig.load();
                if (!Journey.kingdomsWorld()) Army.apply();
                Shared.reload(true);
                c.getSource().method_9226(() -> class_2561.method_43470("Unstable SMP config reloaded."), true);
                return 1;
            }))
            .then(class_2170.method_9247("backup").executes(c -> {
                Path z = backup(c.getSource().method_9211(), "manual");
                c.getSource().method_9226(() -> class_2561.method_43470(z != null ? "Backup saved: " + z.getFileName() : "Backup failed - see the log."), true);
                return z != null ? 1 : 0;
            }))
            .then(class_2170.method_9247("update").executes(c -> {
                Updater.checkAsync();
                c.getSource().method_9226(() -> class_2561.method_43470("Checking for updates - see the log. Installed: "
                    + (Updater.ready() != null ? Updater.ready() + " (applies on restart)" : "none yet")), true);
                return 1;
            }))
            .then(class_2170.method_9247("character").then(class_2170.method_9244("player", class_2186.method_9305())
                .then(class_2170.method_9244("character", StringArgumentType.word())
                    .suggests((c, b) -> {
                        b.suggest("none");
                        for (dev.unstablefarlands.characters.StoryCharacter ch : dev.unstablefarlands.characters.StoryCharacter.values()) b.suggest(ch.id());
                        return b.buildFuture();
                    })
                    .executes(c -> {
                        class_3222 t = class_2186.method_9315(c, "player");
                        String n = StringArgumentType.getString(c, "character");
                        dev.unstablefarlands.characters.StoryCharacter ch = n.equalsIgnoreCase("none") ? null : dev.unstablefarlands.characters.StoryCharacter.byId(n);
                        if (ch == null && !n.equalsIgnoreCase("none")) {
                            c.getSource().method_9213(class_2561.method_43470("No story character called " + n + "."));
                            return 0;
                        }
                        CharacterMenu.set(t, ch);
                        c.getSource().method_9226(() -> class_2561.method_43470(t.method_7334().name() + " now plays " + (ch == null ? "the mission's own character" : ch.displayName) + "."), true);
                        return 1;
                    }))))
            .then(class_2170.method_9247("look").then(class_2170.method_9244("player", class_2186.method_9305())
                .then(class_2170.method_9244("name", StringArgumentType.word()).executes(c -> {
                    class_3222 t = class_2186.method_9315(c, "player");
                    String n = StringArgumentType.getString(c, "name");
                    boolean off = n.equalsIgnoreCase("off");
                    if (!off && !n.matches("[A-Za-z0-9_]{1,16}")) {
                        c.getSource().method_9213(class_2561.method_43470("Use a Minecraft account name (letters, numbers, _; up to 16)."));
                        return 0;
                    }
                    Disguise.setOverride(t.method_5667(), off ? null : n);
                    if (!off) Skins.fetch(n);
                    c.getSource().method_9226(() -> class_2561.method_43470(off ? t.method_7334().name() + " looks like their character again (automatic)."
                        : t.method_7334().name() + " now looks like " + n + " (name and skin) to everyone else."), true);
                    return 1;
                }))))
            .then(class_2170.method_9247("finished").then(class_2170.method_9244("player", class_2186.method_9305())
                .then(class_2170.method_9244("value", BoolArgumentType.bool()).executes(c -> {
                    class_3222 t = class_2186.method_9315(c, "player");
                    boolean v = BoolArgumentType.getBool(c, "value");
                    if (v) Shared.markFinished(t.method_5667());
                    else Shared.unmarkFinished(t.method_5667());
                    c.getSource().method_9226(() -> class_2561.method_43470(t.method_7334().name() + (v ? " now counts as having finished the story." : " no longer counts as having finished the story.")), true);
                    return 1;
                })))));
    }

    // ------------------------------------------------------------- chat

    private static int partyChat(class_3222 p, String msg) {
        if (Journey.kingdomsWorld() || !Party.inParty(p)) {
            Txt.tell(p, "You're not in a story party. Ally chat: /ac <message>", class_124.field_1080);
            return 0;
        }
        var line = Txt.text("[Party] ", class_124.field_1060).method_10852(Txt.text(p.method_7334().name() + ": ", class_124.field_1068))
            .method_10852(Txt.text(msg, class_124.field_1068));
        for (class_3222 m : Party.online(p)) if (Allies.real(p.method_51469().method_8503(), m)) m.method_64398(line);
        UnstableSmp.LOG.info("[Party chat] {}: {}", p.method_7334().name(), msg);
        return 1;
    }

    private static int allyChat(class_3222 p, String msg) {
        MinecraftServer server = p.method_51469().method_8503();
        var line = Txt.text("[Allies] ", class_124.field_1075).method_10852(Txt.text(p.method_7334().name() + ": ", class_124.field_1068))
            .method_10852(Txt.text(msg, class_124.field_1068));
        int n = 0;
        p.method_64398(line);
        for (UUID id : Shared.allies(p.method_5667())) {
            class_3222 a = server.method_3760().method_14602(id);
            if (a != null) {
                a.method_64398(line);
                n++;
            }
        }
        if (n == 0) Txt.tell(p, "None of your allies are online on this server.", class_124.field_1080);
        UnstableSmp.LOG.info("[Ally chat] {}: {}", p.method_7334().name(), msg);
        return 1;
    }

    // ----------------------------------------------------------- rejoin

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 20 != 0) return;
        boolean story = !Journey.kingdomsWorld();
        Set<UUID> now = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            now.add(id);
            if (story && !ONLINE.contains(id)) CATCH_UP.put(id, ticks + 80); // after party restore has run
            Long at = CATCH_UP.get(id);
            if (at != null && ticks >= at) {
                CATCH_UP.remove(id);
                if (story && Party.inParty(p) && !Party.isLeader(p)) rejoin(p);
            }
        }
        ONLINE.clear();
        ONLINE.addAll(now);
        CATCH_UP.keySet().retainAll(now);
        if (ticks % (20L * 60 * 60 * 24) == 0) backup(server, "daily");
    }

    /** UnstableStory's own catch-up: teleport to the leader + kit, only if their mission is running. */
    private static void rejoin(class_3222 p) {
        try {
            if (catchUp == null) {
                catchUp = Party.class.getDeclaredMethod("catchUp", class_3222.class);
                catchUp.setAccessible(true);
            }
            catchUp.invoke(null, p);
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Rejoin catch-up failed for {}: {}", p.method_7334().name(), t.toString());
        }
    }

    // ---------------------------------------------------------- discord

    private static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();

    /** Post to the Discord webhook in config, if any. Never blocks the game. */
    static void discord(String text) {
        String url = SmpConfig.get().discordWebhook;
        if (url == null || url.isBlank()) return;
        JsonObject o = new JsonObject();
        o.addProperty("content", text);
        o.addProperty("username", "Unstable SMP");
        HttpRequest req = HttpRequest.newBuilder(URI.create(url)).header("Content-Type", "application/json")
            .timeout(Duration.ofSeconds(15)).POST(HttpRequest.BodyPublishers.ofString(o.toString())).build();
        HTTP.sendAsync(req, HttpResponse.BodyHandlers.discarding()).exceptionally(e -> {
            UnstableSmp.LOG.warn("Discord webhook failed: {}", e.toString());
            return null;
        });
    }

    // ---------------------------------------------------------- backups

    /** Zip the stories' save data and Unstable SMP's files into world/unstablesmp-backups/. */
    static Path backup(MinecraftServer server, String why) {
        try {
            Path world = server.method_27050(class_5218.field_24188);
            List<Path> files = new ArrayList<>();
            Path data = world.resolve("data");
            if (Files.isDirectory(data)) {
                try (Stream<Path> s = Files.list(data)) {
                    s.filter(f -> f.getFileName().toString().startsWith("unstable")).forEach(files::add);
                }
            }
            try (Stream<Path> s = Files.list(world)) {
                s.filter(f -> f.getFileName().toString().startsWith("unstablesmp-") && f.getFileName().toString().endsWith(".json")).forEach(files::add);
            }
            Path shared = Path.of(SmpConfig.get().sharedDataDir.isBlank() ? world.toString() : SmpConfig.get().sharedDataDir, "unstablesmp-shared.json");
            if (Files.exists(shared) && !files.contains(shared)) files.add(shared);
            if (files.isEmpty()) return null;

            Path dir = world.resolve("unstablesmp-backups");
            Files.createDirectories(dir);
            Path zip = dir.resolve(LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyy-MM-dd_HH-mm-ss")) + "_" + why + ".zip");
            try (ZipOutputStream out = new ZipOutputStream(Files.newOutputStream(zip))) {
                for (Path f : files) {
                    out.putNextEntry(new ZipEntry(world.relativize(f.toAbsolutePath()).toString().startsWith("..") ? f.getFileName().toString() : world.relativize(f).toString()));
                    out.write(Files.readAllBytes(f));
                    out.closeEntry();
                }
            }
            // Keep the newest N.
            try (Stream<Path> s = Files.list(dir)) {
                List<Path> all = s.filter(f -> f.toString().endsWith(".zip")).sorted(Comparator.comparing(Path::getFileName).reversed()).toList();
                for (int i = Math.max(1, SmpConfig.get().backupsToKeep); i < all.size(); i++) Files.deleteIfExists(all.get(i));
            }
            UnstableSmp.LOG.info("Backup saved: {}", zip.getFileName());
            return zip;
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Backup failed: {}", e.toString());
            return null;
        }
    }
}
