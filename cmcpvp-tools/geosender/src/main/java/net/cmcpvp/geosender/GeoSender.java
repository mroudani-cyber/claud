package net.cmcpvp.geosender;

import net.kyori.adventure.text.minimessage.MiniMessage;
import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.kyori.adventure.text.minimessage.tag.resolver.TagResolver;
import org.bukkit.Bukkit;
import org.bukkit.NamespacedKey;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.*;
import java.util.stream.Collectors;

public final class GeoSender extends JavaPlugin implements Listener {

    /** Minecraft 1.20.5: the first version that can be transferred between servers. */
    private static final int TRANSFER_PROTOCOL = 766;

    record Region(String id, String name, String host, int port, String display, Set<String> continents, Set<String> countries, double lat, double lon) {
        Region withHost(String h, int p) { return new Region(id, name, h, p, display, continents, countries, lat, lon); }
    }

    private NamespacedKey cookieKey;
    private final MiniMessage mm = MiniMessage.miniMessage();

    // config
    private String thisServer, defaultRegion, secret;
    private final Map<String, Region> regions = new LinkedHashMap<>();
    private boolean routing, tipOld, bindIp, handoff, geoAuto;
    private int delayTicks, switchCooldown, maxPerIp, healthEvery, healthTimeout, failuresDown, geoRefreshDays;
    private long ticketLife, graceMillis;
    private FileConfiguration cfg;

    // state (all thread-safe; most is touched only on the main thread anyway)
    private GeoDatabase geo;
    private final Health health = new Health();
    private final Map<UUID, Long> graceUntil = new ConcurrentHashMap<>();
    private final Map<UUID, Long> lastSwitch = new ConcurrentHashMap<>();
    private final Map<String, Deque<Long>> ipTransfers = new ConcurrentHashMap<>();
    private YamlConfiguration prefs;
    private File prefsFile;
    private ExecutorService io;
    private int healthTask = -1;
    private net.cmcpvp.geosender.login.Login login;
    private net.cmcpvp.geosender.net.Network network;

    // ------------------------------------------------------------------ lifecycle
    @Override
    public void onEnable() {
        cookieKey = new NamespacedKey(this, "ticket");
        io = Executors.newFixedThreadPool(2, r -> {
            Thread t = new Thread(r, "GeoSender-io");
            t.setDaemon(true);
            return t;
        });
        saveDefaultConfig();
        prefsFile = new File(getDataFolder(), "preferences.yml");
        prefs = YamlConfiguration.loadConfiguration(prefsFile);
        geo = new GeoDatabase(getDataFolder(), getLogger());
        if (!load()) {
            getLogger().severe("Config has errors (see above). GeoSender stays idle until you fix them and run /geosender reload.");
        }
        getServer().getPluginManager().registerEvents(this, this);
        io.execute(() -> geo.loadOrUpdate(geoAuto, geoRefreshDays));
        // re-check the geo database once a day
        Bukkit.getScheduler().runTaskTimerAsynchronously(this, () -> geo.loadOrUpdate(geoAuto, geoRefreshDays), 20L * 86400, 20L * 86400);
        startLogin();
        ConfigurationSection lcfg = cfg.getConfigurationSection("login");
        if (cfg.getBoolean("network.enabled", true)) {
            network = new net.cmcpvp.geosender.net.Network(this, thisServer, new net.cmcpvp.geosender.net.Network.Hooks() {
                public String moveTo(Player p, String srv) { return moveForDuel(p, srv); }
                public boolean loggedIn(Player p) { return ourLogin() ? login.isLoggedIn(p) : AuthBridge.api() == null || AuthBridge.isAuthenticated(p); }
            });
            ConfigurationSection nc = cfg.getConfigurationSection("network");
            if (!network.enable(lcfg == null ? null : lcfg.getConfigurationSection("database"), nc != null ? nc : cfg.createSection("network"))) network = null;
        }
        Bukkit.getScheduler().runTask(this, this::claimCommands);
        getLogger().info("GeoSender ready. This server: " + thisServer + ". Regions: " + String.join(", ", regions.keySet()));
    }

