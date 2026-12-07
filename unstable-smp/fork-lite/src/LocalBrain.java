package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.File;
import java.io.InputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.Locale;
import java.util.stream.Stream;

/**
 * A real chat model that ships with the server, so bots never fall back to canned lines just
 * because nobody set up an AI. On first start it downloads llama.cpp's llama-server and a small
 * instruct model (Qwen2.5 0.5B, about 400 MB on disk, about 600 MB of RAM outside the Java heap),
 * runs it on 127.0.0.1 only, and Local talks to it like any OpenAI-style endpoint.
 *
 * It only starts when no other model is configured (localModelUrl "auto" or blank). If you set
 * localModelUrl "groq" (or any URL) it stays off and costs nothing.
 *
 * config/unstablesmp.json: localModelBundled, localModelBundledUrl, localModelBundledPort,
 * localModelThreads.
 */
final class LocalBrain {
    private static volatile Process proc;
    private static volatile boolean ready;
    private static volatile boolean stopping;
    static volatile String status = "off";
    private static Thread thread;

    private LocalBrain() {
    }

    static boolean ready() {
        return ready;
    }

    static String url() {
        return "http://127.0.0.1:" + SmpConfig.get().localModelBundledPort + "/v1";
    }

    static boolean wanted() {
        SmpConfig c = SmpConfig.get();
        String u = c.localModelUrl == null ? "" : c.localModelUrl.trim();
        return c.localModelBundled && (u.isEmpty() || u.equalsIgnoreCase("auto"));
    }

    static synchronized void start() {
        if (thread != null || !wanted()) return;
        stopping = false;
        thread = new Thread(LocalBrain::loop, "UnstableSMP-LocalBrain");
        thread.setDaemon(true);
        thread.start();
        Runtime.getRuntime().addShutdownHook(new Thread(LocalBrain::stop, "UnstableSMP-LocalBrain-stop"));
    }

    static void stop() {
        stopping = true;
        ready = false;
        Process p = proc;
        if (p != null) p.destroy();
    }

