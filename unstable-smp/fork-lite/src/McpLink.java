package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.HexFormat;
import java.util.Locale;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraft.server.MinecraftServer;

/**
 * The director link: an MCP server so Claude (claude.ai, the Claude app, Claude Desktop, Claude Code)
 * can be the Showrunner. It speaks MCP over streamable HTTP at /mcp.
 *
 * Auth: either "Authorization: Bearer TOKEN" or the token in the path, /mcp/TOKEN - the second
 * form is for Claude connectors, which take a URL and no headers.
 *
 * Tunnel (directorMcpTunnel, on by default): hosts like BaoHost's free tier give one port and no
 * HTTPS, so the server starts a Cloudflare quick tunnel (cloudflared, downloaded on first use) and
 * prints the https connector URL in the console and in config/unstablesmp-mcp-url.txt. The URL
 * changes when the server restarts.
 */
final class McpLink {
    private static HttpServer server;
    private static volatile Process tunnel;
    private static volatile boolean stopping;
    private static volatile boolean tunnelOff;
    private static volatile Thread tunnelThread;
    static volatile String publicUrl = "";
    static volatile long lastCall;
    private static final Pattern TRY = Pattern.compile("https://[a-z0-9-]+\\.trycloudflare\\.com");

    private McpLink() {
    }

    /** True while a Claude client has been directing in the last 5 minutes. */
    static boolean recent() {
        return System.currentTimeMillis() - lastCall < 300_000L;
    }

    static void start(MinecraftServer mc) {
        int port = SmpConfig.get().directorMcpPort;
        if (port <= 0 || server != null) return;
        if (SmpConfig.get().directorMcpToken == null || SmpConfig.get().directorMcpToken.isBlank()) {
            byte[] b = new byte[24];
            new SecureRandom().nextBytes(b);
            SmpConfig.get().directorMcpToken = HexFormat.of().formatHex(b);
            SmpConfig.save();
        }
        try {
            server = HttpServer.create(new InetSocketAddress(port), 0);
            server.createContext("/mcp", ex -> handle(mc, ex));
            server.setExecutor(Executors.newFixedThreadPool(4, r -> {
                Thread t = new Thread(r, "UnstableSMP-MCP");
                t.setDaemon(true);
                return t;
            }));
            server.start();
            UnstableSmp.LOG.info("[MCP] director link on port {} (/mcp)", port);
        } catch (Exception e) {
            UnstableSmp.LOG.warn("[MCP] could not open port {}: {}", port, e.toString());
            server = null;
            return;
        }
        stopping = false;
        Runtime.getRuntime().addShutdownHook(new Thread(McpLink::stop, "UnstableSMP-MCP-stop"));
        if (SmpConfig.get().directorMcpTunnel) startTunnel();
    }

    static synchronized void startTunnel() {
        tunnelOff = false;
        if (tunnelThread != null && tunnelThread.isAlive()) return;
        int port = SmpConfig.get().directorMcpPort;
        Thread t = new Thread(() -> tunnelLoop(port), "UnstableSMP-Tunnel");
        t.setDaemon(true);
        t.start();
        tunnelThread = t;
    }

    static synchronized void stopTunnel() {
        tunnelOff = true;
        Process p = tunnel;
        if (p != null) p.destroy();
        publicUrl = "";
    }

    static void stop() {
        stopping = true;
        Process p = tunnel;
        if (p != null) p.destroy();
        if (server != null) {
            server.stop(0);
            server = null;
        }
    }

    // ------------------------------------------------------------------ tunnel

