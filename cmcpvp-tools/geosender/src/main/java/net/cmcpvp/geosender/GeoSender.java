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
import org.bukkit.event.player.AsyncPlayerPreLoginEvent;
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
    private final Map<String, Region> regions = Collections.synchronizedMap(new LinkedHashMap<>());
    private boolean routing, tipOld, bindIp, handoff, geoAuto, usePing, beforeJoin, moveOnStop;
    private int delayTicks, switchCooldown, maxPerIp, healthEvery, healthTimeout, failuresDown, geoRefreshDays;
    private long ticketLife, graceMillis;
    private FileConfiguration cfg;
    private double minCloserKm;
    private boolean broken;         // config.yml can't be read: never write to it
    private boolean adoptedSure;    // CMCPvP reached itself through that address, so this-server is certain
    private File adoptedFile;       // servers CMCPvP told us about

    // state (all thread-safe; most is touched only on the main thread anyway)
    private GeoDatabase geo;
    private final Health health = new Health();
    private final Map<UUID, Long> graceUntil = new ConcurrentHashMap<>();
    private final Map<UUID, Long> lastSwitch = new ConcurrentHashMap<>();
    private final Map<String, Deque<Long>> ipTransfers = new ConcurrentHashMap<>();
    /** Where a player was last sent from here, to notice when they come straight back. */
    private record Sent(String region, long at) {}
    private final Map<UUID, Sent> sent = new ConcurrentHashMap<>();
    /** region -> who bounced back from it lately; three different players pause it */
    private final Map<String, Map<UUID, Long>> bounces = new ConcurrentHashMap<>();
    private final Map<String, Long> pausedUntil = new ConcurrentHashMap<>();
    private final java.util.concurrent.atomic.AtomicInteger movedOut = new java.util.concurrent.atomic.AtomicInteger(), arrivedHere = new java.util.concurrent.atomic.AtomicInteger(), cameBack = new java.util.concurrent.atomic.AtomicInteger();
    /** What we know about a player's real ping: region -> measurement. Filled from the shared database when they connect. */
    private record Known(Map<String, net.cmcpvp.geosender.net.Network.Ping> by, long at) {}
    private final Map<UUID, Known> known = new ConcurrentHashMap<>();
    /** Here only because their own server was stopping. */
    private record Guest(String from, long at, boolean wasDown, boolean told) {}
    private final Map<UUID, Guest> guests = new ConcurrentHashMap<>();
    private volatile boolean loginDown; // login is on but its database can't be reached: nobody may join as anybody
    private RegionMenu menu;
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
        adoptedFile = new File(getDataFolder(), "network-regions.yml");
        prefs = readPrefs();
        geo = new GeoDatabase(getDataFolder(), getLogger());
        if (!load()) {
            getLogger().severe("Config has errors (see above). GeoSender stays idle until you fix them and run /geosender reload.");
        }
        getServer().getPluginManager().registerEvents(this, this);
        try {
            getServer().getPluginManager().registerEvents(new EarlyMove(this), this);
        } catch (Throwable old) {
            getLogger().info("This Paper version can't move players before they join, so they are moved right after.");
        }
        Bukkit.getScheduler().runTaskTimer(this, this::measure, 20L * 30, 20L * 30);
        Bukkit.getScheduler().runTaskTimer(this, this::offerWayBack, 20L * 5, 20L * 5);
        menu = new RegionMenu((p, id) -> region(p, new String[]{id}));
        getServer().getPluginManager().registerEvents(menu, this);
        if (!getServer().isAcceptingTransfers())
            getLogger().severe("accepts-transfers is false in server.properties: players sent here from other regions are KICKED. Set accepts-transfers=true and restart.");
        io.execute(() -> geo.loadOrUpdate(geoAuto, geoRefreshDays));
        // re-check the geo database once a day, and every half hour while there is none
        Bukkit.getScheduler().runTaskTimerAsynchronously(this, () -> { if (!geo.ready()) geo.loadOrUpdate(geoAuto, geoRefreshDays); }, 20L * 1800, 20L * 1800);
        Bukkit.getScheduler().runTaskTimerAsynchronously(this, () -> geo.loadOrUpdate(geoAuto, geoRefreshDays), 20L * 86400, 20L * 86400);
        startLogin();
        startNetwork();
        Bukkit.getScheduler().runTask(this, this::claimCommands);
        getLogger().info("GeoSender ready. This server: " + thisServer + ". Regions: " + String.join(", ", regions.keySet()));
    }

    @Override
    public void onDisable() {
        try { moveEveryoneAway(); } catch (Throwable t) { getLogger().warning("Could not move players to another server: " + t); }
        if (network != null) network.disable();
        if (login != null) login.disable();
        if (io != null) {
            io.shutdown(); // let a preference save finish first
            try { if (!io.awaitTermination(2, TimeUnit.SECONDS)) io.shutdownNow(); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        }
        if (geo != null) geo.close();
        savePrefsNow();
    }

    /** True when GeoSender's own login is running (not off, not import-only next to AuthMe). */
    private boolean ourLogin() {
        return login != null && login.active();
    }

    private void startNetwork() {
        if (network != null) return;
        ConfigurationSection lcfg = cfg.getConfigurationSection("login");
        if (cfg.getBoolean("network.enabled", true)) {
            network = new net.cmcpvp.geosender.net.Network(this, thisServer, new net.cmcpvp.geosender.net.Network.Hooks() {
                public String moveTo(Player p, String srv) { return moveForDuel(p, srv); }
                public boolean loggedIn(Player p) { return ourLogin() ? login.isLoggedIn(p) : AuthBridge.api() == null || AuthBridge.isAuthenticated(p); }
            });
            ConfigurationSection nc = cfg.getConfigurationSection("network");
            if (!network.enable(lcfg == null ? null : lcfg.getConfigurationSection("database"), nc != null ? nc : cfg.createSection("network"))) network = null;
        }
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
        if (login.enable(lc, cfg.getConfigurationSection("messages"))) {
            if (loginDown) { getLogger().info("The login database is back: players can join again."); claimCommands(); startNetwork(); }
            loginDown = false;
            return;
        }
        login = null;
        if ("open".equalsIgnoreCase(lc.getString("if-database-down", "block"))) {
            getLogger().severe("Login is OFF and if-database-down is 'open': anyone can join with any name, staff names included.");
            return;
        }
        if (!loginDown) getLogger().severe("Nobody can join until the login database works, or anyone could join with a staff name. Trying again every 30 seconds.");
        loginDown = true;
        Bukkit.getScheduler().runTaskLater(this, this::startLogin, 600L);
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void onPreLogin(AsyncPlayerPreLoginEvent e) {
        if (loginDown) {
            e.disallow(AsyncPlayerPreLoginEvent.Result.KICK_OTHER, mm.deserialize(cfg.getString("messages.login.db-down", "Login is unavailable for a moment. Please try again in a minute.")));
            return;
        }
        net.cmcpvp.geosender.net.Network n = network;
        if (n != null && usePing && e.getLoginResult() == AsyncPlayerPreLoginEvent.Result.ALLOWED) {
            Map<String, net.cmcpvp.geosender.net.Network.Ping> by = new ConcurrentHashMap<>();
            for (var x : n.loadPings(e.getUniqueId())) by.put(x.region(), x);
            known.put(e.getUniqueId(), new Known(by, System.currentTimeMillis()));
        }
        String shared = n == null || e.getLoginResult() != AsyncPlayerPreLoginEvent.Result.ALLOWED ? null : n.loadPref(e.getUniqueId());
        if (shared == null) return;
        UUID id = e.getUniqueId();
        Bukkit.getScheduler().runTask(this, () -> {
            String mine = pref(id);
            if (shared.isEmpty() && mine != null) keepPref(id, null);
            else if (!shared.isEmpty() && !shared.equals(mine)) keepPref(id, shared);
        });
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
        // a typo in config.yml must never replace the file with an empty one, or lose the settings that still work
        File file = new File(getDataFolder(), "config.yml"), good = new File(getDataFolder(), "config-last-good.yml");
        try {
            new YamlConfiguration().load(file);
            broken = false;
            reloadConfig();
            cfg = getConfig();
            try { Files.copy(file.toPath(), good.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING); } catch (IOException ignored) {}
        } catch (IOException | org.bukkit.configuration.InvalidConfigurationException e) {
            broken = true;
            getLogger().severe("config.yml can't be read, so it was left alone: " + e.getMessage());
            if (cfg != null) { getLogger().severe("Keeping the settings from before. Fix config.yml and run /geosender reload."); return false; }
            YamlConfiguration last = YamlConfiguration.loadConfiguration(good);
            try (java.io.InputStream in = getResource("config.yml")) {
                if (in != null) last.setDefaults(YamlConfiguration.loadConfiguration(new java.io.InputStreamReader(in, StandardCharsets.UTF_8)));
            } catch (IOException ignored) {}
            cfg = last;
            getLogger().severe(good.exists() ? "Using the last working settings (config-last-good.yml) until you fix it." : "No earlier working settings found.");
        }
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
        List<String> gone = new ArrayList<>();
        try (java.io.InputStream in = getResource("network.yml")) {
            if (in != null) {
                YamlConfiguration net = YamlConfiguration.loadConfiguration(new java.io.InputStreamReader(in, java.nio.charset.StandardCharsets.UTF_8));
                builtInSecret = net.getString("secret");
                net.getStringList("gone").forEach(id -> gone.add(id.toLowerCase(Locale.ROOT)));
                ConfigurationSection nr = net.getConfigurationSection("regions");
                if (nr != null) for (String id : nr.getKeys(false)) {
                    String key = id.toLowerCase(Locale.ROOT);
                    String h = nr.getString(id + ".host");
                    if (h == null) h = ""; // no address yet: /region shows it as opening soon, nobody is sent there
                    int port = nr.getInt(id + ".port", 25565);
                    Region r = regions.get(key);
                    if (r == null) {
                        double[] at = Places.location(key, nr.getString(id + ".location", ""));
                        regions.put(key, new Region(key, nr.getString(id + ".name", Places.name(key, id)), h.trim(), port, "", Set.of(), Set.of(), at[0], at[1]));
                    } else if (!h.isBlank() && !hasHost(r)) {
                        regions.put(key, r.withHost(h.trim(), port));
                    }
                }
            }
        } catch (java.io.IOException ignored) {
        }
        String self = adoptedRegions();
        for (String id : gone) { // servers that no longer exist, unless config.yml still gives them an address of their own
            String host = cfg.getString("regions." + id + ".host", "").trim();
            if (host.isEmpty() || host.equals("change-me")) regions.remove(id);
        }
        thisServer = cfg.getString("this-server", "").toLowerCase(Locale.ROOT);
        boolean sure = adoptedSure;
        if (self != null && !self.equals(thisServer) && regions.containsKey(self)) {
            if (sure) {
                getLogger().warning("this-server says '" + thisServer + "', but the address of '" + self + "' leads to this server. Using '" + self + "'.");
                thisServer = self;
            } else if (thisServer.isEmpty() || thisServer.equals("eu")) { // still the value the file ships with
                getLogger().info("This server is '" + self + "' in CMCPvP's network, using that instead of this-server: " + thisServer + ".");
                thisServer = self;
            } else getLogger().warning("this-server is '" + thisServer + "' here but '" + self + "' in CMCPvP's network. Make them the same.");
        }
        if (network != null) network.server(thisServer);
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
            if (!broken) { cfg.set("secret", secret); saveConfig(); }
            getLogger().warning("Generated a new transfer secret in config.yml. Copy the SAME secret to every other server, or transfers will be refused.");
        }

        routing = cfg.getBoolean("routing.enabled", true) && ok;
        delayTicks = Math.max(1, cfg.getInt("routing.delay-ticks", 30));
        minCloserKm = Math.max(0, cfg.getDouble("routing.min-closer-km", 400));
        usePing = cfg.getBoolean("routing.use-real-ping", true);
        beforeJoin = cfg.getBoolean("routing.move-before-join", true);
        moveOnStop = cfg.getBoolean("routing.move-on-stop", true);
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
        for (Region r : List.copyOf(regions.values()))
            if (!r.id().equals(thisServer) && hasHost(r)) // side by side: one dead server must not delay the others
                Thread.ofVirtual().start(() -> health.check(r.id(), r.host(), r.port(), healthTimeout, failuresDown));
    }

    // ------------------------------------------------------------------ joining
    @EventHandler(priority = EventPriority.MONITOR)
    public void onJoin(PlayerJoinEvent e) {
        if (net.cmcpvp.geosender.Bots.is(e.getPlayer())) return;
        Player p = e.getPlayer();
        if (p.isTransferred()) {
            // arrived from another region: check its ticket before doing anything else
            sent.remove(p.getUniqueId());
            CompletableFuture<byte[]> cookie;
            try { cookie = p.retrieveCookie(cookieKey); } catch (RuntimeException ex) { cookie = CompletableFuture.failedFuture(ex); }
            cookie.orTimeout(5, TimeUnit.SECONDS).whenComplete((bytes, err) ->
                    Bukkit.getScheduler().runTask(this, () -> arrived(p, err == null ? bytes : null)));
        } else {
            straightBack(p);
            boolean staff = p.hasPermission("geosender.bypass");
            String flag = "bypass." + p.getUniqueId();
            if (staff != prefs.getBoolean(flag)) { prefs.set(flag, staff ? true : null); savePrefsAsync(); } // the connecting screen can't check permissions
            if (ourLogin()) login.begin(p, false, null);
            Bukkit.getScheduler().runTaskLater(this, () -> autoRoute(p), delayTicks);
        }
    }

    /** Sent away a moment ago and already back through the front door: the move didn't work out, so don't repeat it. */
    private void straightBack(Player p) {
        Sent s = sent.remove(p.getUniqueId());
        long now = System.currentTimeMillis();
        if (s == null || now - s.at() > 180_000) return;
        cameBack.incrementAndGet();
        graceUntil.put(p.getUniqueId(), now + Math.max(graceMillis, 300_000));
        lastSwitch.remove(p.getUniqueId()); // they may try again right away
        Region r = regions.get(s.region());
        if (r != null) say(p, "came-back", Placeholder.unparsed("region", r.name()), Placeholder.unparsed("id", r.id()));
        if (now - s.at() > 60_000) return;
        Map<UUID, Long> who = bounces.computeIfAbsent(s.region(), k -> new ConcurrentHashMap<>());
        who.values().removeIf(t -> now - t > 600_000);
        who.put(p.getUniqueId(), now);
        if (who.size() < 3) return;
        who.clear();
        pausedUntil.put(s.region(), now + 300_000);
        getLogger().warning("Three players came straight back from " + s.region() + ", so nobody is sent there for 5 minutes. "
                + "On that server check accepts-transfers=true, the whitelist, and that its host and port in config.yml are right.");
    }

    private boolean paused(String region) {
        Long t = pausedUntil.get(region);
        return t != null && t > System.currentTimeMillis();
    }

    /** Null when players can be sent there now, otherwise why not. */
    private String closed(Region r) {
        if (!hasHost(r)) return "it has no host in config.yml";
        if (!health.isUp(r.id())) return "it looks offline from here (" + health.describe(r.id()) + ")";
        if (network != null && network.refuses(r.id())) return "it has accepts-transfers=false in server.properties";
        if (paused(r.id())) return "players sent there keep coming straight back, trying again soon";
        return null;
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        if (net.cmcpvp.geosender.Bots.is(e.getPlayer())) return;
        // keep the player's own cooldown (they may come straight back); just drop expired entries
        long now = System.currentTimeMillis();
        graceUntil.values().removeIf(t -> t < now);
        lastSwitch.values().removeIf(t -> now - t > switchCooldown * 1000L);
        sent.values().removeIf(t -> now - t.at() > 180_000);
        known.remove(e.getPlayer().getUniqueId());
        guests.remove(e.getPlayer().getUniqueId());
    }

    // ------------------------------------------------------------------ before they join
    record Move(String host, int port, byte[] ticket) {}

    NamespacedKey cookieKey() { return cookieKey; }

    /** Where to send someone who is still connecting, or null to let them in. When anything is unclear, autoRoute decides after the join. */
    Move earlyMove(UUID id, String name, InetSocketAddress from) {
        if (!routing || !beforeJoin || from == null || from.getAddress() == null) return null;
        try { // on the main thread, where all of this normally happens
            return Bukkit.getScheduler().callSyncMethod(this, () -> {
                if (Bukkit.getPlayer(id) != null || sent.containsKey(id) || prefs.getBoolean("bypass." + id)) return null;
                Long g = graceUntil.get(id);
                if (g != null && g > System.currentTimeMillis()) return null;
                if (ClientVersion.early(id) < TRANSFER_PROTOCOL) return null;
                Region target = pick(id, from.getAddress());
                if (target == null || target.id().equals(thisServer) || closed(target) != null || !health.answered(target.id()) || health.isFull(target.id())) return null;
                String ip = from.getAddress().getHostAddress();
                if (!allowIp(ip)) return null;
                Ticket t = Ticket.create(name, id, ip, secret, thisServer, target.id(), false, pref(id), false);
                sent.put(id, new Sent(target.id(), System.currentTimeMillis()));
                movedOut.incrementAndGet();
                getLogger().info("Sent " + name + " to " + target.id() + " before joining.");
                return new Move(target.host(), target.port(), t.encode(secret));
            }).get(2, TimeUnit.SECONDS);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            return null;
        } catch (Exception ex) { // the server is busy or stopping: just let them in
            return null;
        }
    }

    void earlyMoveFailed(UUID id, String name) {
        sent.remove(id);
        graceUntil.put(id, System.currentTimeMillis() + graceMillis);
        getLogger().info(name + "'s game didn't follow the move, so they play here.");
    }

    // ------------------------------------------------------------------ real ping
    /** Every 30 seconds: remember what ping people really have here. */
    private void measure() {
        long now = System.currentTimeMillis();
        known.entrySet().removeIf(k -> now - k.getValue().at() > 120_000 && Bukkit.getPlayer(k.getKey()) == null);
        net.cmcpvp.geosender.net.Network n = network;
        if (n == null || !usePing || !geo.ready()) return;
        List<net.cmcpvp.geosender.net.Network.Ping> list = new ArrayList<>();
        for (Player p : Bukkit.getOnlinePlayers()) {
            if (Bots.is(p) || p.getPing() <= 0 || now - p.getLastLogin() < 25_000) continue; // the first seconds are not honest
            if (ourLogin() && !login.isLoggedIn(p)) continue;
            InetSocketAddress a = p.getAddress();
            GeoDatabase.Place at = a == null ? null : geo.lookup(a.getAddress());
            if (at == null || at.country() == null) continue;
            var one = new net.cmcpvp.geosender.net.Network.Ping(p.getUniqueId(), thisServer, Math.min(p.getPing(), 2000), at.country());
            list.add(one);
            known.computeIfAbsent(p.getUniqueId(), k -> new Known(new ConcurrentHashMap<>(), now)).by().merge(thisServer, one, (was, is) ->
                    !was.country().equals(is.country()) ? is : new net.cmcpvp.geosender.net.Network.Ping(is.uuid(), is.region(), (was.ms() * 3 + is.ms()) / 4, is.country()));
        }
        n.savePings(list);
    }

    /** Their measured ping there from the country they are in now, or -1. */
    private int pingOf(UUID id, String region, GeoDatabase.Place at) {
        Known k = known.get(id);
        var x = k == null || !usePing || at == null ? null : k.by().get(region);
        return x == null || !x.country().equals(at.country()) ? -1 : x.ms();
    }

    /** What the distance alone promises, a little pessimistic. */
    private static double guess(double[] at, Region r) {
        return at == null || Double.isNaN(r.lat()) ? Double.MAX_VALUE : Places.km(at[0], at[1], r.lat(), r.lon()) * 0.02 + 15;
    }

    /** The closest server, unless this player's own ping says another one is better for them. */
    private Region bestFor(UUID id, GeoDatabase.Place place) {
        Region near = regionFor(place);
        if (near == null || "lists".equalsIgnoreCase(cfg.getString("routing.mode", "nearest")) || near.countries().contains(String.valueOf(place.country()))) return near;
        int there = pingOf(id, near.id(), place);
        if (there < 0) return near; // never measured: go and find out
        double[] at = Places.of(place.country(), place.continent());
        Region best = near;
        double bestMs = there;
        for (Region r : List.copyOf(regions.values())) {
            if (r == near || !usable(r)) continue;
            int ms = pingOf(id, r.id(), place);
            // measured and clearly better, or never tried but it should be a lot better than what they have
            double would = ms >= 0 ? (there - ms >= 20 ? ms : Double.MAX_VALUE) : (there - guess(at, r) >= 60 ? guess(at, r) : Double.MAX_VALUE);
            if (would < bestMs) { best = r; bestMs = would; }
        }
        return best;
    }

    // ------------------------------------------------------------------ this server stops
    /** On a stop or restart: everyone goes on playing on the best server that is still up, instead of being kicked. */
    private void moveEveryoneAway() {
        if (!moveOnStop || !Bukkit.isStopping()) return;
        Map<String, Integer> room = new HashMap<>();
        int n = 0;
        for (Player p : List.copyOf(Bukkit.getOnlinePlayers())) {
            if (Bots.is(p) || !canTransfer(p)) continue;
            InetSocketAddress a = p.getAddress();
            GeoDatabase.Place place = a == null ? null : geo.lookup(a.getAddress());
            double[] at = place == null ? null : Places.of(place.country(), place.continent());
            String pref = pref(p.getUniqueId());
            Region best = null;
            double bestMs = Double.MAX_VALUE;
            for (Region r : List.copyOf(regions.values())) {
                if (r.id().equals(thisServer) || closed(r) != null || !health.answered(r.id())) continue;
                if (room.computeIfAbsent(r.id(), health::room) <= 0) continue;
                int ms = pingOf(p.getUniqueId(), r.id(), place);
                double would = r.id().equals(pref) ? -1 : ms >= 0 ? ms : Math.min(guess(at, r), 100_000);
                if (best == null || would < bestMs) { best = r; bestMs = would; }
            }
            if (best == null) continue;
            room.merge(best.id(), -1, Integer::sum);
            try {
                send(p, best, handoff && (ourLogin() ? login.isLoggedIn(p) : AuthBridge.isAuthenticated(p)), pref, true);
                n++;
            } catch (RuntimeException ex) {
                getLogger().warning("Could not move " + p.getName() + ": " + ex);
            }
        }
        if (n > 0) getLogger().info("Stopping: moved " + n + " player(s) to the other servers.");
    }

    /** People who came because their server was stopping get one click back once it is up again. */
    private void offerWayBack() {
        long now = System.currentTimeMillis();
        for (Map.Entry<UUID, Guest> e : guests.entrySet()) {
            Guest g = e.getValue();
            Region home = regions.get(g.from());
            Player p = Bukkit.getPlayer(e.getKey());
            if (home == null || p == null || now - g.at() > 3_600_000) { guests.remove(e.getKey()); continue; }
            boolean up = health.answered(g.from());
            if (!up && !g.wasDown()) e.setValue(new Guest(g.from(), g.at(), true, g.told()));
            if (g.told() || !up || !g.wasDown() && now - g.at() < 180_000 || closed(home) != null) continue;
            e.setValue(new Guest(g.from(), g.at(), true, true)); // said once; /region back keeps working
            say(p, "home-back", Placeholder.unparsed("region", home.name()), Placeholder.styling("go", net.kyori.adventure.text.event.ClickEvent.runCommand("/region back")));
        }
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
        arrivedHere.incrementAndGet();
        if (t.stopping()) guests.put(p.getUniqueId(), new Guest(t.from, System.currentTimeMillis(), false, false));
        else guests.remove(p.getUniqueId());
        // the ticket carries their choice on the other server; empty means automatic
        if (t.pref.isEmpty()) { if (pref(p.getUniqueId()) != null) keepPref(p.getUniqueId(), null); }
        else if (regions.containsKey(t.pref) && !t.pref.equals(pref(p.getUniqueId()))) keepPref(p.getUniqueId(), t.pref);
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
            String closed = closed(target);
            if (closed != null) { why(p, "region " + target.id() + ": " + closed); return; }
            if (health.isFull(target.id())) { why(p, "region " + target.id() + " is full"); return; }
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
        Region target = srv == null ? null : regions.get(srv.toLowerCase(Locale.ROOT));
        if (target == null) return "that server is not in this server's regions list";
        if (target.id().equals(thisServer)) return "you are already on that server";
        if (!hasHost(target)) return "that server has no host set here";
        if (closed(target) != null) return "that server can't be reached right now";
        if (health.isFull(target.id())) return "that server is full";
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
        InetSocketAddress a = p.getAddress();
        return pick(p.getUniqueId(), a == null ? null : a.getAddress());
    }

    private Region pick(UUID id, InetAddress ip) {
        String pref = pref(id);
        if (pref != null && regions.containsKey(pref)) return regions.get(pref);
        if (!geo.ready()) return null;
        return bestFor(id, ip == null ? null : geo.lookup(ip));
    }

    private Region regionFor(GeoDatabase.Place place) {
        if (place == null) return null; // unknown or private network: stay
        if (place.country() != null)
            for (Region r : regions.values()) if (r.countries().contains(place.country()) && usable(r)) return r;
        if (!"lists".equalsIgnoreCase(cfg.getString("routing.mode", "nearest"))) {
            double[] at = Places.of(place.country(), place.continent());
            if (at == null) return null;
            Region best = null, here = regions.get(thisServer);
            double bestKm = Double.MAX_VALUE;
            for (Region r : regions.values()) {
                if (Double.isNaN(r.lat()) || !usable(r)) continue;
                double km = Places.km(at[0], at[1], r.lat(), r.lon());
                if (km < bestKm) { bestKm = km; best = r; }
            }
            // hardly closer than this server: a move would only cost them a loading screen
            if (best != null && here != null && !Double.isNaN(here.lat()) && Places.km(at[0], at[1], here.lat(), here.lon()) - bestKm < minCloserKm) return here;
            if (best != null) return best;
        }
        if (place.continent() != null)
            for (Region r : regions.values()) if (r.continents().contains(place.continent())) return r;
        return regions.get(defaultRegion);
    }

    /** This server, or another one with a host that answers pings. */
    private boolean usable(Region r) {
        return r.id().equals(thisServer) || closed(r) == null && !health.isFull(r.id());
    }

    private void send(Player p, Region target, boolean auth, String pref) { send(p, target, auth, pref, false); }

    private void send(Player p, Region target, boolean auth, String pref, boolean stopping) {
        Ticket t = Ticket.create(p.getName(), p.getUniqueId(), ip(p), secret, thisServer, target.id(), auth, pref, stopping);
        p.storeCookie(cookieKey, t.encode(secret));
        sent.put(p.getUniqueId(), new Sent(target.id(), System.currentTimeMillis()));
        movedOut.incrementAndGet();
        String line = getConfig().getString("messages.sending-title", "<#E3172B><bold><region></bold>");
        if (!line.isEmpty()) {
            p.showTitle(net.kyori.adventure.title.Title.title(mm.deserialize(line, Placeholder.unparsed("region", target.name())),
                    mm.deserialize(getConfig().getString("messages.sending-subtitle", "<#C9C9C9>Taking you there")),
                    net.kyori.adventure.title.Title.Times.times(java.time.Duration.ofMillis(150), java.time.Duration.ofSeconds(4), java.time.Duration.ofMillis(300))));
        }
        p.transfer(target.host(), target.port());
        getLogger().info("Sent " + p.getName() + " to " + target.id() + (auth ? " (logged in)" : "") + ".");
    }

    private boolean hasHost(Region r) {
        return !r.host().isEmpty() && !r.host().equals("change-me");
    }

    // ------------------------------------------------------------------ protection
    private boolean allowIp(Player p) { return allowIp(ip(p)); }

    private boolean allowIp(String ip) {
        long now = System.currentTimeMillis();
        Deque<Long> q = ipTransfers.computeIfAbsent(ip, k -> new ConcurrentLinkedDeque<>());
        while (!q.isEmpty() && now - q.peekFirst() > 60_000) q.pollFirst();
        if (q.size() >= maxPerIp) return false;
        q.addLast(now);
        if (ipTransfers.size() > 5000) ipTransfers.values().removeIf(d -> d.isEmpty() || now - d.peekLast() > 60_000);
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

    /** The player's own choice (null = automatic), told to every server on the same database. */
    private void setPref(UUID id, String region) {
        keepPref(id, region);
        if (network != null) network.savePref(id, region);
    }

    private void keepPref(UUID id, String region) {
        prefs.set(id.toString(), region);
        savePrefsAsync();
    }

    /** A damaged file is set aside instead of being overwritten. */
    private YamlConfiguration readPrefs() {
        YamlConfiguration y = new YamlConfiguration();
        if (!prefsFile.exists()) return y;
        try {
            y.load(prefsFile);
        } catch (IOException | org.bukkit.configuration.InvalidConfigurationException e) {
            File aside = new File(getDataFolder(), "preferences-damaged.yml");
            getLogger().warning("preferences.yml can't be read, kept as " + aside.getName() + ". Players' /region choices start fresh.");
            try { Files.move(prefsFile.toPath(), aside.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING); } catch (IOException ignored) {}
            return new YamlConfiguration();
        }
        return y;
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
        if (a.length == 0 && cfg.getBoolean("region-menu", true)) { openMenu(p); return true; }
        if (a.length == 0) {
            say(p, "region-info", Placeholder.unparsed("current", here == null ? thisServer : here.name()), Placeholder.unparsed("list", list));
            return true;
        }
        String want = a[0].toLowerCase(Locale.ROOT);
        if (want.equals("auto")) {
            setPref(p.getUniqueId(), null);
            say(p, "preference-auto");
            return true;
        }
        if (want.equals("back")) { // to the server that was stopping: doesn't change where they join
            Guest g = guests.get(p.getUniqueId());
            Region home = g == null ? null : regions.get(g.from());
            if (home == null) { openMenu(p); return true; }
            if (!allowIp(p)) { say(p, "too-many"); return true; }
            if (moveForDuel(p, home.id()) != null) say(p, "target-down", Placeholder.unparsed("region", home.name()));
            else guests.remove(p.getUniqueId());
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
        if (health.isFull(target.id())) { say(p, "target-full", Placeholder.unparsed("region", target.name())); return true; }
        if (closed(target) != null) { say(p, "target-down", Placeholder.unparsed("region", target.name())); return true; }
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

    private void openMenu(Player p) { menu.open(p, () -> page(p)); }

    private RegionMenu.Page page(Player p) {
        String chosen = pref(p.getUniqueId());
        InetSocketAddress ad = p.getAddress();
        GeoDatabase.Place at = !geo.ready() || ad == null ? null : geo.lookup(ad.getAddress());
        Region near = at == null ? null : bestFor(p.getUniqueId(), at);
        List<RegionMenu.Entry> all = new ArrayList<>();
        for (Region r : List.copyOf(regions.values())) {
            boolean here = r.id().equals(thisServer);
            all.add(new RegionMenu.Entry(r.id(), r.name(), here, !here && !hasHost(r), here || closed(r) == null, !here && health.isFull(r.id()),
                    here ? Bukkit.getOnlinePlayers().size() : health.players(r.id()), here ? Math.max(1, p.getPing()) : pingOf(p.getUniqueId(), r.id(), at), r == near, r.id().equals(chosen)));
        }
        return new RegionMenu.Page(all, chosen == null);
    }

    /** /geosender send <player|all> <region>: moves people without changing their own choice, for a restart for example. */
    private void sendCommand(CommandSender s, String[] a) {
        Region target = a.length < 3 ? null : regions.get(a[2].toLowerCase(Locale.ROOT));
        if (target == null) { s.sendMessage("§7Usage: /geosender send <player|all> <" + String.join("|", regions.keySet()) + ">"); return; }
        boolean all = a[1].equalsIgnoreCase("all");
        Player one = all ? null : Bukkit.getPlayerExact(a[1]);
        if (!all && one == null) { s.sendMessage("§c" + a[1] + " is not online here."); return; }
        List<Player> who = all ? new ArrayList<>(Bukkit.getOnlinePlayers()) : List.of(one);
        if (all && s instanceof Player me) who.remove(me);
        int delay = 0, left = 0;
        for (Player p : who) {
            if (!canTransfer(p)) { left++; continue; }
            // a few per tick at most, so the other server isn't hit by everyone at once
            Bukkit.getScheduler().runTaskLater(this, () -> {
                if (!p.isOnline()) return;
                String no = moveForDuel(p, target.id());
                if (no != null) s.sendMessage("§c" + p.getName() + " stays: " + no + ".");
            }, 1 + delay++ * 4L);
        }
        s.sendMessage("§7Sending §f" + (who.size() - left) + "§7 to §f" + target.id() + "§7." + (left > 0 ? " §f" + left + "§7 can't be moved (older than 1.20.5)." : ""));
    }

    // ------------------------------------------------------------------ called by CMCPvP (by name: don't rename)
    /** Moves a player for a duel, still logged in. Null when sent, otherwise why not. */
    public String sendForMatch(Player p, String region) { return moveForDuel(p, region); }

    /** The secret that signs transfers, for pairing servers. */
    public String pairingSecret(boolean make) { return secret == null || secret.length() < 32 ? null : secret; }

    /** Takes the main server's secret. True when it changed. Safe from any thread. */
    public boolean adoptSecret(String s) {
        if (s == null || s.length() < 32 || s.equals(secret) || broken) return false;
        if (!Bukkit.isPrimaryThread()) { Bukkit.getScheduler().runTask(this, () -> adoptSecret(s)); return true; }
        cfg.set("secret", s);
        saveConfig();
        load();
        if (s.equals(secret)) { getLogger().info("Transfer secret updated by pairing: moves between the servers are signed the same way now."); return true; }
        return false; // a secret built into this jar wins
    }

    /** The network's servers from CMCPvP's control center: fills in what config.yml doesn't set itself. */
    public void adoptRegions(List<Map<String, Object>> list, String self) {
        if (!Bukkit.isPrimaryThread()) { Bukkit.getScheduler().runTask(this, () -> adoptRegions(list, self)); return; }
        YamlConfiguration y = new YamlConfiguration();
        y.options().setHeader(List.of("Servers from CMCPvP's control center. Written automatically: change them there, or in config.yml (which wins)."));
        y.set("self", self);
        if (adoptedFile.exists()) {
            YamlConfiguration was = YamlConfiguration.loadConfiguration(adoptedFile);
            if (was.getBoolean("sure") && self != null && self.equalsIgnoreCase(was.getString("self"))) y.set("sure", true);
        }
        for (Map<String, Object> m : list) {
            String id = String.valueOf(m.get("id")).toLowerCase(Locale.ROOT), address = m.get("address") == null ? "" : m.get("address").toString().trim();
            if (!id.matches("[a-z0-9_-]{1,16}")) continue;
            String host = address;
            int port = 25565, c = address.lastIndexOf(':');
            if (c > 0) try { port = Integer.parseInt(address.substring(c + 1)); host = address.substring(0, c); } catch (NumberFormatException ignored) {}
            if (port < 1 || port > 65535) continue;
            y.set("regions." + id + ".name", m.get("name") == null ? id : m.get("name").toString());
            y.set("regions." + id + ".host", host);
            y.set("regions." + id + ".port", port);
            y.set("regions." + id + ".continents", m.get("continents"));
            y.set("regions." + id + ".countries", m.get("countries"));
        }
        try {
            if (adoptedFile.exists() && Files.readString(adoptedFile.toPath()).equals(y.saveToString())) return;
            y.save(adoptedFile);
        } catch (IOException e) {
            getLogger().warning("Could not save " + adoptedFile.getName() + ": " + e.getMessage());
            return;
        }
        load();
        getLogger().info("Servers from CMCPvP: " + String.join(", ", regions.keySet()) + ". This server: " + thisServer + ".");
    }

    /** CMCPvP called every address in the list and this one answered as itself: no doubt left about which server this is. */
    public void confirmSelf(String id) {
        if (!Bukkit.isPrimaryThread()) { Bukkit.getScheduler().runTask(this, () -> confirmSelf(id)); return; }
        if (!adoptedFile.exists()) return;
        YamlConfiguration y = YamlConfiguration.loadConfiguration(adoptedFile);
        if (y.getBoolean("sure") && id.equalsIgnoreCase(y.getString("self"))) return;
        y.set("self", id);
        y.set("sure", true);
        try { y.save(adoptedFile); } catch (IOException e) { getLogger().warning("Could not save " + adoptedFile.getName() + ": " + e.getMessage()); return; }
        load();
        getLogger().info("Checked: this server is '" + thisServer + "'.");
    }

    /** Adds the servers CMCPvP told us about. Returns this server's id there, or null. */
    private String adoptedRegions() {
        adoptedSure = false;
        if (!adoptedFile.exists()) return null;
        YamlConfiguration y = YamlConfiguration.loadConfiguration(adoptedFile);
        ConfigurationSection rs = y.getConfigurationSection("regions");
        if (rs != null) for (String id : rs.getKeys(false)) {
            String h = rs.getString(id + ".host", "");
            int port = rs.getInt(id + ".port", 25565);
            Region r = regions.get(id);
            if (r == null) {
                double[] at = Places.location(id, "");
                regions.put(id, new Region(id, rs.getString(id + ".name", id), h, port, "", upper(rs.getStringList(id + ".continents")), upper(rs.getStringList(id + ".countries")), at[0], at[1]));
            } else if (!hasHost(r) && !h.isEmpty()) regions.put(id, r.withHost(h, port));
        }
        String self = y.getString("self");
        adoptedSure = y.getBoolean("sure");
        return self == null ? null : self.toLowerCase(Locale.ROOT);
    }

    private boolean admin(CommandSender s, String[] a) {
        String sub = a.length == 0 ? "status" : a[0].toLowerCase(Locale.ROOT);
        switch (sub) {
            case "reload" -> {
                boolean ok = load();
                s.sendMessage(ok ? "§aGeoSender reloaded. §7Changes under login and network need a restart." : broken ? "§cconfig.yml has a mistake in it, so nothing was changed. See console." : "§cGeoSender reloaded with errors, routing is off. See console.");
            }
            case "send" -> sendCommand(s, a);
            case "lookup" -> {
                Player t = a.length > 1 ? Bukkit.getPlayerExact(a[1]) : null;
                if (t == null) { s.sendMessage("§7Usage: /geosender lookup <online player>"); return true; }
                InetSocketAddress ad = t.getAddress();
                GeoDatabase.Place pl = ad == null ? null : geo.lookup(ad.getAddress());
                Region r = bestFor(t.getUniqueId(), pl);
                String ms = regions.keySet().stream().filter(id -> pingOf(t.getUniqueId(), id, pl) >= 0).map(id -> id + " " + pingOf(t.getUniqueId(), id, pl) + " ms").collect(Collectors.joining(", "));
                if (!ms.isEmpty()) s.sendMessage("§7" + t.getName() + "'s measured ping: §f" + ms);
                s.sendMessage("§7" + t.getName() + ": §f" + (pl == null ? "unknown" : pl.country() + " / " + pl.continent())
                        + "§7 → §f" + (r == null ? "stays" : r.id()) + "§7, preference §f" + Objects.requireNonNullElse(pref(t.getUniqueId()), "auto")
                        + "§7, client " + (canTransfer(t) ? "§fcan be moved" : "§ftoo old to move"));
            }
            case "check" -> {
                if (a.length < 2 || !a[1].matches("[0-9.]{7,15}|[0-9a-fA-F:.]*:[0-9a-fA-F:.]*")) { s.sendMessage("§7Usage: /geosender check <ip>"); return true; }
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
                    s.sendMessage("§7- §f" + r.id() + "§7 (" + r.name() + "): " + (r.id().equals(thisServer) ? "§fthis server" : hasHost(r) ? health.describe(r.id()) + (health.isUp(r.id()) && closed(r) != null ? " §c" + closed(r) : "") : "§cno host set"));
                s.sendMessage("§7Since the start: §f" + movedOut + "§7 sent, §f" + arrivedHere + "§7 arrived, §f" + cameBack + "§7 came straight back.");
                if (!getServer().isAcceptingTransfers()) s.sendMessage("§caccepts-transfers is false in server.properties: nobody can be sent to this server.");
                s.sendMessage("§8IP geolocation by DB-IP (db-ip.com), CC BY 4.0.");
            }
        }
        return true;
    }

    @Override
    public List<String> onTabComplete(CommandSender s, Command cmd, String alias, String[] a) {
        if (cmd.getName().equalsIgnoreCase("geosender") && a.length > 1 && s.hasPermission("geosender.admin")) {
            List<String> o = new ArrayList<>();
            String sub = a[0].toLowerCase(Locale.ROOT);
            if (sub.equals("login") && a.length == 2) o.addAll(List.of("unregister", "logout", "import"));
            else if (sub.equals("send") && a.length == 3) o.addAll(regions.keySet());
            else if (a.length == 2 && (sub.equals("send") || sub.equals("lookup")) || sub.equals("login") && a.length == 3) Bukkit.getOnlinePlayers().forEach(p -> o.add(p.getName()));
            if (sub.equals("send") && a.length == 2) o.add("all");
            return o.stream().filter(x -> x.toLowerCase(Locale.ROOT).startsWith(a[a.length - 1].toLowerCase(Locale.ROOT))).toList();
        }
        if (a.length != 1 || !cmd.getName().equalsIgnoreCase("region") && !cmd.getName().equalsIgnoreCase("geosender")) return List.of(); // never suggest anything for passwords
        List<String> opts = cmd.getName().equalsIgnoreCase("region")
                ? new ArrayList<>(regions.keySet()) : new ArrayList<>(List.of("status", "reload", "lookup", "check", "send", "login"));
        if (cmd.getName().equalsIgnoreCase("region")) opts.add("auto");
        return opts.stream().filter(o -> o.startsWith(a[0].toLowerCase(Locale.ROOT))).toList();
    }

    // ------------------------------------------------------------------ messages
    private void say(Player p, String key, TagResolver... tags) {
        String prefix = cfg.getString("messages.prefix", "");
        String body = cfg.getString("messages." + key); // falls back to the text in the jar for keys an older config.yml lacks
        if (body == null || body.isEmpty()) return;
        p.sendMessage(mm.deserialize(prefix + body, tags));
    }
}