    private static void loop() {
        int fails = 0;
        while (!stopping) {
            try {
                Path dir = Path.of("config", "unstablesmp", "llm").toAbsolutePath();
                Files.createDirectories(dir);
                Path exe = server(dir);
                Path model = model(dir);
                int threads = Math.max(1, Math.min(8, SmpConfig.get().localModelThreads));
                status = "starting";
                ProcessBuilder pb = new ProcessBuilder(exe.toString(), "-m", model.toString(),
                    "--host", "127.0.0.1", "--port", String.valueOf(SmpConfig.get().localModelBundledPort),
                    "-c", "2048", "-t", String.valueOf(threads), "-np", "1")
                    .directory(exe.getParent().toFile())
                    .redirectErrorStream(true)
                    .redirectOutput(ProcessBuilder.Redirect.to(dir.resolve("llama-server.log").toFile()));
                String lib = exe.getParent().toString();
                String old = System.getenv("LD_LIBRARY_PATH");
                pb.environment().put("LD_LIBRARY_PATH", old == null || old.isEmpty() ? lib : lib + File.pathSeparator + old);
                Process p = pb.start();
                proc = p;
                long t0 = System.currentTimeMillis();
                while (p.isAlive() && !stopping && !ready) {
                    if (ping()) {
                        ready = true;
                        status = "ready (" + model.getFileName() + ", " + threads + " threads)";
                        UnstableSmp.LOG.info("[LocalBrain] bundled chat model ready - bots now think and talk with it");
                        fails = 0;
                        Local.reprobe();
                        break;
                    }
                    if (System.currentTimeMillis() - t0 > 180_000L) break;
                    Thread.sleep(2000L);
                }
                p.waitFor();
                ready = false;
                if (stopping) return;
                String tail = tail(dir.resolve("llama-server.log"));
                status = "stopped: " + tail;
                UnstableSmp.LOG.warn("[LocalBrain] chat model stopped (exit {}). Last output: {}", p.exitValue(), tail);
                if (tail.contains("libgomp")) {
                    UnstableSmp.LOG.warn("[LocalBrain] this host is missing libgomp. Use localModelUrl \"groq\" with a free key instead.");
                }
            } catch (Throwable t) {
                ready = false;
                status = "error: " + t;
                UnstableSmp.LOG.warn("[LocalBrain] {}", t.toString());
            }
            fails++;
            if (fails >= 5) {
                UnstableSmp.LOG.warn("[LocalBrain] giving up after 5 tries - bots use the phrase engine. Set localModelUrl \"groq\" for a hosted model.");
                status = "gave up: " + status;
                return;
            }
            try {
                Thread.sleep(30_000L * fails);
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    private static boolean ping() {
        try {
            HttpResponse<String> r = HttpClient.newHttpClient().send(
                HttpRequest.newBuilder(URI.create(url() + "/models")).timeout(Duration.ofSeconds(3)).GET().build(),
                HttpResponse.BodyHandlers.ofString());
            return r.statusCode() == 200;
        } catch (Exception e) {
            return false;
        }
    }

    private static String tail(Path log) {
        try {
            String s = Files.readString(log);
            s = s.replace('\n', ' ').trim();
            return s.length() > 300 ? s.substring(s.length() - 300) : s;
        } catch (Exception e) {
            return "(no log)";
        }
    }

    private static Path find(Path dir, String name) throws Exception {
        if (!Files.exists(dir)) return null;
        try (Stream<Path> s = Files.walk(dir)) {
            return s.filter(p -> p.getFileName().toString().equals(name) && Files.isRegularFile(p)).findFirst().orElse(null);
        }
    }

    private static Path server(Path dir) throws Exception {
        boolean win = System.getProperty("os.name", "").toLowerCase(Locale.ROOT).contains("win");
        String exeName = win ? "llama-server.exe" : "llama-server";
        Path bin = dir.resolve("bin");
        Path exe = find(bin, exeName);
        if (exe != null) return exe;
        status = "downloading llama-server";
        String arch = System.getProperty("os.arch", "").toLowerCase(Locale.ROOT);
        boolean arm = arch.contains("aarch64") || arch.contains("arm64");
        String want = win ? "bin-win-cpu-x64" : (arm ? "bin-ubuntu-arm64" : "bin-ubuntu-x64");
        HttpResponse<String> rel = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.ALWAYS).build().send(
            HttpRequest.newBuilder(URI.create("https://api.github.com/repos/ggml-org/llama.cpp/releases/latest"))
                .header("Accept", "application/vnd.github+json").timeout(Duration.ofSeconds(30)).GET().build(),
            HttpResponse.BodyHandlers.ofString());
        if (rel.statusCode() != 200) throw new IllegalStateException("llama.cpp release lookup HTTP " + rel.statusCode());
        String assetUrl = null;
        String assetName = null;
        for (JsonElement e : JsonParser.parseString(rel.body()).getAsJsonObject().getAsJsonArray("assets")) {
            JsonObject a = e.getAsJsonObject();
            String n = a.get("name").getAsString();
            String l = n.toLowerCase(Locale.ROOT);
            if (l.contains(want) && (l.endsWith(".tar.gz") || l.endsWith(".zip"))
                && !l.contains("vulkan") && !l.contains("cuda") && !l.contains("sycl") && !l.contains("rocm")
                && !l.contains("openvino") && !l.contains("kompute") && !l.contains("hip")) {
                assetUrl = a.get("browser_download_url").getAsString();
                assetName = n;
                break;
            }
        }
        if (assetUrl == null) throw new IllegalStateException("no llama.cpp build for " + want);
        UnstableSmp.LOG.info("[LocalBrain] downloading {} (first start only)...", assetName);
        byte[] data = Voice.get(assetUrl);
        Files.createDirectories(bin);
        if (assetName.endsWith(".zip")) Voice.unzip(data, bin);
        else Voice.untgz(data, bin);
        exe = find(bin, exeName);
        if (exe == null) throw new IllegalStateException("llama-server not found in " + assetName);
        try (Stream<Path> s = Files.walk(exe.getParent())) {
            s.filter(Files::isRegularFile).forEach(p -> p.toFile().setExecutable(true));
        }
        return exe;
    }

    private static Path model(Path dir) throws Exception {
        String url = SmpConfig.get().localModelBundledUrl;
        String name = url.substring(url.lastIndexOf('/') + 1).replaceAll("[^A-Za-z0-9._-]", "_");
        if (!name.endsWith(".gguf")) name = name + ".gguf";
        Path f = dir.resolve(name);
        if (Files.exists(f) && Files.size(f) > 1_000_000L) return f;
        status = "downloading the chat model";
        UnstableSmp.LOG.info("[LocalBrain] downloading the chat model ({}, about 400 MB, first start only)...", name);
        HttpResponse<InputStream> r = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.ALWAYS)
            .connectTimeout(Duration.ofSeconds(30)).build()
            .send(HttpRequest.newBuilder(URI.create(url)).timeout(Duration.ofMinutes(30)).GET().build(),
                HttpResponse.BodyHandlers.ofInputStream());
        if (r.statusCode() != 200) throw new IllegalStateException("model download HTTP " + r.statusCode());
        Path part = dir.resolve(name + ".part");
        try (InputStream in = r.body()) {
            Files.copy(in, part, StandardCopyOption.REPLACE_EXISTING);
        }
        Files.move(part, f, StandardCopyOption.REPLACE_EXISTING);
        return f;
    }
}