    private static void tunnelLoop(int port) {
        int fails = 0;
        while (!stopping && !tunnelOff) {
            try {
                Path exe = cloudflared();
                Process p = new ProcessBuilder(exe.toString(), "tunnel", "--no-autoupdate", "--url", "http://127.0.0.1:" + port)
                    .redirectErrorStream(true).start();
                tunnel = p;
                try (BufferedReader r = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = r.readLine()) != null) {
                        Matcher m = TRY.matcher(line);
                        if (m.find() && !m.group().equals(publicUrl)) {
                            publicUrl = m.group();
                            announce();
                            fails = 0;
                        }
                    }
                }
                p.waitFor();
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[MCP] tunnel problem: {}", t.toString());
            }
            publicUrl = "";
            if (stopping || tunnelOff) return;
            fails++;
            try {
                Thread.sleep(Math.min(300_000L, 15_000L * fails));
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    private static void announce() {
        String url = publicUrl + "/mcp/" + SmpConfig.get().directorMcpToken;
        UnstableSmp.LOG.info("[MCP] ===== Claude connector URL (keep it secret): {} =====", url);
        try {
            Files.createDirectories(Path.of("config"));
            Files.writeString(Path.of("config", "unstablesmp-mcp-url.txt"),
                url + "\n\nAdd it in Claude: Settings > Connectors > Add custom connector. It changes when the server restarts.\n");
        } catch (Exception ignored) {
        }
    }

    private static Path cloudflared() throws Exception {
        Path dir = Path.of("config", "unstablesmp", "tunnel").toAbsolutePath();
        Files.createDirectories(dir);
        String os = System.getProperty("os.name", "").toLowerCase(Locale.ROOT);
        String arch = System.getProperty("os.arch", "").toLowerCase(Locale.ROOT);
        boolean arm = arch.contains("aarch64") || arch.contains("arm64");
        String asset = os.contains("win") ? "cloudflared-windows-amd64.exe"
            : os.contains("mac") ? (arm ? "cloudflared-darwin-arm64.tgz" : "cloudflared-darwin-amd64.tgz")
            : (arm ? "cloudflared-linux-arm64" : "cloudflared-linux-amd64");
        if (asset.endsWith(".tgz")) throw new IllegalStateException("on macOS install cloudflared yourself");
        Path exe = dir.resolve(os.contains("win") ? "cloudflared.exe" : "cloudflared");
        if (!Files.exists(exe)) {
            UnstableSmp.LOG.info("[MCP] downloading cloudflared for the Claude link...");
            HttpClient http = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.ALWAYS).connectTimeout(Duration.ofSeconds(20)).build();
            HttpResponse<InputStream> res = http.send(
                HttpRequest.newBuilder(URI.create("https://github.com/cloudflare/cloudflared/releases/latest/download/" + asset))
                    .timeout(Duration.ofMinutes(5)).build(),
                HttpResponse.BodyHandlers.ofInputStream());
            if (res.statusCode() != 200) throw new IllegalStateException("download HTTP " + res.statusCode());
            Path tmp = dir.resolve("cloudflared.part");
            try (InputStream in = res.body()) {
                Files.copy(in, tmp, StandardCopyOption.REPLACE_EXISTING);
            }
            Files.move(tmp, exe, StandardCopyOption.REPLACE_EXISTING);
            exe.toFile().setExecutable(true);
        }
        return exe;
    }

    // ------------------------------------------------------------------ /mcp command

