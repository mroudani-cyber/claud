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

    record Remote(UUID uuid, String name, String server, String display, int ping) {}

    private final JavaPlugin plugin;
    private final String server;
    private final ExecutorService io = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "GeoSender-network");
        t.setDaemon(true);
        return t;
    });
    private HikariDataSource ds;
    private String players, msgs;
    private TabPackets tab;
    private volatile Map<UUID, Remote> remote = Map.of();
    private final Map<UUID, Remote> shown = new HashMap<>();       // fake tab entries on our clients, by fake id
    private final Map<UUID, String> lastPartner = new ConcurrentHashMap<>();
    private volatile long lastId;
    private final List<BukkitTask> tasks = new ArrayList<>();
    private String tagFormat, chatFormat, msgTo, msgFrom, notOnline;

    public Network(JavaPlugin plugin, String thisServer) {
        this.plugin = plugin;
        this.server = thisServer;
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
                try (ResultSet r = s.executeQuery("SELECT COALESCE(MAX(id),0) FROM " + msgs)) {
                    lastId = r.next() ? r.getLong(1) : 0;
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
        tasks.add(Bukkit.getScheduler().runTaskTimer(plugin, () -> io.execute(this::poll), 20L, 5L));
        tasks.add(Bukkit.getScheduler().runTaskTimer(plugin, () -> io.execute(this::cleanup), 20L * 60, 20L * 300));
        plugin.getLogger().info("Network is ON: shared tab, chat, /msg and /list with every server on the same database.");
        return true;
    }

    public void disable() {
        tasks.forEach(BukkitTask::cancel);
        HandlerList.unregisterAll(this);
        if (ds != null) {
            try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement("DELETE FROM " + players + " WHERE server=?")) {
                ps.setString(1, server);
                ps.executeUpdate();
            } catch (SQLException ignored) {
            }
            ds.close();
        }
        io.shutdown();
    }

    private Component tag(String srv) {
        return MM.deserialize(tagFormat, Placeholder.unparsed("server", srv.toUpperCase(Locale.ROOT)));
    }

    // ------------------------------------------------------------------ presence + tab
    private void presence() {
        List<Object[]> rows = new ArrayList<>();
        for (Player p : Bukkit.getOnlinePlayers()) {
            Component name = p.playerListName();
            rows.add(new Object[]{p.getUniqueId().toString(), p.getName(), GSON.serialize(name), Math.max(0, p.getPing())});
        }
        Set<UUID> local = new HashSet<>();
        for (Player p : Bukkit.getOnlinePlayers()) local.add(p.getUniqueId());
        io.execute(() -> {
            long now = System.currentTimeMillis();
            Map<UUID, Remote> got = new LinkedHashMap<>();
            try (Connection c = ds.getConnection()) {
                try (PreparedStatement ps = c.prepareStatement("INSERT INTO " + players + " (uuid,name,server,display,ping,seen) VALUES (?,?,?,?,?,?)"
                        + " ON DUPLICATE KEY UPDATE name=VALUES(name), server=VALUES(server), display=VALUES(display), ping=VALUES(ping), seen=VALUES(seen)")) {
                    for (Object[] r : rows) {
                        ps.setString(1, (String) r[0]);
                        ps.setString(2, (String) r[1]);
                        ps.setString(3, server);
                        ps.setString(4, (String) r[2]);
                        ps.setInt(5, (Integer) r[3]);
                        ps.setLong(6, now);
                        ps.addBatch();
                    }
                    if (!rows.isEmpty()) ps.executeBatch();
                }
                try (PreparedStatement ps = c.prepareStatement("SELECT uuid,name,server,display,ping FROM " + players + " WHERE server<>? AND seen>? ORDER BY server, name")) {
                    ps.setString(1, server);
                    ps.setLong(2, now - STALE_MS);
                    try (ResultSet r = ps.executeQuery()) {
                        while (r.next()) {
                            UUID u = UUID.fromString(r.getString(1));
                            if (local.contains(u)) continue; // they are here now
                            got.put(u, new Remote(u, r.getString(2), r.getString(3), r.getString(4), r.getInt(5)));
                        }
                    }
                }
            } catch (Exception e) {
                return; // database hiccup: keep the last view
            }
            remote = got;
            Bukkit.getScheduler().runTask(plugin, this::syncTab);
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
        for (Remote r : remote.values()) want.put(fakeId(r.uuid()), r);
        List<UUID> gone = new ArrayList<>();
        for (UUID id : shown.keySet()) if (!want.containsKey(id)) gone.add(id);
        List<TabPackets.Fake> add = new ArrayList<>();
        for (Map.Entry<UUID, Remote> e : want.entrySet()) {
            Remote old = shown.get(e.getKey());
            Remote now = e.getValue();
            if (old == null || !java.util.Objects.equals(old.display(), now.display()) || !old.server().equals(now.server()) || !old.name().equals(now.name()))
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

    @EventHandler(priority = EventPriority.MONITOR)
    public void onJoin(PlayerJoinEvent e) {
        Player p = e.getPlayer();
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
        String id = e.getPlayer().getUniqueId().toString();
        lastPartner.remove(e.getPlayer().getUniqueId());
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
        Player p = e.getPlayer();
        // private chats (CMCPvP's per-mode or pool chat) reach only part of this server: never share them
        int online = Bukkit.getOnlinePlayers().size();
        long seeing = e.viewers().stream().filter(v -> v instanceof Player).count();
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
                    "INSERT INTO " + msgs + " (server,kind,sender,target,body,sent) VALUES (?,?,?,?,?,?)")) {
                ps.setString(1, server);
                ps.setString(2, kind);
                ps.setString(3, sender);
                ps.setString(4, target);
                ps.setString(5, body);
                ps.setLong(6, System.currentTimeMillis());
                ps.executeUpdate();
            } catch (SQLException ignored) {
            }
        });
    }

    private void poll() {
        List<Object[]> got = new ArrayList<>();
        try (Connection c = ds.getConnection(); PreparedStatement ps = c.prepareStatement(
                "SELECT id,server,kind,sender,target,body FROM " + msgs + " WHERE id>? ORDER BY id LIMIT 300")) {
            ps.setLong(1, lastId);
            try (ResultSet r = ps.executeQuery()) {
                while (r.next()) {
                    lastId = r.getLong(1);
                    if (server.equals(r.getString(2))) continue;
                    got.add(new Object[]{r.getString(2), r.getString(3), r.getString(4), r.getString(5), r.getString(6)});
                }
            }
        } catch (Exception e) {
            return;
        }
        if (got.isEmpty()) return;
        Bukkit.getScheduler().runTask(plugin, () -> {
            for (Object[] m : got) deliver((String) m[0], (String) m[1], (String) m[2], (String) m[3], (String) m[4]);
        });
    }

    private void deliver(String from, String kind, String sender, String target, String body) {
        Component msg;
        try {
            msg = GSON.deserialize(body);
        } catch (Exception e) {
            return;
        }
        if (kind.equals("chat")) {
            Component line = MM.deserialize(chatFormat, Placeholder.component("tag", tag(from)), Placeholder.component("message", msg));
            for (Player p : Bukkit.getOnlinePlayers()) p.sendMessage(line);
            Bukkit.getConsoleSender().sendMessage(line);
        } else if (kind.equals("pm") && target != null) {
            Player to = Bukkit.getPlayerExact(target);
            if (to == null) return;
            to.sendMessage(MM.deserialize(msgFrom, Placeholder.unparsed("name", sender), Placeholder.component("tag", tag(from)), Placeholder.component("message", msg)));
            lastPartner.put(to.getUniqueId(), sender);
        }
    }

    private Remote remoteNamed(String name) {
        for (Remote r : remote.values()) if (r.name().equalsIgnoreCase(name)) return r;
        return null;
    }

    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void onCommand(PlayerCommandPreprocessEvent e) {
        String[] a = e.getMessage().substring(1).split(" ", 3);
        String cmd = a[0].toLowerCase(Locale.ROOT);
        if (cmd.contains(":")) cmd = cmd.substring(cmd.indexOf(':') + 1);
        Player p = e.getPlayer();
        switch (cmd) {
            case "msg", "tell", "w", "m", "whisper", "pm", "message" -> {
                if (a.length < 3 || Bukkit.getPlayerExact(a[1]) != null) return; // local player: the normal command handles it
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
        for (Player o : Bukkit.getOnlinePlayers()) if (p.canSee(o)) here.add(o.getName());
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
            long now = System.currentTimeMillis();
            s.executeUpdate("DELETE FROM " + msgs + " WHERE sent<" + (now - 600_000));
            s.executeUpdate("DELETE FROM " + players + " WHERE seen<" + (now - 120_000));
        } catch (SQLException ignored) {
        }
    }
}
