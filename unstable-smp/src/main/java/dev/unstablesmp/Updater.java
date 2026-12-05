package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.HexFormat;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.ZipFile;

/**
 * Auto-update from GitHub releases. Runs on servers and in players' games.
 *
 * Looks at the releases of {@link SmpConfig#updateRepo} for an asset named
 * UnstableSMP-x.y.z.jar newer than this one, downloads it, checks it (size,
 * SHA-256 when GitHub gives one, and that it really is this mod), and installs
 * it for the next start:
 *  - Linux/macOS: the jar is swapped right away (a running game keeps using the old copy).
 *  - Windows: a loaded jar can't be replaced, so the swap runs right after the game closes.
 */
final class Updater {
    static final String VERSION = "2.2.0";
    private static final Pattern ASSET = Pattern.compile("UnstableSMP-(\\d+(?:\\.\\d+)*)\\.jar");
    private static volatile String ready; // version downloaded and waiting for a restart
    private static volatile boolean running;

    private Updater() {}

    static String ready() {
        return ready;
    }

    /** Check in the background; never blocks the game. */
    /** True on a dedicated server (the client's main class isn't there). */
    private static volatile boolean isServer = !hasClass("net.minecraft.class_310");

    private static boolean hasClass(String n) {
        try {
            Class.forName(n, false, Updater.class.getClassLoader());
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    static void markServer() {
        isServer = true;
    }

    static void checkAsync() {
        if (!SmpConfig.get().autoUpdate || SmpConfig.get().updateRepo.isBlank() || running || ready != null) return;
        running = true;
        Thread t = new Thread(() -> {
            try {
                check();
            } catch (Throwable e) {
                UnstableSmp.LOG.warn("Update check failed: {}", e.toString());
            } finally {
                running = false;
            }
        }, "UnstableSMP-Updater");
        t.setDaemon(true);
        t.start();
    }

    private static int compare(String a, String b) {
        String[] x = a.split("\\."), y = b.split("\\.");
        for (int i = 0; i < Math.max(x.length, y.length); i++) {
            int p = i < x.length ? Integer.parseInt(x[i]) : 0, q = i < y.length ? Integer.parseInt(y[i]) : 0;
            if (p != q) return Integer.compare(p, q);
        }
        return 0;
    }

    private static Path ownJar() throws Exception {
        Path p = Path.of(Updater.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        return Files.isRegularFile(p) && p.getFileName().toString().endsWith(".jar") ? p : null;
    }

    /**
     * Check, download and install now (blocks - call off the server thread).
     * Returns the version installed (or already waiting), null when up to date.
     */
    static synchronized String checkNow() throws Exception {
        if (ready != null) return ready;
        check();
        return ready;
    }

    private static synchronized void check() throws Exception {
        if (ready != null) return;
        Path jar = ownJar();
        if (jar == null) throw new IllegalStateException("the mod isn't running from a jar in mods/");

        HttpClient http = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.NORMAL).connectTimeout(Duration.ofSeconds(15)).build();
        HttpRequest req = HttpRequest.newBuilder(URI.create("https://api.github.com/repos/" + SmpConfig.get().updateRepo + "/releases?per_page=30"))
            .header("Accept", "application/vnd.github+json").header("User-Agent", "UnstableSMP-Updater").timeout(Duration.ofSeconds(30)).build();
        HttpResponse<String> res = http.send(req, HttpResponse.BodyHandlers.ofString());
        if (res.statusCode() != 200) {
            throw new IllegalStateException("GitHub answered " + res.statusCode() + " for " + SmpConfig.get().updateRepo);
        }

        String bestVer = VERSION, url = null, sha = null;
        long size = -1;
        for (JsonElement r : JsonParser.parseString(res.body()).getAsJsonArray()) {
            JsonObject rel = r.getAsJsonObject();
            if (rel.get("draft").getAsBoolean() || (rel.get("prerelease").getAsBoolean() && !SmpConfig.get().updatePrereleases)) continue;
            JsonArray assets = rel.getAsJsonArray("assets");
            for (JsonElement a : assets) {
                JsonObject as = a.getAsJsonObject();
                Matcher m = ASSET.matcher(as.get("name").getAsString());
                if (!m.matches() || compare(m.group(1), bestVer) <= 0) continue;
                bestVer = m.group(1);
                url = as.get("browser_download_url").getAsString();
                size = as.get("size").getAsLong();
                JsonElement d = as.get("digest");
                sha = d != null && !d.isJsonNull() && d.getAsString().startsWith("sha256:") ? d.getAsString().substring(7) : null;
            }
        }
        if (url == null) {
            UnstableSmp.LOG.info("Unstable SMP {} is up to date", VERSION);
            return;
        }

        UnstableSmp.LOG.info("Downloading Unstable SMP {} (you have {})...", bestVer, VERSION);
        Path dir = jar.getParent().getParent().resolve("unstablesmp-update"); // outside mods/, so Fabric never loads it half-done
        Files.createDirectories(dir);
        Path part = dir.resolve("UnstableSMP-" + bestVer + ".jar.part");
        HttpRequest dl = HttpRequest.newBuilder(URI.create(url)).header("User-Agent", "UnstableSMP-Updater").timeout(Duration.ofMinutes(30)).build();
        HttpResponse<InputStream> body = http.send(dl, HttpResponse.BodyHandlers.ofInputStream());
        if (body.statusCode() != 200) throw new IllegalStateException("download answered " + body.statusCode());
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        try (InputStream in = body.body(); var out = Files.newOutputStream(part)) {
            byte[] buf = new byte[1 << 16];
            for (int n; (n = in.read(buf)) > 0; ) {
                md.update(buf, 0, n);
                out.write(buf, 0, n);
            }
        }
        if (size > 0 && Files.size(part) != size) throw new IllegalStateException("download incomplete");
        if (sha != null && !HexFormat.of().formatHex(md.digest()).equalsIgnoreCase(sha)) throw new IllegalStateException("checksum mismatch");
        try (ZipFile z = new ZipFile(part.toFile())) {
            var e = z.getEntry("fabric.mod.json");
            if (e == null || !new String(z.getInputStream(e).readAllBytes()).contains("\"unstablesmp\"")) {
                throw new IllegalStateException("downloaded file is not Unstable SMP");
            }
        }
        Path fresh = dir.resolve("UnstableSMP-" + bestVer + ".jar");
        Files.move(part, fresh, StandardCopyOption.REPLACE_EXISTING);
        install(jar, fresh);
        ready = bestVer;
        if (isServer) Extras.discord("Unstable SMP **" + bestVer + "** downloaded - it starts with the next server restart.");
        UnstableSmp.LOG.info("Unstable SMP {} installed - it is used from the next restart", bestVer);
    }

    private static void install(Path oldJar, Path fresh) throws Exception {
        Path target = oldJar.resolveSibling(fresh.getFileName());
        boolean windows = System.getProperty("os.name", "").toLowerCase(Locale.ROOT).contains("win");
        if (!windows) {
            // Unix lets us replace a jar that is open; this JVM keeps the old one.
            Files.move(fresh, target, StandardCopyOption.REPLACE_EXISTING);
            if (!target.equals(oldJar)) Files.deleteIfExists(oldJar);
            return;
        }
        // Windows: swap after the game exits (two copies in mods/ would stop Fabric from starting).
        String cmd = "ping -n 6 127.0.0.1 >nul & del /f /q \"" + oldJar + "\" & move /y \"" + fresh + "\" \"" + target + "\"";
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            try {
                new ProcessBuilder("cmd", "/c", cmd).start();
            } catch (Exception e) {
                UnstableSmp.LOG.warn("Could not schedule the update swap: {}", e.toString());
            }
        }));
    }
}
