package net.cmcpvp.geosender.net;

import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import io.papermc.paper.event.player.AsyncChatEvent;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.logging.Level;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.minimessage.MiniMessage;
import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.HandlerList;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

/**
 * One network across every CMCPVP server, through the shared MySQL: players on the other servers in the tab list,
 * shared chat, /msg and /r across servers, and a network /list. Adding a server (US...) needs nothing more than
 * this plugin with the same database.
 */
public final class Network implements Listener {
    private static final MiniMessage MM = MiniMessage.miniMessage();
    private static final GsonComponentSerializer GSON = GsonComponentSerializer.gson();
    private static final long STALE_MS = 10_000;
    /** The database's own clock, so servers whose clocks differ still see each other. */
    private static final String DB_NOW = "CAST(UNIX_TIMESTAMP(NOW(3))*1000 AS UNSIGNED)";

    record Remote(UUID uuid, String name, String server, String display, int ping) {}

    private final JavaPlugin plugin;
    private volatile String server;
    private final ExecutorService io = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "GeoSender-network");
        t.setDaemon(true);
        return t;
    });
    private HikariDataSource ds;
    private String players, msgs, servers, prefs, pings;
    private TabPackets tab;
    private volatile Map<UUID, Remote> remote = Map.of();
    private final Map<UUID, Remote> shown = new HashMap<>();       // fake tab entries on our clients, by fake id
    private final Map<UUID, String> lastPartner = new ConcurrentHashMap<>();
    private volatile long lastId;
    private long firstId;                                              // messages up to here were sent before we started
    private final java.util.LinkedHashSet<Long> read = new java.util.LinkedHashSet<>(); // ids already delivered (network thread)
    private final java.util.concurrent.atomic.AtomicBoolean polling = new java.util.concurrent.atomic.AtomicBoolean(), syncing = new java.util.concurrent.atomic.AtomicBoolean();
    private volatile boolean cmcRuns;                                  // CMCPvP's own network link already does chat, tab, /msg and /duel
    private volatile Set<String> refusing = Set.of();                  // servers that told us they don't accept transfers
    private final List<BukkitTask> tasks = new ArrayList<>();
    private String tagFormat, chatFormat, msgTo, msgFrom, notOnline;

    /** What the network needs from GeoSender itself. */
    public interface Hooks {
        /** Moves the player to that server's region (logged in). Returns null when sent, otherwise why not. */
        String moveTo(Player p, String server);
        boolean loggedIn(Player p);
    }

    private static final long DUEL_MS = 60_000;
    record Invite(String from, String to, String kit, String server, long at) {
        boolean expired() { return System.currentTimeMillis() - at > DUEL_MS; }
    }

    private final Hooks hooks;
    private final Map<UUID, Invite> outgoing = new ConcurrentHashMap<>();             // challenger here -> invite
    private final Map<UUID, Map<String, Invite>> incoming = new ConcurrentHashMap<>(); // target here -> challenger name -> invite
    private final Map<String, Invite> expected = new ConcurrentHashMap<>();           // challenger name (lower) on the way here

    public Network(JavaPlugin plugin, String thisServer, Hooks hooks) {
        this.plugin = plugin;
        this.server = thisServer;
        this.hooks = hooks;
    }

    public boolean enable(ConfigurationSection db, ConfigurationSection cfg) {
        if (db == null || !"MYSQL".equalsIgnoreCase(db.getString("type", "SQLITE"))) {
            plugin.getLogger().warning("Network (shared tab, chat, /msg): off. It needs login.database.type: MYSQL, the same database on every server.");
            return false;
        }
        tagFormat = cfg.getString("tag", "<dark_gray>[<#e3172b><server></#e3172b>]</dark_gray> ");
        chatFormat = cfg.getString("chat", "<tag><message>");
        msgTo = cfg.getString("msg-to", "<#c9c9c9>To <white><name></white> <tag><dark_gray>»</dark_gray> <white><message>");
        msgFrom = cfg.getString("msg-from", "<#c9c9c9>From <white><name></white> <tag><dark_gray>»</dark_gray> <white><message>");
        notOnline = cfg.getString("not-online", "<#ff4f4f><name> is not online on any server.");
        String prefix = db.getString("table-prefix", "geosender_").replaceAll("[^A-Za-z0-9_]", "");
        players = prefix + "net_players";
        msgs = prefix + "net_msgs";
        servers = prefix + "net_servers";
        prefs = prefix + "net_prefs";
        pings = prefix + "net_pings";
        try {
            HikariConfig h = new HikariConfig();
            h.setPoolName("GeoSender-network");
            h.setDriverClassName("com.mysql.cj.jdbc.Driver");
            h.setJdbcUrl("jdbc:mysql://" + db.getString("host", "localhost") + ":" + db.getInt("port", 3306) + "/" + db.getString("name", "minecraft")
                    + "?useSSL=" + db.getBoolean("ssl", false) + "&allowPublicKeyRetrieval=true&characterEncoding=utf8&connectTimeout=5000&socketTimeout=15000");
            h.setUsername(db.getString("user", "root"));
            h.setPassword(db.getString("password", ""));
            h.setMaximumPoolSize(3);
            h.setMinimumIdle(1);
            h.setMaxLifetime(25 * 60_000L);
            h.setKeepaliveTime(5 * 60_000L);
            h.setConnectionTimeout(8000);
            ds = new HikariDataSource(h);
            try (Connection c = ds.getConnection(); Statement s = c.createStatement()) {
                s.executeUpdate("CREATE TABLE IF NOT EXISTS " + players + " (uuid CHAR(36) PRIMARY KEY, name VARCHAR(16) NOT NULL,"
                        + " server VARCHAR(16) NOT NULL, display TEXT, ping INT NOT NULL DEFAULT 0, seen BIGINT NOT NULL, KEY (seen)) CHARACTER SET utf8mb4");
                s.executeUpdate("CREATE TABLE IF NOT EXISTS " + msgs + " (id BIGINT AUTO_INCREMENT PRIMARY KEY, server VARCHAR(16) NOT NULL,"
                        + " kind VARCHAR(8) NOT NULL, sender VARCHAR(16), target VARCHAR(16), body MEDIUMTEXT NOT NULL, sent BIGINT NOT NULL, KEY (sent)) CHARACTER SET utf8mb4");
                s.executeUpdate("CREATE TABLE IF NOT EXISTS " + servers + " (id VARCHAR(16) PRIMARY KEY, transfers TINYINT NOT NULL, seen BIGINT NOT NULL) CHARACTER SET utf8mb4");
                s.executeUpdate("CREATE TABLE IF NOT EXISTS " + prefs + " (uuid CHAR(36) PRIMARY KEY, region VARCHAR(16) NOT NULL) CHARACTER SET utf8mb4");
                s.executeUpdate("CREATE TABLE IF NOT EXISTS " + pings + " (uuid CHAR(36) NOT NULL, region VARCHAR(16) NOT NULL, ping INT NOT NULL, country VARCHAR(2) NOT NULL,"
                        + " seen BIGINT NOT NULL, PRIMARY KEY (uuid, region)) CHARACTER SET utf8mb4");
                try (ResultSet r = s.executeQuery("SELECT COALESCE(MAX(id),0) FROM " + msgs)) {
                    firstId = lastId = r.next() ? r.getLong(1) : 0;
                }
            }
        } catch (Exception e) {
            plugin.getLogger().log(Level.WARNING, "Network: could not open the shared database, network features are off", e);
            if (ds != null) ds.close();
            ds = null;
            return false;
        }
        try {
            tab = new TabPackets();
        } catch (Throwable t) {
            tab = null;
            plugin.getLogger().warning("Network: players from other servers can't be shown in tab on this server version (" + t + "). Chat and /msg still work.");
        }
        Bukkit.getPluginManager().registerEvents(this, plugin);
        tasks.add(Bukkit.getScheduler().runTaskTimer(plugin, this::presence, 20L, 40L));
        tasks.add(Bukkit.getScheduler().runTaskTimer(plugin, this::pollSoon, 20L, 5L));
        tasks.add(Bukkit.getScheduler().runTaskTimer(plugin, () -> io.execute(this::cleanup), 20L * 60, 20L * 300));
        plugin.getLogger().info("Network is ON: shared tab, chat, /msg and /list with every server on the same database.");
        return true;
    }

    public void disable() {
        tasks.forEach(BukkitTask::cancel);
        HandlerList.unregisterAll(this);
        io.shutdown(); // first let what is queued finish, or it would put our players back after the clean-up below
        try { io.awaitTermination(2, java.util.concurrent.TimeUnit.SECONDS); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
        if (ds != null) {
            try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement("DELETE FROM " + players + " WHERE server=?")) {
                ps.setString(1, server);
                ps.executeUpdate();
            } catch (SQLException ignored) {
            }
            ds.close();
        }
    }

    private Component tag(String srv) {
        return MM.deserialize(tagFormat, Placeholder.unparsed("server", srv.toUpperCase(Locale.ROOT)));
    }

    // ------------------------------------------------------------------ presence + tab
    private void presence() {
        boolean cmc = cmcLinked();
        if (cmc != cmcRuns) {
            cmcRuns = cmc;
            plugin.getLogger().info(cmc ? "Network: CMCPvP links these servers itself, so it does the shared chat, tab, /msg and /duel."
                    : "Network: GeoSender does the shared chat, tab, /msg and /duel.");
        }
        if (!syncing.compareAndSet(false, true)) return; // the database is slow: don't pile up
        boolean transfers = Bukkit.getServer().isAcceptingTransfers();
        List<Object[]> rows = new ArrayList<>();
        for (Player p : Bukkit.getOnlinePlayers()) {
            if (hidden(p)) continue;
            Component name = p.playerListName();
            rows.add(new Object[]{p.getUniqueId().toString(), p.getName(), GSON.serialize(name), Math.max(0, p.getPing())});
        }
        Set<UUID> local = new HashSet<>();
        for (Player p : Bukkit.getOnlinePlayers()) local.add(p.getUniqueId());
        run(syncing, () -> {
            Map<UUID, Remote> got = new LinkedHashMap<>();
            try (Connection c = ds.getConnection()) {
                try (PreparedStatement ps = c.prepareStatement("INSERT INTO " + players + " (uuid,name,server,display,ping,seen) VALUES (?,?,?,?,?," + DB_NOW + ")"
                        + " ON DUPLICATE KEY UPDATE name=VALUES(name), server=VALUES(server), display=VALUES(display), ping=VALUES(ping), seen=VALUES(seen)")) {
                    for (Object[] r : rows) {
                        ps.setString(1, (String) r[0]);
                        ps.setString(2, (String) r[1]);
                        ps.setString(3, server);
                        ps.setString(4, (String) r[2]);
                        ps.setInt(5, (Integer) r[3]);
                        ps.addBatch();
                    }
                    if (!rows.isEmpty()) ps.executeBatch();
                }
                try (PreparedStatement ps = c.prepareStatement("SELECT uuid,name,server,display,ping FROM " + players + " WHERE server<>? AND seen>" + DB_NOW + "-" + STALE_MS + " ORDER BY server, name")) {
                    ps.setString(1, server);
                    try (ResultSet r = ps.executeQuery()) {
                        while (r.next()) {
                            UUID u = UUID.fromString(r.getString(1));
                            if (local.contains(u)) continue; // they are here now
                            got.put(u, new Remote(u, r.getString(2), r.getString(3), r.getString(4), r.getInt(5)));
                        }
                    }
                }
                try (PreparedStatement ps = c.prepareStatement("INSERT INTO " + servers + " (id,transfers,seen) VALUES (?,?," + DB_NOW + ") ON DUPLICATE KEY UPDATE transfers=VALUES(transfers), seen=VALUES(seen)")) {
                    ps.setString(1, server);
                    ps.setInt(2, transfers ? 1 : 0);
                    ps.executeUpdate();
                }
                Set<String> no = new HashSet<>();
                try (Statement st = c.createStatement(); ResultSet r = st.executeQuery("SELECT id FROM " + servers + " WHERE transfers=0 AND seen>" + DB_NOW + "-" + STALE_MS)) {
                    while (r.next()) no.add(r.getString(1));
                }
                refusing = no;
            } catch (Exception e) {
                return; // database hiccup: keep the last view
            }
            remote = got;
            Bukkit.getScheduler().runTask(plugin, this::syncTab);
        });
    }

    /** Runs on the network thread and frees the flag afterwards, whatever happens. */
    private void run(java.util.concurrent.atomic.AtomicBoolean flag, Runnable work) {
        try {
            io.execute(() -> { try { work.run(); } finally { flag.set(false); } });
        } catch (java.util.concurrent.RejectedExecutionException e) {
            flag.set(false);
        }
    }

    /** Not logged in yet (it may not even be them), or vanished staff: the other servers must not see them. */
    private boolean hidden(Player p) {
        if (!hooks.loggedIn(p)) return true;
        for (org.bukkit.metadata.MetadataValue v : p.getMetadata("vanished")) if (v.asBoolean()) return true;
        return false;
    }

    private Player here(String name) {
        Player p = Bukkit.getPlayerExact(name);
        return p != null && hooks.loggedIn(p) ? p : null;
    }

    /** True while CMCPvP's control center reaches at least one other server: it then shares chat and tab on its own. */
    private boolean cmcLinked() {
        try {
            Object cmc = cmc();
            Object center = cmc == null ? null : cmc.getClass().getMethod("netCenter").invoke(cmc);
            Object bus = center == null ? null : center.getClass().getMethod("bus").invoke(center);
            if (bus == null) return false;
            for (Object id : (java.util.Collection<?>) center.getClass().getMethod("peers").invoke(center))
                if (Boolean.TRUE.equals(bus.getClass().getMethod("isUp", String.class).invoke(bus, id))) return true;
        } catch (ReflectiveOperationException | RuntimeException ignored) {
            // an older CMCPvP without its own network
        }
        return false;
    }

    /** That server is up but has accepts-transfers=false: anyone sent there would be kicked. */
    public boolean refuses(String srv) { return refusing.contains(srv); }

    // ------------------------------------------------------------------ the /region choice, the same on every server
    /** Blocking. "" = automatic, null = could not ask. */
    public String loadPref(UUID id) {
        try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement("SELECT region FROM " + prefs + " WHERE uuid=?")) {
            ps.setString(1, id.toString());
            try (ResultSet r = ps.executeQuery()) { return r.next() ? r.getString(1) : ""; }
        } catch (SQLException e) {
            return null;
        }
    }

    /** This server turned out to be another region than the config said. */
    public void server(String id) { server = id; }

    /** One player's real ping on one region, measured while they were in that country. */
    public record Ping(UUID uuid, String region, int ms, String country) {}

    /** The pings measured in the last 30 days. Blocking. */
    public List<Ping> loadPings(UUID id) {
        List<Ping> out = new ArrayList<>();
        try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement("SELECT region,ping,country FROM " + pings + " WHERE uuid=? AND seen>" + DB_NOW + "-2592000000")) {
            ps.setString(1, id.toString());
            try (ResultSet r = ps.executeQuery()) { while (r.next()) out.add(new Ping(id, r.getString(1), r.getInt(2), r.getString(3))); }
        } catch (SQLException ignored) { // they are sent by country then
        }
        return out;
    }

    /** Mixed into the ping from before, so one bad evening doesn't change where someone plays. */
    public void savePings(List<Ping> list) {
        if (list.isEmpty() || io.isShutdown()) return;
        io.execute(() -> {
            try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement("INSERT INTO " + pings + " (uuid,region,ping,country,seen) VALUES (?,?,?,?," + DB_NOW + ")"
                    + " ON DUPLICATE KEY UPDATE ping=IF(country=VALUES(country),ROUND((ping*3+VALUES(ping))/4),VALUES(ping)), country=VALUES(country), seen=VALUES(seen)")) {
                for (Ping p : list) {
                    ps.setString(1, p.uuid().toString());
                    ps.setString(2, p.region());
                    ps.setInt(3, p.ms());
                    ps.setString(4, p.country());
                    ps.addBatch();
                }
                ps.executeBatch();
            } catch (SQLException ignored) { // the next minute tries again
            }
        });
    }

    public void savePref(UUID id, String region) {
        io.execute(() -> {
            String sql = region == null ? "DELETE FROM " + prefs + " WHERE uuid=?" : "REPLACE INTO " + prefs + " (uuid,region) VALUES (?,?)";
            try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement(sql)) {
                ps.setString(1, id.toString());
                if (region != null) ps.setString(2, region);
                ps.executeUpdate();
            } catch (SQLException e) {
                plugin.getLogger().warning("Could not share a /region choice with the other servers: " + e.getMessage());
            }
        });
    }

    private static UUID fakeId(UUID real) {
        return UUID.nameUUIDFromBytes(("cmcpvp-net:" + real).getBytes(StandardCharsets.UTF_8));
    }

    private TabPackets.Fake fake(Remote r) {
        Component name;
        try {
            name = r.display() == null ? Component.text(r.name()) : GSON.deserialize(r.display());
        } catch (Exception e) {
            name = Component.text(r.name());
        }
        return new TabPackets.Fake(fakeId(r.uuid()), r.name(), tag(r.server()).append(name), r.ping());
    }

    private void syncTab() {
        if (tab == null) return;
        Map<UUID, Remote> want = new HashMap<>();
        if (!cmcRuns) for (Remote r : remote.values()) want.put(fakeId(r.uuid()), r);
        List<UUID> gone = new ArrayList<>();
        for (UUID id : shown.keySet()) if (!want.containsKey(id)) gone.add(id);
        List<TabPackets.Fake> add = new ArrayList<>();
        for (Map.Entry<UUID, Remote> e : want.entrySet()) {
            Remote old = shown.get(e.getKey());
            Remote now = e.getValue();
            if (old == null || !java.util.Objects.equals(old.display(), now.display()) || !old.server().equals(now.server()) || !old.name().equals(now.name()) || bars(old.ping()) != bars(now.ping()))
                add.add(fake(now));
        }
        if (gone.isEmpty() && add.isEmpty()) return;
        try {
            Object rem = gone.isEmpty() ? null : tab.removePacket(gone);
            Object put = add.isEmpty() ? null : tab.addPacket(add);
            for (Player p : Bukkit.getOnlinePlayers()) {
                if (rem != null) tab.send(p, rem);
                if (put != null) tab.send(p, put);
            }
        } catch (Throwable t) {
            plugin.getLogger().warning("Network: tab entries for other servers are off (" + t + ").");
            tab = null;
            return;
        }
        gone.forEach(shown::remove);
        shown.putAll(want);
    }

    /** The five steps of the ping icon in tab. */
    private static int bars(int ping) { return ping < 150 ? 5 : ping < 300 ? 4 : ping < 600 ? 3 : ping < 1000 ? 2 : 1; }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onJoin(PlayerJoinEvent e) {
        if (net.cmcpvp.geosender.Bots.is(e.getPlayer())) return;
        Player p = e.getPlayer();
        Invite inv = expected.remove(p.getName().toLowerCase(Locale.ROOT));
        if (inv != null && System.currentTimeMillis() - inv.at() < 120_000) startWhenReady(p, inv, 0);
        Bukkit.getScheduler().runTaskLater(plugin, () -> {
            if (tab == null || !p.isOnline() || shown.isEmpty()) return;
            try {
                List<TabPackets.Fake> all = new ArrayList<>();
                for (Remote r : shown.values()) all.add(fake(r));
                tab.send(p, tab.addPacket(all));
            } catch (Throwable ignored) {
            }
        }, 10L);
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        if (net.cmcpvp.geosender.Bots.is(e.getPlayer())) return;
        String id = e.getPlayer().getUniqueId().toString();
        lastPartner.remove(e.getPlayer().getUniqueId());
        outgoing.remove(e.getPlayer().getUniqueId());
        incoming.remove(e.getPlayer().getUniqueId());
        io.execute(() -> {
            try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement("DELETE FROM " + players + " WHERE uuid=? AND server=?")) {
                ps.setString(1, id);
                ps.setString(2, server);
                ps.executeUpdate();
            } catch (SQLException ignored) {
            }
        });
    }

    // ------------------------------------------------------------------ chat, /msg, /r
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onChat(AsyncChatEvent e) {
        if (cmcRuns) return;
        Player p = e.getPlayer();
        // private chats (CMCPvP's per-mode or pool chat) reach only part of this server: never share them
        // (players still at the login screen don't count, they never see chat)
        long online = Bukkit.getOnlinePlayers().stream().filter(hooks::loggedIn).count();
        long seeing = e.viewers().stream().filter(v -> v instanceof Player q && hooks.loggedIn(q)).count();
        if (online > 1 && seeing * 4 < online * 3) return;
        Component shownHere;
        try {
            shownHere = e.renderer().render(p, p.displayName(), e.message(), p);
        } catch (Exception ex) {
            shownHere = Component.text("<").append(p.displayName()).append(Component.text("> ")).append(e.message());
        }
        insert("chat", p.getName(), null, GSON.serialize(shownHere));
    }

    private void insert(String kind, String sender, String target, String body) {
        io.execute(() -> {
            try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement(
                    "INSERT INTO " + msgs + " (server,kind,sender,target,body,sent) VALUES (?,?,?,?,?," + DB_NOW + ")")) {
                ps.setString(1, server);
                ps.setString(2, kind);
                ps.setString(3, sender);
                ps.setString(4, target);
                ps.setString(5, body);
                ps.executeUpdate();
            } catch (SQLException e) {
                plugin.getLogger().warning("Network: a " + kind + " message was not sent: " + e.getMessage());
            }
        });
    }

    private void pollSoon() {
        if (polling.compareAndSet(false, true)) run(polling, this::poll);
    }

    private void poll() {
        List<Object[]> got = new ArrayList<>();
        try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement(
                "SELECT id,server,kind,sender,target,body FROM " + msgs + " WHERE id>? ORDER BY id LIMIT 300")) {
            ps.setLong(1, Math.max(firstId, lastId - 50)); // look back a little: two servers can finish writing out of order
            try (ResultSet r = ps.executeQuery()) {
                while (r.next()) {
                    long id = r.getLong(1);
                    lastId = Math.max(lastId, id);
                    if (!read.add(id)) continue;
                    if (server.equals(r.getString(2))) continue;
                    got.add(new Object[]{r.getString(2), r.getString(3), r.getString(4), r.getString(5), r.getString(6)});
                }
            }
        } catch (Exception e) {
            return;
        }
        while (read.size() > 1000) read.remove(read.iterator().next());
        if (got.isEmpty()) return;
        Bukkit.getScheduler().runTask(plugin, () -> {
            for (Object[] m : got) deliver((String) m[0], (String) m[1], (String) m[2], (String) m[3], (String) m[4]);
        });
    }

    private void deliver(String from, String kind, String sender, String target, String body) {
        if (kind.startsWith("duel")) { duelMessage(from, kind, sender, target, body); return; }
        Component msg;
        try {
            msg = GSON.deserialize(body);
        } catch (Exception e) {
            return;
        }
        if (kind.equals("chat")) {
            Component line = MM.deserialize(chatFormat, Placeholder.component("tag", tag(from)), Placeholder.component("message", msg));
            if (cmcRuns) return;
            for (Player p : Bukkit.getOnlinePlayers()) if (hooks.loggedIn(p)) p.sendMessage(line);
            Bukkit.getConsoleSender().sendMessage(line);
        } else if (kind.equals("pm") && target != null) {
            Player to = here(target);
            if (to == null) return;
            to.sendMessage(MM.deserialize(msgFrom, Placeholder.unparsed("name", sender), Placeholder.component("tag", tag(from)), Placeholder.component("message", msg)));
            lastPartner.put(to.getUniqueId(), sender);
        }
    }

    private Remote remoteNamed(String name) {
        for (Remote r : remote.values()) if (r.name().equalsIgnoreCase(name)) return r;
        return null;
    }

    /** After chat filters and mutes, so a muted player can't get around them with a message to another server. */
    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onCommand(PlayerCommandPreprocessEvent e) {
        if (cmcRuns) return;
        String[] a = e.getMessage().substring(1).split(" ", 3);
        String cmd = a[0].toLowerCase(Locale.ROOT);
        if (cmd.contains(":")) cmd = cmd.substring(cmd.indexOf(':') + 1);
        Player p = e.getPlayer();
        switch (cmd) {
            case "msg", "tell", "w", "m", "whisper", "pm", "message" -> {
                if (a.length < 2) return;
                Player local = Bukkit.getPlayerExact(a[1]);
                if (local != null) { // on this server: the normal command handles it, and /r goes back to them, not to an older chat elsewhere
                    lastPartner.remove(p.getUniqueId());
                    lastPartner.remove(local.getUniqueId());
                    return;
                }
                if (a.length < 3) return;
                Remote r = remoteNamed(a[1]);
                if (r == null) return;
                e.setCancelled(true);
                privateMessage(p, r, a[2]);
            }
            case "r", "reply" -> {
                String partner = lastPartner.get(p.getUniqueId());
                if (partner == null || Bukkit.getPlayerExact(partner) != null || a.length < 2) return;
                Remote r = remoteNamed(partner);
                e.setCancelled(true);
                if (r == null) {
                    p.sendMessage(MM.deserialize(notOnline, Placeholder.unparsed("name", partner)));
                    return;
                }
                privateMessage(p, r, e.getMessage().substring(e.getMessage().indexOf(' ') + 1));
            }
            case "duel" -> {
                if (a.length < 2) return;
                String[] d = e.getMessage().substring(1).split(" ");
                if ((d[1].equalsIgnoreCase("accept") || d[1].equalsIgnoreCase("deny")) && d.length >= 3) {
                    Map<String, Invite> mine = incoming.get(p.getUniqueId());
                    Invite inv = mine == null ? null : mine.get(d[2].toLowerCase(Locale.ROOT));
                    if (inv == null || Bukkit.getPlayerExact(d[2]) != null) return; // a duel on this server: CMCPvP handles it
                    e.setCancelled(true);
                    mine.remove(d[2].toLowerCase(Locale.ROOT));
                    if (inv.expired()) { p.sendMessage(MM.deserialize("<#ff4f4f>That duel request from <name> has expired.", Placeholder.unparsed("name", inv.from()))); return; }
                    if (d[1].equalsIgnoreCase("deny")) {
                        insert("duelno", p.getName(), inv.from(), inv.kit());
                        p.sendMessage(MM.deserialize("<#c9c9c9>Denied the duel from <white><name></white>.", Placeholder.unparsed("name", inv.from())));
                        return;
                    }
                    if (busy(p)) { p.sendMessage(MM.deserialize("<#ff4f4f>Finish what you are doing first, then accept.")); mine.put(d[2].toLowerCase(Locale.ROOT), inv); return; }
                    expected.put(inv.from().toLowerCase(Locale.ROOT), new Invite(inv.from(), p.getName(), inv.kit(), server, System.currentTimeMillis()));
                    insert("duelok", p.getName(), inv.from(), inv.kit());
                    p.sendMessage(MM.deserialize("<#e3172b><b>DUEL</b></#e3172b> <dark_gray>»</dark_gray> <#c9c9c9>Accepted. <white><name></white> is coming to this server, the duel starts when they arrive.",
                            Placeholder.unparsed("name", inv.from())));
                    return;
                }
                if (Bukkit.getPlayerExact(d[1]) != null) return; // local player: CMCPvP's own /duel
                Remote r = remoteNamed(d[1]);
                if (r == null) return;
                e.setCancelled(true);
                challenge(p, r, d.length >= 3 ? d[2] : null);
            }
            case "list", "online", "glist" -> {
                e.setCancelled(true);
                list(p);
            }
            default -> {
            }
        }
    }

    private void privateMessage(Player p, Remote to, String text) {
        Component body = Component.text(text);
        insert("pm", p.getName(), to.name(), GSON.serialize(body));
        p.sendMessage(MM.deserialize(msgTo, Placeholder.unparsed("name", to.name()), Placeholder.component("tag", tag(to.server())), Placeholder.component("message", body)));
        lastPartner.put(p.getUniqueId(), to.name());
    }

    private void list(Player p) {
        Map<String, List<String>> by = new TreeMap<>();
        List<String> here = new ArrayList<>();
        for (Player o : Bukkit.getOnlinePlayers()) if (p.canSee(o) && hooks.loggedIn(o)) here.add(o.getName());
        by.put(server, here);
        for (Remote r : remote.values()) by.computeIfAbsent(r.server(), k -> new ArrayList<>()).add(r.name());
        int total = by.values().stream().mapToInt(List::size).sum();
        p.sendMessage(MM.deserialize("<#e3172b><b>CMCPVP</b></#e3172b> <dark_gray>»</dark_gray> <white>" + total + "</white> <#c9c9c9>online on every server"));
        for (Map.Entry<String, List<String>> en : by.entrySet()) {
            en.getValue().sort(String.CASE_INSENSITIVE_ORDER);
            p.sendMessage(tag(en.getKey()).append(MM.deserialize("<white>" + en.getValue().size() + "</white> <dark_gray>·</dark_gray> <#c9c9c9>"))
                    .append(Component.text(String.join(", ", en.getValue()))));
        }
    }

    private void cleanup() {
        try (Connection c = ds.getConnection(); Statement s = c.createStatement()) {
            s.executeUpdate("DELETE FROM " + msgs + " WHERE sent<" + DB_NOW + "-600000");
            s.executeUpdate("DELETE FROM " + players + " WHERE seen<" + DB_NOW + "-120000");
        } catch (SQLException ignored) {
        }
    }

    // ------------------------------------------------------------------ duels between servers
    private Object cmc() {
        return Bukkit.getPluginManager().getPlugin("CMCPvP");
    }

    @SuppressWarnings("unchecked")
    private List<String> kitIds() {
        try {
            Object km = cmc().getClass().getMethod("kits").invoke(cmc());
            return new ArrayList<>((java.util.Collection<String>) km.getClass().getMethod("ids").invoke(km));
        } catch (Throwable t) {
            return null;
        }
    }

    private String kitId(String asked) {
        List<String> ids = kitIds();
        if (ids == null) return asked.toLowerCase(Locale.ROOT);
        for (String id : ids) if (id.equalsIgnoreCase(asked)) return id;
        return null;
    }

    /** In a match, queue or spectating: CMCPvP's own check, if it has one we can reach. */
    private boolean busy(Player p) {
        try {
            Object m = cmc().getClass().getMethod("matches").invoke(cmc());
            for (String n : List.of("ofPlayer")) {
                try {
                    Object r = m.getClass().getMethod(n, Player.class).invoke(m, p);
                    if (r instanceof Boolean b) return b;
                    return r != null;
                } catch (NoSuchMethodException ignored) {
                }
            }
        } catch (Throwable ignored) {
        }
        return false;
    }

    private void challenge(Player p, Remote r, String kitArg) {
        if (cmc() == null) { p.sendMessage(MM.deserialize("<#ff4f4f>Duels need CMCPvP on this server.")); return; }
        if (kitArg == null) {
            List<String> ids = kitIds();
            Component line = MM.deserialize("<#e3172b><b>DUEL</b></#e3172b> <dark_gray>»</dark_gray> <#c9c9c9><white><name></white> is on <tag><#c9c9c9>pick a kit: ",
                    Placeholder.unparsed("name", r.name()), Placeholder.component("tag", tag(r.server())));
            if (ids != null) for (String id : ids)
                line = line.append(MM.deserialize("<click:run_command:'/duel " + r.name() + " " + id + "'><hover:show_text:'Duel with " + id + "'><white>[" + id + "]</white></hover></click> "));
            p.sendMessage(line);
            return;
        }
        String kit = kitId(kitArg);
        if (kit == null) { p.sendMessage(MM.deserialize("<#ff4f4f>Unknown kit: <kit>", Placeholder.unparsed("kit", kitArg))); return; }
        if (busy(p)) { p.sendMessage(MM.deserialize("<#ff4f4f>Finish what you are doing first.")); return; }
        Invite old = outgoing.get(p.getUniqueId());
        if (old != null && old.to().equalsIgnoreCase(r.name()) && System.currentTimeMillis() - old.at() < 10_000) {
            p.sendMessage(MM.deserialize("<#ff4f4f>You just challenged <name>. Wait for an answer.", Placeholder.unparsed("name", r.name())));
            return;
        }
        outgoing.put(p.getUniqueId(), new Invite(p.getName(), r.name(), kit, r.server(), System.currentTimeMillis()));
        insert("duel", p.getName(), r.name(), kit);
        p.sendMessage(MM.deserialize("<#e3172b><b>DUEL</b></#e3172b> <dark_gray>»</dark_gray> <#c9c9c9>Sent <white><kit></white> to <white><name></white> <tag><#c9c9c9>If they accept, you are moved to their server for the fight.",
                Placeholder.unparsed("kit", kit), Placeholder.unparsed("name", r.name()), Placeholder.component("tag", tag(r.server()))));
    }

    private void duelMessage(String from, String kind, String sender, String target, String kit) {
        if (target == null) return;
        Player p = here(target);
        if (p == null) return;
        switch (kind) {
            case "duel" -> {
                incoming.computeIfAbsent(p.getUniqueId(), k -> new ConcurrentHashMap<>())
                        .put(sender.toLowerCase(Locale.ROOT), new Invite(sender, p.getName(), kit, from, System.currentTimeMillis()));
                p.sendMessage(MM.deserialize("<#e3172b><b>DUEL</b></#e3172b> <dark_gray>»</dark_gray> <white><name></white> <tag><#c9c9c9>wants a <white><kit></white> duel. "
                                + "<click:run_command:'/duel accept <name>'><hover:show_text:'They come to this server and the fight starts'><#e3172b><b>[ACCEPT]</b></#e3172b></hover></click> "
                                + "<click:run_command:'/duel deny <name>'><#c9c9c9>[DENY]</#c9c9c9></click> <dark_gray>(60s)",
                        Placeholder.unparsed("name", sender), Placeholder.unparsed("kit", kit), Placeholder.component("tag", tag(from))));
            }
            case "duelno" -> {
                outgoing.remove(p.getUniqueId());
                p.sendMessage(MM.deserialize("<#ff4f4f><name> denied your duel.", Placeholder.unparsed("name", sender)));
            }
            case "duelok" -> {
                Invite inv = outgoing.remove(p.getUniqueId());
                if (inv == null || !inv.to().equalsIgnoreCase(sender) || inv.expired()) return;
                if (busy(p)) {
                    p.sendMessage(MM.deserialize("<#ff4f4f><name> accepted, but you are busy. Challenge them again when you are free.", Placeholder.unparsed("name", sender)));
                    insert("duelgone", p.getName(), sender, kit);
                    return;
                }
                p.sendMessage(MM.deserialize("<#e3172b><b>DUEL</b></#e3172b> <dark_gray>»</dark_gray> <white><name></white> <#c9c9c9>accepted. Moving you to <tag>",
                        Placeholder.unparsed("name", sender), Placeholder.component("tag", tag(from))));
                String why = hooks.moveTo(p, from);
                if (why != null) {
                    p.sendMessage(MM.deserialize("<#ff4f4f>Could not move you: <why>", Placeholder.unparsed("why", why)));
                    insert("duelgone", p.getName(), sender, kit);
                }
            }
            case "duelgone" -> {
                expected.remove(sender.toLowerCase(Locale.ROOT));
                p.sendMessage(MM.deserialize("<#ff4f4f><name> could not come over, the duel is off.", Placeholder.unparsed("name", sender)));
            }
            default -> {
            }
        }
    }

    /** The challenger arrived: once logged in and both are free, start the duel through CMCPvP. */
    private void startWhenReady(Player p, Invite inv, int tries) {
        Bukkit.getScheduler().runTaskLater(plugin, () -> {
            if (!p.isOnline()) return;
            Player t = Bukkit.getPlayerExact(inv.to());
            if (t == null) { p.sendMessage(MM.deserialize("<#ff4f4f><name> left, the duel is off.", Placeholder.unparsed("name", inv.to()))); return; }
            if (!hooks.loggedIn(p) || busy(t) || busy(p)) {
                if (tries % 20 == 0) plugin.getLogger().info("Network duel waiting: logged in=" + hooks.loggedIn(p) + " busy=" + busy(p) + "/" + busy(t));
                if (tries < 120) startWhenReady(p, inv, tries + 1);
                else p.sendMessage(MM.deserialize("<#ff4f4f>The duel with <name> timed out.", Placeholder.unparsed("name", inv.to())));
                return;
            }
            plugin.getLogger().info("Starting the network duel " + p.getName() + " vs " + t.getName() + " (" + inv.kit() + ").");
            try {
                Object c = cmc();
                Object km = c.getClass().getMethod("kits").invoke(c);
                Object kit = km.getClass().getMethod("get", String.class).invoke(km, inv.kit());
                if (kit == null) { p.sendMessage(MM.deserialize("<#ff4f4f>The kit <kit> is not on this server.", Placeholder.unparsed("kit", inv.kit()))); return; }
                int rounds = (int) kit.getClass().getMethod("rounds").invoke(kit);
                Object dm = c.getClass().getMethod("duels").invoke(c);
                Class<?> arena = Class.forName("net.cmcpvp.arena.Arena", false, c.getClass().getClassLoader());
                dm.getClass().getMethod("send", Player.class, Player.class, kit.getClass(), int.class, arena).invoke(dm, p, t, kit, rounds, null);
                Bukkit.getScheduler().runTaskLater(plugin, () -> {
                    try {
                        if (t.isOnline() && p.isOnline()) dm.getClass().getMethod("accept", Player.class, String.class).invoke(dm, t, p.getName());
                    } catch (Throwable ex) {
                        plugin.getLogger().warning("Network duel accept failed: " + ex);
                    }
                }, 2L);
            } catch (Throwable ex) {
                plugin.getLogger().warning("Network duel could not start: " + ex);
                p.sendMessage(MM.deserialize("<#ff4f4f>The duel could not start here."));
            }
        }, tries == 0 ? 40L : 10L);
    }
}