    @Override
    public void onDisable() {
        if (network != null) network.disable();
        if (login != null) login.disable();
        if (io != null) io.shutdownNow();
        if (geo != null) geo.close();
        savePrefsNow();
    }

    /** True when GeoSender's own login is running (not off, not import-only next to AuthMe). */
    private boolean ourLogin() {
        return login != null && login.active();
    }

    private void startLogin() {
        ConfigurationSection lc = cfg.getConfigurationSection("login");
        if (lc == null || !lc.getBoolean("enabled", true)) { getLogger().info("Login is off in config.yml."); return; }
        if (Bukkit.getPluginManager().getPlugin("AuthMe") != null) {
            getLogger().warning("AuthMe is installed, so GeoSender's login stays OFF (two logins would clash). "
                    + "Run /geosender login import while both are installed, then remove AuthMe and restart.");
            login = new net.cmcpvp.geosender.login.Login(this);
            if (!login.enableImportOnly(lc, cfg.getConfigurationSection("messages"))) login = null;
            return;
        }
        login = new net.cmcpvp.geosender.login.Login(this);
        if (!login.enable(lc, cfg.getConfigurationSection("messages"))) login = null;
    }

    /**
     * CMCPvP has its own /region (and other plugins may own /login): make sure ours answer.
     * Their commands stay reachable as /cmcpvp:region etc.
     */
    private void claimCommands() {
        var known = getServer().getCommandMap().getKnownCommands();
        List<String> names = new ArrayList<>(List.of("region"));
        if (ourLogin()) names.addAll(List.of("login", "l", "log", "register", "reg", "changepassword", "changepw"));
        for (String n : names) {
            org.bukkit.command.Command ours = known.get("geosender:" + n);
            if (ours == null) continue;
            org.bukkit.command.Command was = known.put(n, ours);
            if (was != null && was != ours) getLogger().info("/" + n + " now runs GeoSender's command (the other one stays as /" + fallback(known, was, n) + ").");
        }
        Bukkit.getOnlinePlayers().forEach(Player::updateCommands);
    }

    private static String fallback(Map<String, org.bukkit.command.Command> known, org.bukkit.command.Command c, String n) {
        for (Map.Entry<String, org.bukkit.command.Command> e : known.entrySet())
            if (e.getValue() == c && e.getKey().contains(":")) return e.getKey();
        return n;
    }