    static String url() {
        return publicUrl.isEmpty() ? "" : publicUrl + "/mcp/" + SmpConfig.get().directorMcpToken;
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    static void register(com.mojang.brigadier.CommandDispatcher<net.minecraft.class_2168> d) {
        d.register((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) net.minecraft.class_2170.method_9247("mcp")
            .requires(net.minecraft.class_2170.method_71774(net.minecraft.class_2170.field_31839)))
            .executes(c -> status((net.minecraft.class_2168) c.getSource())))
            .then(net.minecraft.class_2170.method_9247("connect").executes(c -> connect((net.minecraft.class_2168) c.getSource()))))
            .then(net.minecraft.class_2170.method_9247("newcode").executes(c -> newCode((net.minecraft.class_2168) c.getSource()))))
            .then(net.minecraft.class_2170.method_9247("disconnect").executes(c -> disconnect((net.minecraft.class_2168) c.getSource()))));
    }

    private static void say(net.minecraft.class_2168 src, String text, net.minecraft.class_124 color) {
        src.method_9226(() -> Txt.text(text, color), false);
    }

    private static void showUrl(net.minecraft.class_2168 src) {
        String u = url();
        net.minecraft.class_5250 line = Txt.text("Claude connector URL: ", net.minecraft.class_124.field_1065)
            .method_10852(net.minecraft.class_2561.method_43470("[COPY]").method_27694(st -> st.method_10977(net.minecraft.class_124.field_1060).method_10982(true)
                .method_10958(new net.minecraft.class_2558.class_10606(u))))
            .method_10852(Txt.text(" ", net.minecraft.class_124.field_1068))
            .method_10852(net.minecraft.class_2561.method_43470("[OPEN]").method_27694(st -> st.method_10977(net.minecraft.class_124.field_1075).method_10982(true)
                .method_10958(new net.minecraft.class_2558.class_10608(URI.create(u)))));
        src.method_9226(() -> line, false);
        say(src, u, net.minecraft.class_124.field_1080);
        say(src, "Claude: Settings > Connectors > Add custom connector, paste it, then say: run the server as the Showrunner. Keep this URL secret.", net.minecraft.class_124.field_1080);
    }

    private static int status(net.minecraft.class_2168 src) {
        if (server == null) {
            say(src, "The director link is off (directorMcpPort is 0 or the port is taken). Check the console.", net.minecraft.class_124.field_1061);
            return 0;
        }
        if (!url().isEmpty()) {
            showUrl(src);
        } else if (tunnelOff || tunnelThread == null || !tunnelThread.isAlive()) {
            say(src, "No public link right now. Run /mcp connect.", net.minecraft.class_124.field_1054);
        } else {
            say(src, "The tunnel is starting - try /mcp again in a few seconds.", net.minecraft.class_124.field_1054);
        }
        say(src, lastCall == 0 ? "Claude hasn't connected yet." : (recent() ? "Claude is directing right now (last action "
            + (System.currentTimeMillis() - lastCall) / 1000L + "s ago)." : "Claude last acted " + (System.currentTimeMillis() - lastCall) / 60000L + " min ago; the built-in director runs meanwhile."), net.minecraft.class_124.field_1080);
        return 1;
    }

    private static int connect(net.minecraft.class_2168 src) {
        if (server == null) {
            say(src, "The director link is off (directorMcpPort is 0 or the port is taken).", net.minecraft.class_124.field_1061);
            return 0;
        }
        if (!url().isEmpty()) {
            showUrl(src);
            return 1;
        }
        startTunnel();
        say(src, "Opening the link for Claude... (first time it downloads a small tool, give it up to a minute)", net.minecraft.class_124.field_1054);
        Thread w = new Thread(() -> {
            for (int i = 0; i < 90 && url().isEmpty(); i++) {
                try {
                    Thread.sleep(1000L);
                } catch (InterruptedException e) {
                    return;
                }
            }
            src.method_9211().execute(() -> {
                if (url().isEmpty()) say(src, "The link didn't come up. Look for '[MCP] tunnel problem' in the console.", net.minecraft.class_124.field_1061);
                else showUrl(src);
            });
        }, "UnstableSMP-MCP-wait");
        w.setDaemon(true);
        w.start();
        return 1;
    }

    private static int newCode(net.minecraft.class_2168 src) {
        byte[] b = new byte[24];
        new SecureRandom().nextBytes(b);
        SmpConfig.get().directorMcpToken = HexFormat.of().formatHex(b);
        SmpConfig.save();
        say(src, "New secret code made. The old connector URL no longer works.", net.minecraft.class_124.field_1060);
        if (!publicUrl.isEmpty()) {
            announce();
            showUrl(src);
        }
        return 1;
    }

    private static int disconnect(net.minecraft.class_2168 src) {
        stopTunnel();
        say(src, "Public link closed. Claude can't reach the server until /mcp connect.", net.minecraft.class_124.field_1054);
        return 1;
    }

    // ------------------------------------------------------------------ MCP over HTTP

    private static boolean authorized(HttpExchange ex) {
        String token = SmpConfig.get().directorMcpToken;
        if (token == null || token.isBlank()) return false;
        String h = ex.getRequestHeaders().getFirst("Authorization");
        if (h != null && h.equals("Bearer " + token)) return true;
        String path = ex.getRequestURI().getPath();
        return path.equals("/mcp/" + token) || path.equals("/mcp/" + token + "/");
    }

    private static void handle(MinecraftServer mc, HttpExchange ex) {
        try {
            if (!authorized(ex)) {
                send(ex, 401, "{\"error\":\"unauthorized\"}");
                return;
            }
            if (!"POST".equals(ex.getRequestMethod())) {
                send(ex, 405, "");
                return;
            }
            JsonElement body = JsonParser.parseString(new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
            if (body.isJsonArray()) {
                JsonArray out = new JsonArray();
                for (JsonElement e : body.getAsJsonArray()) {
                    JsonObject r = rpc(mc, e.getAsJsonObject());
                    if (r != null) out.add(r);
                }
                send(ex, out.isEmpty() ? 202 : 200, out.isEmpty() ? "" : out.toString());
            } else {
                JsonObject r = rpc(mc, body.getAsJsonObject());
                send(ex, r == null ? 202 : 200, r == null ? "" : r.toString());
            }
        } catch (Throwable t) {
            try {
                send(ex, 400, "{\"jsonrpc\":\"2.0\",\"error\":{\"code\":-32700,\"message\":\"bad request\"}}");
            } catch (Exception ignored) {
            }
        }
    }

    private static final String HOW = "\n\nHOW TO RUN A TURN HERE: call observe (and recent_events) first, read the chronicle (story_state), then act with the tools, write what matters back (chronicle_write, history), and finish with the 4-part report to the person you are talking to. When they ask you to keep running the show, do several turns in a row.";

    private static JsonObject rpc(MinecraftServer mc, JsonObject req) {
        String method = req.has("method") ? req.get("method").getAsString() : "";
        JsonElement id = req.get("id");
        if (id == null || id.isJsonNull()) return null; // notification
        JsonObject res = new JsonObject();
        res.addProperty("jsonrpc", "2.0");
        res.add("id", id);
        JsonObject params = req.has("params") && req.get("params").isJsonObject() ? req.getAsJsonObject("params") : new JsonObject();
        switch (method) {
            case "initialize" -> {
                JsonObject r = new JsonObject();
                r.addProperty("protocolVersion", params.has("protocolVersion") ? params.get("protocolVersion").getAsString() : "2025-06-18");
                JsonObject caps = new JsonObject();
                caps.add("tools", new JsonObject());
                caps.add("prompts", new JsonObject());
                r.add("capabilities", caps);
                JsonObject info = new JsonObject();
                info.addProperty("name", "unstable-smp-showrunner");
                info.addProperty("version", "2.3.7");
                r.add("serverInfo", info);
                r.addProperty("instructions", Brain.prompt() + HOW);
                res.add("result", r);
            }
            case "ping" -> res.add("result", new JsonObject());
            case "prompts/list" -> {
                JsonObject p = new JsonObject();
                p.addProperty("name", "showrunner");
                p.addProperty("description", "Run the server as the Showrunner: read the world, direct the bots, stage the next beat.");
                JsonArray arr = new JsonArray();
                arr.add(p);
                JsonObject r = new JsonObject();
                r.add("prompts", arr);
                res.add("result", r);
            }
            case "prompts/get" -> {
                JsonObject text = new JsonObject();
                text.addProperty("type", "text");
                text.addProperty("text", Brain.prompt() + HOW + "\n\nStart now: observe the server and run your next turn.");
                JsonObject msg = new JsonObject();
                msg.addProperty("role", "user");
                msg.add("content", text);
                JsonArray msgs = new JsonArray();
                msgs.add(msg);
                JsonObject r = new JsonObject();
                r.addProperty("description", "The Showrunner");
                r.add("messages", msgs);
                res.add("result", r);
            }
            case "tools/list" -> {
                JsonArray tools = new JsonArray();
                for (DirectorTools.Tool t : DirectorTools.TOOLS.values()) {
                    JsonObject o = new JsonObject();
                    o.addProperty("name", t.name);
                    o.addProperty("description", t.description);
                    o.add("inputSchema", t.schema);
                    tools.add(o);
                }
                JsonObject r = new JsonObject();
                r.add("tools", tools);
                res.add("result", r);
            }
            case "tools/call" -> {
                lastCall = System.currentTimeMillis();
                String name = params.has("name") ? params.get("name").getAsString() : "";
                JsonObject args = params.has("arguments") && params.get("arguments").isJsonObject() ? params.getAsJsonObject("arguments") : new JsonObject();
                String out = DirectorTools.call(mc, name, args);
                UnstableSmp.LOG.info("[MCP] {} -> {}", name, Brain.trim(out, 160));
                JsonObject c = new JsonObject();
                c.addProperty("type", "text");
                c.addProperty("text", out);
                JsonArray content = new JsonArray();
                content.add(c);
                JsonObject r = new JsonObject();
                r.add("content", content);
                r.addProperty("isError", out.startsWith("error"));
                res.add("result", r);
            }
            default -> {
                JsonObject e = new JsonObject();
                e.addProperty("code", -32601);
                e.addProperty("message", "method not found: " + method);
                res.add("error", e);
            }
        }
        return res;
    }

    private static void send(HttpExchange ex, int code, String body) throws IOException {
        byte[] b = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json");
        ex.sendResponseHeaders(code, code != 202 && b.length != 0 ? b.length : -1L);
        if (b.length > 0 && code != 202) {
            try (OutputStream o = ex.getResponseBody()) {
                o.write(b);
            }
        }
        ex.close();
    }
}
