package net.cmcpvp.announcer;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import org.bukkit.Bukkit;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

import java.io.File;
import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Posts CMCPvP first tiers and rank-ups to Discord.
 *
 * CMCPvP serves a small web API (the one its leaderboard website uses). This plugin reads
 * every kit's leaderboard plus the profile of everyone online, remembers each player's tier
 * per kit, and when a tier is new or higher it posts an embed to a Discord webhook.
 * The first check after install only learns the current tiers, so old tiers are never posted.
 */
public final class TierAnnouncer extends JavaPlugin implements Listener {

    private final HttpClient http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(8)).build();
    private final Set<String> online = ConcurrentHashMap.newKeySet();
    private final Map<String, Seen> seen = new ConcurrentHashMap<>();   // "uuid|kit" -> last tier
    private final AtomicBoolean busy = new AtomicBoolean();
    private volatile boolean seeded;
    private volatile String lastError = "", apiBase = "";
    private volatile long lastPoll, posts;
    private BukkitTask task;
    private File stateFile;

    // config, read on the main thread
    private volatile String webhook, name, avatar, footer, eFirst, eUp, eDown, eTop;
    private volatile boolean annFirst, annUp, annDown;
    private volatile Map<String, String> kitEmoji = Map.of();

    record Seen(int index, String label) {}

    @Override
    public void onEnable() {
        saveDefaultConfig();
        stateFile = new File(getDataFolder(), "tiers-seen.yml");
        loadState();
        Bukkit.getOnlinePlayers().forEach(p -> online.add(p.getName()));
        getServer().getPluginManager().registerEvents(this, this);
        readConfig();
        schedule();
        getLogger().info("Watching CMCPvP tiers. " + (webhook.isEmpty() ? "Set webhook-url in config.yml, then /tierannounce reload." : "Webhook is set."));
    }

    @Override
    public void onDisable() {
        if (task != null) task.cancel();
        saveState();
    }

    @EventHandler public void join(PlayerJoinEvent e) { online.add(e.getPlayer().getName()); }
    @EventHandler public void quit(PlayerQuitEvent e) { online.remove(e.getPlayer().getName()); }

    // ---------- config ----------
    private void readConfig() {
        reloadConfig();
        var c = getConfig();
        webhook = c.getString("webhook-url", "").trim();
        name = c.getString("webhook-name", "CMCPVP Tiers");
        avatar = c.getString("webhook-avatar", "");
        footer = c.getString("footer", "Official Tier Test");
        annFirst = c.getBoolean("announce.first-tier", true);
        annUp = c.getBoolean("announce.rank-up", true);
        annDown = c.getBoolean("announce.rank-down", false);
        eFirst = c.getString("emojis.first-tier", "");
        eUp = c.getString("emojis.rank-up", "");
        eDown = c.getString("emojis.rank-down", "");
        eTop = c.getString("emojis.top", "");
        Map<String, String> k = new HashMap<>();
        ConfigurationSection ks = c.getConfigurationSection("emojis.kits");
        if (ks != null) for (String id : ks.getKeys(false)) k.put(id.toLowerCase(Locale.ROOT), ks.getString(id, ""));
        kitEmoji = k;
        apiBase = resolveApi(c.getString("api-url", "auto").trim());
    }

    /** "auto": find the web port in CMCPvP's own config (any key named port under a web/http section). */
    private String resolveApi(String v) {
        if (!v.isEmpty() && !v.equalsIgnoreCase("auto")) return v.replaceAll("/+$", "");
        File f = new File(getDataFolder().getParentFile(), "CMCPvP/config.yml");
        if (f.exists()) {
            var y = YamlConfiguration.loadConfiguration(f);
            for (String key : y.getKeys(true)) {
                String low = key.toLowerCase(Locale.ROOT);
                if (low.endsWith("port") && (low.contains("web") || low.contains("http")) && y.isInt(key)) {
                    return "http://127.0.0.1:" + y.getInt(key);
                }
            }
        }
        return "http://127.0.0.1:8080";
    }

    private void schedule() {
        if (task != null) task.cancel();
        long every = Math.max(15, getConfig().getLong("poll-seconds", 45)) * 20L;
        task = Bukkit.getScheduler().runTaskTimerAsynchronously(this, this::poll, 20L * 15, every);
    }

    // ---------- checking ----------
    private void poll() {
        if (!busy.compareAndSet(false, true)) return;
        try {
            JsonElement kitsJson = get("/api/kits");
            if (kitsJson == null || !kitsJson.isJsonArray()) throw new IOException("no kit list from " + apiBase + "/api/kits");
            Map<String, String> kits = new LinkedHashMap<>();
            for (JsonElement k : kitsJson.getAsJsonArray()) {
                JsonObject o = k.getAsJsonObject();
                kits.put(str(o, "id"), o.has("name") ? str(o, "name") : str(o, "id"));
            }
            List<Change> changes = new ArrayList<>();
            // every kit's leaderboard
            for (var kit : kits.entrySet()) {
                JsonElement b = get("/api/leaderboard?kit=" + enc(kit.getKey()));
                JsonArray rows = rows(b);
                if (rows == null) continue;
                for (JsonElement r : rows) {
                    JsonObject o = r.getAsJsonObject();
                    note(changes, str(o, "uuid"), str(o, "name"), kit.getKey(), kit.getValue(), o.get("tier"));
                }
            }
            // everyone online, so players below the leaderboard cut are seen too
            for (String who : new ArrayList<>(online)) {
                JsonElement p = get("/api/player?name=" + enc(who));
                if (p == null || !p.isJsonObject() || p.getAsJsonObject().has("error")) continue;
                JsonObject o = p.getAsJsonObject();
                if (!o.has("kits") || !o.get("kits").isJsonArray()) continue;
                for (JsonElement k : o.getAsJsonArray("kits")) {
                    JsonObject ko = k.getAsJsonObject();
                    String id = str(ko, "id");
                    note(changes, str(o, "uuid"), str(o, "name"), id, ko.has("name") ? str(ko, "name") : kits.getOrDefault(id, id), ko.get("tier"));
                }
            }
            if (!seeded) {
                seeded = true;   // first look: learn the current tiers, post nothing
                getLogger().info("Learned " + seen.size() + " current tiers. From now on new tiers and rank-ups are posted.");
            } else {
                for (Change c : changes) { post(c, false); sleep(1200); }
            }
            lastError = "";
            saveState();
        } catch (Exception ex) {
            if (!ex.toString().equals(lastError)) getLogger().warning("Could not read CMCPvP's web API at " + apiBase + ": " + ex.getMessage());
            lastError = ex.toString();
        } finally {
            lastPoll = System.currentTimeMillis();
            busy.set(false);
        }
    }

    record Change(String player, String kitId, String kit, Seen from, Seen to) {}

    private void note(List<Change> out, String uuid, String player, String kitId, String kit, JsonElement tierEl) {
        if (player == null || player.isEmpty() || kitId == null) return;
        Seen now = tier(tierEl);
        String key = (uuid == null || uuid.isEmpty() ? player.toLowerCase(Locale.ROOT) : uuid) + "|" + kitId;
        Seen before = seen.put(key, now);
        if (!seeded || now.index() < 0) return;
        if (before != null && before.index() == now.index()) return;
        if (before == null || before.index() < 0) { if (annFirst) out.add(new Change(player, kitId, kit, null, now)); }
        else if (now.index() > before.index()) { if (annUp) out.add(new Change(player, kitId, kit, before, now)); }
        else if (annDown) out.add(new Change(player, kitId, kit, before, now));
    }

    /** CMCPvP sends a tier as {label, index, ...} (index -1 = no tier); a plain "HT3" string is accepted too. */
    private static Seen tier(JsonElement t) {
        if (t == null || t.isJsonNull()) return new Seen(-1, "");
        if (t.isJsonPrimitive()) { String s = t.getAsString().toUpperCase(Locale.ROOT); int i = LADDER.indexOf(s); return new Seen(i, s); }
        JsonObject o = t.getAsJsonObject();
        int i = o.has("index") ? o.get("index").getAsInt() : -1;
        String l = o.has("label") ? o.get("label").getAsString() : (i >= 0 && i < LADDER.size() ? LADDER.get(i) : "");
        return new Seen(i, l);
    }
    private static final List<String> LADDER = List.of("LT5", "MT5", "HT5", "LT4", "MT4", "HT4", "LT3", "MT3", "HT3", "LT2", "MT2", "HT2", "LT1", "MT1", "HT1");

    private static JsonArray rows(JsonElement b) {
        if (b == null) return null;
        if (b.isJsonArray()) return b.getAsJsonArray();
        if (b.isJsonObject()) for (String k : List.of("entries", "players", "rows", "leaderboard", "top"))
            if (b.getAsJsonObject().has(k) && b.getAsJsonObject().get(k).isJsonArray()) return b.getAsJsonObject().getAsJsonArray(k);
        return null;
    }

    // ---------- Discord ----------
    private boolean post(Change c, boolean preview) {
        if (webhook.isEmpty()) return false;
        boolean first = c.from() == null, up = !first && c.to().index() > c.from().index();
        boolean top = "HT1".equalsIgnoreCase(c.to().label()) && (first || up);
        String icon = top ? eTop : first ? eFirst : up ? eUp : eDown;
        String title = (icon.isEmpty() ? "" : icon + "  ") + (top ? "HT1 · " + c.kit() : (first ? "Placed · " : up ? "Promoted · " : "Moved · ") + c.to().label());
        String kitE = kitEmoji.getOrDefault(c.kitId().toLowerCase(Locale.ROOT), "");

        JsonObject embed = new JsonObject();
        JsonObject author = new JsonObject();
        author.addProperty("name", preview ? "TIER TEST · PREVIEW" : first ? "FIRST TIER" : up ? "RANK UP" : "TIER CHANGE");
        if (!avatar.isEmpty()) author.addProperty("icon_url", avatar);
        embed.add("author", author);
        embed.addProperty("title", title);
        embed.addProperty("description", "**" + c.player().replace("*", "\\*").replace("_", "\\_") + "**");
        embed.addProperty("color", first || up ? 0xE3172B : 0xF4F4F5);
        JsonArray fields = new JsonArray();
        fields.add(field("Kit", (kitE.isEmpty() ? "" : kitE + " ") + c.kit()));
        fields.add(field("Tier", first ? "`" + c.to().label() + "`" : "`" + c.from().label() + "` → `" + c.to().label() + "`"));
        embed.add("fields", fields);
        JsonObject thumb = new JsonObject();
        thumb.addProperty("url", "https://mc-heads.net/body/" + enc(c.player()) + "/128");
        embed.add("thumbnail", thumb);
        JsonObject foot = new JsonObject();
        foot.addProperty("text", footer);
        if (!avatar.isEmpty()) foot.addProperty("icon_url", avatar);
        embed.add("footer", foot);
        embed.addProperty("timestamp", java.time.Instant.now().toString());

        JsonObject body = new JsonObject();
        body.addProperty("username", name);
        if (!avatar.isEmpty()) body.addProperty("avatar_url", avatar);
        JsonArray embeds = new JsonArray(); embeds.add(embed); body.add("embeds", embeds);
        JsonObject mentions = new JsonObject(); mentions.add("parse", new JsonArray()); body.add("allowed_mentions", mentions);

        for (int attempt = 0; attempt < 3; attempt++) {
            try {
                HttpResponse<String> r = http.send(HttpRequest.newBuilder(URI.create(webhook))
                        .timeout(Duration.ofSeconds(10)).header("Content-Type", "application/json")
                        .POST(HttpRequest.BodyPublishers.ofString(body.toString())).build(), HttpResponse.BodyHandlers.ofString());
                if (r.statusCode() == 429) { sleep(2500); continue; }
                if (r.statusCode() / 100 == 2) { posts++; return true; }
                getLogger().warning("Discord refused the post (" + r.statusCode() + "). Check webhook-url.");
                return false;
            } catch (Exception ex) {
                getLogger().warning("Could not reach Discord: " + ex.getMessage());
                sleep(2000);
            }
        }
        return false;
    }

    private static JsonObject field(String n, String v) {
        JsonObject f = new JsonObject(); f.addProperty("name", n); f.addProperty("value", v); f.addProperty("inline", true); return f;
    }

    // ---------- HTTP + state ----------
    private JsonElement get(String path) throws IOException, InterruptedException {
        HttpResponse<String> r = http.send(HttpRequest.newBuilder(URI.create(apiBase + path)).timeout(Duration.ofSeconds(10))
                .header("Accept", "application/json").GET().build(), HttpResponse.BodyHandlers.ofString());
        if (r.statusCode() / 100 != 2) throw new IOException("HTTP " + r.statusCode() + " for " + path);
        return JsonParser.parseString(r.body());
    }

    private void loadState() {
        if (!stateFile.exists()) return;
        var y = YamlConfiguration.loadConfiguration(stateFile);
        seeded = y.getBoolean("seeded", false);
        ConfigurationSection s = y.getConfigurationSection("tiers");
        if (s != null) for (String k : s.getKeys(false)) {
            String v = s.getString(k, "-1:");
            int c = v.indexOf(':');
            try { seen.put(k.replace("~", "."), new Seen(Integer.parseInt(v.substring(0, c)), v.substring(c + 1))); } catch (Exception ignored) { }
        }
    }

    private synchronized void saveState() {
        var y = new YamlConfiguration();
        y.set("seeded", seeded);
        for (var e : seen.entrySet()) y.set("tiers." + e.getKey().replace(".", "~"), e.getValue().index() + ":" + e.getValue().label());
        try { getDataFolder().mkdirs(); y.save(stateFile); } catch (IOException ex) { getLogger().warning("Could not save tiers-seen.yml: " + ex.getMessage()); }
    }

    private static String str(JsonObject o, String k) { return o.has(k) && !o.get(k).isJsonNull() ? o.get(k).getAsString() : null; }
    private static String enc(String s) { return URLEncoder.encode(s, StandardCharsets.UTF_8); }
    private static void sleep(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); } }

    // ---------- command ----------
    @Override
    public boolean onCommand(CommandSender s, Command cmd, String label, String[] a) {
        String sub = a.length == 0 ? "status" : a[0].toLowerCase(Locale.ROOT);
        switch (sub) {
            case "reload" -> { readConfig(); schedule(); s.sendMessage("§cTier announcer §7reloaded. API: §f" + apiBase + "§7, webhook " + (webhook.isEmpty() ? "§cnot set" : "§fset")); }
            case "resync" -> { seen.clear(); seeded = false; s.sendMessage("§cTier announcer §7will relearn current tiers on the next check, without posting."); }
            case "test" -> {
                String player = a.length > 1 ? a[1] : (s instanceof Player p ? p.getName() : "Steve");
                String kit = a.length > 2 ? a[2] : "sword";
                String t = a.length > 3 ? a[3].toUpperCase(Locale.ROOT) : "HT3";
                int i = Math.max(0, LADDER.indexOf(t));
                Change c = new Change(player, kit.toLowerCase(Locale.ROOT), kit.substring(0, 1).toUpperCase(Locale.ROOT) + kit.substring(1).toLowerCase(Locale.ROOT),
                        i > 0 ? new Seen(i - 1, LADDER.get(i - 1)) : null, new Seen(i, LADDER.get(i)));
                Bukkit.getScheduler().runTaskAsynchronously(this, () -> {
                    boolean ok = post(c, true);
                    Bukkit.getScheduler().runTask(this, () -> s.sendMessage(ok ? "§cTier announcer §7sent a preview to Discord." : "§cTier announcer §7could not post. Is webhook-url set? See the console."));
                });
            }
            default -> {
                s.sendMessage("§c§lTier announcer");
                s.sendMessage("§7API: §f" + apiBase + (lastError.isEmpty() ? " §a(ok)" : " §c(" + lastError + ")"));
                s.sendMessage("§7Webhook: " + (webhook.isEmpty() ? "§cnot set (config.yml)" : "§fset"));
                s.sendMessage("§7Tiers known: §f" + seen.size() + (seeded ? "" : " §7(still learning)") + "§7, posts sent: §f" + posts);
                s.sendMessage("§7Last check: §f" + (lastPoll == 0 ? "not yet" : ((System.currentTimeMillis() - lastPoll) / 1000) + "s ago"));
                s.sendMessage("§7/tierannounce test [player] [kit] [tier] §8· §7reload §8· §7resync");
            }
        }
        return true;
    }
}