    /** Reads and validates the config. Returns false when routing must stay off. */
    private boolean load() {
        reloadConfig();
        cfg = getConfig();
        regions.clear();
        boolean ok = true;

        ConfigurationSection rs = cfg.getConfigurationSection("regions");
        if (rs != null) for (String id : rs.getKeys(false)) {
            ConfigurationSection r = rs.getConfigurationSection(id);
            if (r == null) continue;
            String key = id.toLowerCase(Locale.ROOT);
            int port = r.getInt("port", 25565);
            if (port < 1 || port > 65535) { getLogger().severe("Region " + id + ": port must be 1-65535."); ok = false; }
            double[] at = Places.location(key, r.getString("location", ""));
            regions.put(key, new Region(key, r.getString("name", Places.name(key, id)), r.getString("host", "").trim(), port,
                    r.getString("display-address", "").trim(), upper(r.getStringList("continents")), upper(r.getStringList("countries")), at[0], at[1]));
        }
        // Network settings built into this server's own jar (never in the public repo): fill hosts still set to
        // "change-me" and use one shared secret, so both servers match without editing config.yml.
        String builtInSecret = null;
        try (java.io.InputStream in = getResource("network.yml")) {
            if (in != null) {
                YamlConfiguration net = YamlConfiguration.loadConfiguration(new java.io.InputStreamReader(in, java.nio.charset.StandardCharsets.UTF_8));
                builtInSecret = net.getString("secret");
                ConfigurationSection nr = net.getConfigurationSection("regions");
                if (nr != null) for (String id : nr.getKeys(false)) {
                    String key = id.toLowerCase(Locale.ROOT);
                    String h = nr.getString(id + ".host");
                    if (h == null || h.isBlank()) continue;
                    int port = nr.getInt(id + ".port", 25565);
                    Region r = regions.get(key);
                    if (r == null) {
                        double[] at = Places.location(key, nr.getString(id + ".location", ""));
                        regions.put(key, new Region(key, nr.getString(id + ".name", Places.name(key, id)), h.trim(), port, "", Set.of(), Set.of(), at[0], at[1]));
                    } else if (r.host().isEmpty() || r.host().equals("change-me")) {
                        regions.put(key, r.withHost(h.trim(), port));
                    }
                }
            }
        } catch (java.io.IOException ignored) {
        }
        thisServer = cfg.getString("this-server", "").toLowerCase(Locale.ROOT);
        defaultRegion = cfg.getString("default-region", thisServer).toLowerCase(Locale.ROOT);
        if (!regions.containsKey(thisServer)) { getLogger().severe("this-server '" + thisServer + "' is not under regions."); ok = false; }
        if (!regions.containsKey(defaultRegion)) { getLogger().severe("default-region '" + defaultRegion + "' is not under regions."); ok = false; }
        for (Region r : regions.values())
            if (!r.id().equals(thisServer) && (r.host().isEmpty() || r.host().equals("change-me"))) {
                getLogger().warning("Region " + r.id() + " has no host yet: nobody will be sent there.");
            }

        secret = builtInSecret != null && builtInSecret.length() >= 32 ? builtInSecret : cfg.getString("secret", "");
        if (secret == null || secret.length() < 32) {
            secret = Ticket.newSecret();
            cfg.set("secret", secret);
            saveConfig();
            getLogger().warning("Generated a new transfer secret in config.yml. Copy the SAME secret to every other server, or transfers will be refused.");
        }

        routing = cfg.getBoolean("routing.enabled", true) && ok;
        delayTicks = Math.max(1, cfg.getInt("routing.delay-ticks", 30));
        tipOld = cfg.getBoolean("routing.tip-old-versions", true);
        ticketLife = Math.max(10, cfg.getInt("protection.ticket-lifetime-seconds", 60)) * 1000L;
        bindIp = cfg.getBoolean("protection.bind-ticket-to-ip", true);
        graceMillis = Math.max(0, cfg.getInt("protection.arrival-grace-minutes", 10)) * 60_000L;
        switchCooldown = Math.max(0, cfg.getInt("protection.switch-cooldown-seconds", 30));
        maxPerIp = Math.max(1, cfg.getInt("protection.max-transfers-per-ip-per-minute", 4));
        healthEvery = Math.max(5, cfg.getInt("health.check-every-seconds", 15));
        healthTimeout = Math.max(500, cfg.getInt("health.timeout-ms", 2500));
        failuresDown = Math.max(1, cfg.getInt("health.failures-before-down", 2));
        handoff = cfg.getBoolean("login-handoff.enabled", true);
        geoAuto = cfg.getBoolean("geo-database.auto-download", true);
        geoRefreshDays = Math.max(1, cfg.getInt("geo-database.refresh-days", 30));

        if (healthTask != -1) Bukkit.getScheduler().cancelTask(healthTask);
        healthTask = Bukkit.getScheduler().runTaskTimerAsynchronously(this, this::checkHealth, 20L, healthEvery * 20L).getTaskId();
        return ok;
    }

    private static Set<String> upper(List<String> l) {
        return l.stream().map(s -> s.trim().toUpperCase(Locale.ROOT)).filter(s -> !s.isEmpty()).collect(Collectors.toUnmodifiableSet());
    }

    private void checkHealth() {
        for (Region r : regions.values())
            if (!r.id().equals(thisServer)) health.check(r.id(), r.host(), r.port(), healthTimeout, failuresDown);
    }

    // ------------------------------------------------------------------ joining
    @EventHandler(priority = EventPriority.MONITOR)
    public void onJoin(PlayerJoinEvent e) {
        Player p = e.getPlayer();
        if (p.isTransferred()) {
            // arrived from another region: check its ticket before doing anything else
            p.retrieveCookie(cookieKey).orTimeout(5, TimeUnit.SECONDS).whenComplete((bytes, err) ->
                    Bukkit.getScheduler().runTask(this, () -> arrived(p, err == null ? bytes : null)));
        } else {
            if (ourLogin()) login.begin(p, false, null);
            Bukkit.getScheduler().runTaskLater(this, () -> autoRoute(p), delayTicks);
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        // keep the player's own cooldown (they may come straight back); just drop expired entries
        long now = System.currentTimeMillis();
        graceUntil.values().removeIf(t -> t < now);
        lastSwitch.values().removeIf(t -> now - t > switchCooldown * 1000L);
    }

    private void arrived(Player p, byte[] raw) {
        if (!p.isOnline()) return;
        Ticket.Check c = Ticket.verify(raw, secret, p.getName(), p.getUniqueId(), ip(p), thisServer, ticketLife, bindIp);
        if (raw != null && raw.length > 0) p.storeCookie(cookieKey, new byte[0]); // burn it on the client too
        if (!c.ok()) {
            getLogger().info(p.getName() + " was transferred here without a valid ticket (" + c.problem() + "): treated as a normal join.");
            if (ourLogin()) login.begin(p, false, null);
            // never move a transferred player again on this visit: that is how a bounce loop starts
            graceUntil.put(p.getUniqueId(), System.currentTimeMillis() + graceMillis);
            return;
        }
        Ticket t = c.ticket();
        graceUntil.put(p.getUniqueId(), System.currentTimeMillis() + graceMillis);
        if (!t.pref.isEmpty() && regions.containsKey(t.pref)) setPref(p.getUniqueId(), t.pref);
        say(p, "welcome-transferred", Placeholder.unparsed("region", regions.get(thisServer).name()));
        if (ourLogin()) {
            login.begin(p, t.auth && handoff, t.from);
        } else if (t.auth && handoff) {
            // give AuthMe a moment to set up the session, then log them in
            Bukkit.getScheduler().runTaskLater(this, () -> {
                if (p.isOnline() && !AuthBridge.isAuthenticated(p) && AuthBridge.forceLogin(p))
                    getLogger().info(p.getName() + " stayed logged in through a verified transfer from " + t.from + ".");
            }, 10L);
        }
    }

    /** Automatic move on join. Fails safe: on any doubt, the player simply stays. */
    private void autoRoute(Player p) {
        try {
            if (!routing || !p.isOnline()) return;
            if (p.isTransferred()) { why(p, "arrived by transfer (never moved twice in a row)"); return; }
            if (p.hasPermission("geosender.bypass")) { why(p, "has the geosender.bypass permission"); return; }
            Long g = graceUntil.get(p.getUniqueId());
            if (g != null && g > System.currentTimeMillis()) { why(p, "just arrived from another region"); return; }
            Region target = pick(p);
            if (target == null) { why(p, "location unknown"); return; }
            if (target.id().equals(thisServer)) return; // already on the right server
            if (!hasHost(target)) { why(p, "region " + target.id() + " has no host in config.yml"); return; }
            if (!health.isUp(target.id())) { why(p, "region " + target.id() + " looks offline from here (" + health.describe(target.id()) + ")"); return; }
            if (!canTransfer(p)) {
                why(p, "client too old to be moved");
                if (tipOld) say(p, target.display().isEmpty() ? "stay-old-version-no-address" : "stay-old-version",
                        Placeholder.unparsed("region", target.name()), Placeholder.unparsed("address", target.display()));
                return;
            }
            if (!allowIp(p)) { why(p, "too many moves from this IP in the last minute"); return; }
            getLogger().info("Sending " + p.getName() + " to " + target.id());
            say(p, "sending", Placeholder.unparsed("region", target.name()));
            send(p, target, false, pref(p.getUniqueId()));
        } catch (Exception ex) {
            getLogger().warning("Routing " + p.getName() + " failed safely: " + ex);
        }
    }

    /** Move for a duel on another server: no preference saved, so the next join still goes to the closest server. */
    private String moveForDuel(Player p, String srv) {
        Region target = regions.get(srv);
        if (target == null) return "that server is not in this server's regions list";
        if (!hasHost(target)) return "that server has no host set here";
        if (!health.isUp(target.id())) return "that server looks offline";
        if (!canTransfer(p)) return "your Minecraft version can't be moved (1.20.5 or newer needed)";
        boolean auth = handoff && (ourLogin() ? login.isLoggedIn(p) : AuthBridge.isAuthenticated(p));
        send(p, target, auth, pref(p.getUniqueId()));
        return null;
    }

    private void why(Player p, String reason) {
        getLogger().info(p.getName() + " stays on " + thisServer + ": " + reason);
    }

    /** Saved preference first, then country rules, then continent rules, then the default. */
    private Region pick(Player p) {
        String pref = pref(p.getUniqueId());
        if (pref != null && regions.containsKey(pref)) return regions.get(pref);
        if (!geo.ready()) return null;
        InetSocketAddress a = p.getAddress();
        GeoDatabase.Place place = a == null ? null : geo.lookup(a.getAddress());
        return regionFor(place);
    }

    private Region regionFor(GeoDatabase.Place place) {
        if (place == null) return null; // unknown or private network: stay
        if (place.country() != null)
            for (Region r : regions.values()) if (r.countries().contains(place.country()) && usable(r)) return r;
        if (!"lists".equalsIgnoreCase(cfg.getString("routing.mode", "nearest"))) {
            double[] at = Places.of(place.country(), place.continent());
            if (at == null) return null;
            Region best = null;
            double bestKm = Double.MAX_VALUE;
            for (Region r : regions.values()) {
                if (Double.isNaN(r.lat()) || !usable(r)) continue;
                double km = Places.km(at[0], at[1], r.lat(), r.lon());
                if (km < bestKm) { bestKm = km; best = r; }
            }
            if (best != null) return best;
        }
        if (place.continent() != null)
            for (Region r : regions.values()) if (r.continents().contains(place.continent())) return r;
        return regions.get(defaultRegion);
    }

    /** This server, or another one with a host that answers pings. */
    private boolean usable(Region r) {
        return r.id().equals(thisServer) || (hasHost(r) && health.isUp(r.id()));
    }

    private void send(Player p, Region target, boolean auth, String pref) {
        Ticket t = Ticket.create(p.getName(), p.getUniqueId(), ip(p), secret, thisServer, target.id(), auth, pref);
        p.storeCookie(cookieKey, t.encode(secret));
        p.transfer(target.host(), target.port());
        getLogger().info("Sent " + p.getName() + " to " + target.id() + (auth ? " (logged in)" : "") + ".");
    }

    private boolean hasHost(Region r) {
        return !r.host().isEmpty() && !r.host().equals("change-me");
    }

    // ------------------------------------------------------------------ protection
    private boolean allowIp(Player p) {
        String ip = ip(p);
        long now = System.currentTimeMillis();
        Deque<Long> q = ipTransfers.computeIfAbsent(ip, k -> new ConcurrentLinkedDeque<>());
        while (!q.isEmpty() && now - q.peekFirst() > 60_000) q.pollFirst();
        if (q.size() >= maxPerIp) return false;
        q.addLast(now);
        if (ipTransfers.size() > 5000) ipTransfers.entrySet().removeIf(en -> en.getValue().isEmpty());
        return true;
    }

    private static String ip(Player p) {
        InetSocketAddress a = p.getAddress();
        InetAddress ia = a == null ? null : a.getAddress();
        return ia == null ? "" : ia.getHostAddress();
    }

    /** True when the client can be moved: 1.20.5 or newer (reads ViaVersion when installed). */
    private boolean canTransfer(Player p) {
        return ClientVersion.protocol(p) >= TRANSFER_PROTOCOL;
    }

    // ------------------------------------------------------------------ preferences
    private String pref(UUID id) {
        String v = prefs.getString(id.toString());
        return v == null ? null : v.toLowerCase(Locale.ROOT);
    }

    private void setPref(UUID id, String region) {
        prefs.set(id.toString(), region);
        savePrefsAsync();
    }

    private void savePrefsAsync() {
        String data = prefs.saveToString();
        io.execute(() -> writePrefs(data));
    }

    private void savePrefsNow() {
        if (prefs != null) writePrefs(prefs.saveToString());
    }

    private synchronized void writePrefs(String data) {
        try {
            File tmp = new File(getDataFolder(), "preferences.yml.tmp");
            Files.writeString(tmp.toPath(), data, StandardCharsets.UTF_8);
            Files.move(tmp.toPath(), prefsFile.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            getLogger().warning("Could not save preferences: " + e.getMessage());
        }
    }

    // ------------------------------------------------------------------ commands
    @Override
    public boolean onCommand(CommandSender s, Command cmd, String label, String[] a) {
        if (cmd.getName().equalsIgnoreCase("region")) return region(s, a);
        if (!cmd.getName().equalsIgnoreCase("geosender")) {
            if (!ourLogin()) { s.sendMessage("§7Login is turned off on this server."); return true; }
            return login.onCommand(s, cmd, a);
        }
        if (a.length > 0 && a[0].equalsIgnoreCase("login")) {
            if (login == null) s.sendMessage("§7Login is off (login.enabled in config.yml, or AuthMe is installed).");
            else login.admin(s, a);
            return true;
        }
        return admin(s, a);
    }

    private boolean region(CommandSender s, String[] a) {
        if (!(s instanceof Player p)) { s.sendMessage("Players only."); return true; }
        String list = String.join(", ", regions.keySet()) + ", auto";
        Region here = regions.get(thisServer);
        if (a.length == 0) {
            say(p, "region-info", Placeholder.unparsed("current", here == null ? thisServer : here.name()), Placeholder.unparsed("list", list));
            return true;
        }
        String want = a[0].toLowerCase(Locale.ROOT);
        if (want.equals("auto")) {
            prefs.set(p.getUniqueId().toString(), null);
            savePrefsAsync();
            say(p, "preference-auto");
            return true;
        }
        Region target = regions.get(want);
        if (target == null) { say(p, "unknown-region", Placeholder.unparsed("list", list)); return true; }
        if (target.id().equals(thisServer)) {
            setPref(p.getUniqueId(), target.id());
            say(p, "already-here", Placeholder.unparsed("region", target.name()));
            return true;
        }
        long now = System.currentTimeMillis();
        Long last = lastSwitch.get(p.getUniqueId());
        if (last != null && now - last < switchCooldown * 1000L) {
            say(p, "cooldown", Placeholder.unparsed("seconds", Long.toString((switchCooldown * 1000L - (now - last) + 999) / 1000)));
            return true;
        }
        if (!hasHost(target) || !health.isUp(target.id())) { say(p, "target-down", Placeholder.unparsed("region", target.name())); return true; }
        if (!canTransfer(p)) {
            say(p, "old-version-switch", Placeholder.unparsed("address", target.display().isEmpty() ? "the " + target.name() + " address" : target.display()));
            return true;
        }
        if (!allowIp(p)) { say(p, "too-many"); return true; }
        lastSwitch.put(p.getUniqueId(), now);
        setPref(p.getUniqueId(), target.id());
        say(p, "sending", Placeholder.unparsed("region", target.name()));
        send(p, target, handoff && (ourLogin() ? login.isLoggedIn(p) : AuthBridge.isAuthenticated(p)), target.id());
        return true;
    }

    private boolean admin(CommandSender s, String[] a) {
        String sub = a.length == 0 ? "status" : a[0].toLowerCase(Locale.ROOT);
        switch (sub) {
            case "reload" -> {
                boolean ok = load();
                s.sendMessage(ok ? "§aGeoSender reloaded." : "§cGeoSender reloaded with errors, routing is off. See console.");
            }
            case "lookup" -> {
                Player t = a.length > 1 ? Bukkit.getPlayerExact(a[1]) : null;
                if (t == null) { s.sendMessage("§7Usage: /geosender lookup <online player>"); return true; }
                InetSocketAddress ad = t.getAddress();
                GeoDatabase.Place pl = ad == null ? null : geo.lookup(ad.getAddress());
                Region r = regionFor(pl);
                s.sendMessage("§7" + t.getName() + ": §f" + (pl == null ? "unknown" : pl.country() + " / " + pl.continent())
                        + "§7 → §f" + (r == null ? "stays" : r.id()) + "§7, preference §f" + Objects.requireNonNullElse(pref(t.getUniqueId()), "auto")
                        + "§7, client " + (canTransfer(t) ? "§fcan be moved" : "§ftoo old to move"));
            }
            case "check" -> {
                if (a.length < 2) { s.sendMessage("§7Usage: /geosender check <ip>"); return true; }
                io.execute(() -> {
                    String out;
                    try {
                        InetAddress ia = InetAddress.getByName(a[1]); // literal IPs only resolve locally
                        GeoDatabase.Place pl = geo.lookup(ia);
                        Region r = regionFor(pl);
                        out = "§7" + a[1] + ": §f" + (pl == null ? "unknown/private" : pl.country() + " / " + pl.continent()) + "§7 → §f" + (r == null ? "stays" : r.id());
                    } catch (Exception ex) {
                        out = "§cNot a valid IP.";
                    }
                    String msg = out;
                    Bukkit.getScheduler().runTask(this, () -> s.sendMessage(msg));
                });
            }
            default -> {
                s.sendMessage("§c§lGeoSender §7· this server: §f" + thisServer + "§7 · routing: " + (routing ? "§aon" : "§coff"));
                s.sendMessage("§7Geo database: " + (geo.ready() ? "§aloaded" : "§cnot loaded") + "§7 · secret: §fset (" + secret.length() + " chars)");
                for (Region r : regions.values())
                    s.sendMessage("§7- §f" + r.id() + "§7 (" + r.name() + "): " + (r.id().equals(thisServer) ? "§fthis server" : hasHost(r) ? health.describe(r.id()) : "§cno host set"));
                s.sendMessage("§8IP geolocation by DB-IP (db-ip.com), CC BY 4.0.");
            }
        }
        return true;
    }

    @Override
    public List<String> onTabComplete(CommandSender s, Command cmd, String alias, String[] a) {
        if (a.length != 1) return List.of();
        List<String> opts = cmd.getName().equalsIgnoreCase("region")
                ? new ArrayList<>(regions.keySet()) : new ArrayList<>(List.of("status", "reload", "lookup", "check"));
        if (cmd.getName().equalsIgnoreCase("region")) opts.add("auto");
        return opts.stream().filter(o -> o.startsWith(a[0].toLowerCase(Locale.ROOT))).toList();
    }

    // ------------------------------------------------------------------ messages
    private void say(Player p, String key, TagResolver... tags) {
        String prefix = cfg.getString("messages.prefix", "");
        String body = cfg.getString("messages." + key, "");
        if (body == null || body.isEmpty()) return;
        p.sendMessage(mm.deserialize(prefix + body, tags));
    }
}
