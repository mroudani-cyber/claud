package net.cmcpvp.geosender.login;

import io.papermc.paper.event.player.AsyncChatEvent;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.minimessage.MiniMessage;
import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.kyori.adventure.text.minimessage.tag.resolver.TagResolver;
import net.kyori.adventure.title.Title;
import org.bukkit.*;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.entity.TextDisplay;
import org.bukkit.event.Cancellable;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.event.block.BlockPlaceEvent;
import org.bukkit.event.entity.*;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.inventory.InventoryOpenEvent;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.net.InetSocketAddress;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.regex.Pattern;

/**
 * The login system. Every player starts locked; they unlock with /login or /register on the screen in the
 * login build, by a saved session (same IP, recently), or by a verified GeoSender transfer from another region.
 * Until then they can't move, chat, run commands, use items, take or deal damage.
 * Any doubt (database down, error) keeps the player locked: never let someone in by mistake.
 */
public final class Login implements Listener {

    private enum Phase { WAITING, LOGIN, REGISTER, CHECKING, DONE }

    private static final class State {
        volatile Phase phase = Phase.WAITING;
        volatile Store.Account account;
        volatile String status = "";
        int fails;
        long deadline;
        boolean inRoom;
        Location returnTo;
        TextDisplay screen;
        int ticks;
    }

    // ------------------------------------------------------------------ what CMCPvP connects to (by name: don't rename)
    /** CMCPvP sends a new or changed account to the other servers. */
    public static volatile java.util.function.Consumer<Map<String, Object>> SHARE;
    /** Asks the other servers for an account (blocks up to a few seconds), null when nobody has it. */
    public static volatile java.util.function.Function<String, Map<String, Object>> FETCH;
    /** Told on the main thread when a player gets in. CMCPvP holds its join steps back until then. */
    public static volatile java.util.function.Consumer<Player> AFTER_LOGIN;
    private static volatile Login current;

    public static boolean loginOn() { Login l = current; return l != null && l.active; }

    /** Still at the login screen. */
    public static boolean waiting(Player p) { Login l = current; return l != null && l.active && l.states.containsKey(p.getUniqueId()); }

    /** An account from another server. For the same name the OLDER registration wins, so nobody can take a name over by registering it elsewhere. */
    public static String importAccount(Map<String, Object> m) throws Exception {
        Login l = current;
        if (l == null || l.store == null) return "off";
        String name = String.valueOf(m.get("name")), hash = String.valueOf(m.get("hash"));
        long regAt = num(m.get("regAt")), changedAt = Math.max(regAt, num(m.get("changedAt")));
        if (!NAME.matcher(name).matches() || hash.length() < 20 || hash.length() > 255 || regAt <= 0) return "bad";
        Store.Account theirs = new Store.Account(name.toLowerCase(Locale.ROOT), name, hash, null, null, regAt, 0);
        Store.Account ours = l.store.find(name);
        if (ours == null) {
            if (!l.store.create(theirs)) return "same";
            l.store.changeHash(name, hash, changedAt);
            return "added";
        }
        boolean better = regAt < ours.regAt() || regAt == ours.regAt() && changedAt > l.store.changedAt(name);
        if (!better) return "same";
        l.store.replace(theirs, changedAt);
        return "updated";
    }

    public static Map<String, Object> exportAccount(String name) throws Exception {
        Login l = current;
        Store.Account a = l == null || l.store == null ? null : l.store.find(name);
        if (a == null) return null;
        Map<String, Object> m = new java.util.LinkedHashMap<>();
        m.put("name", a.name());
        m.put("hash", a.hash());
        m.put("regAt", a.regAt());
        m.put("changedAt", l.store.changedAt(name));
        return m;
    }

    private static long num(Object o) { return o instanceof Number n ? n.longValue() : 0; }

    /** Off the main thread. */
    private void share(String name) {
        var to = SHARE;
        if (to == null || store.mysql) return; // one database: every server has it already
        try { Map<String, Object> m = exportAccount(name); if (m != null) to.accept(m); }
        catch (Exception e) { plugin.getLogger().warning("Could not share " + name + "'s account with the other servers: " + e.getMessage()); }
    }

    /** Off the main thread. True when the account here was added or updated. */
    private boolean fetch(String name) {
        var from = FETCH;
        if (from == null || store.mysql) return false;
        try {
            Map<String, Object> m = from.apply(name);
            if (m == null || !name.equalsIgnoreCase(String.valueOf(m.get("name")))) return false;
            String r = importAccount(m);
            return r.equals("added") || r.equals("updated");
        } catch (Exception e) {
            plugin.getLogger().warning("Could not ask the other servers for " + name + "'s account: " + e.getMessage());
            return false;
        }
    }

    private static final Pattern NAME = Pattern.compile("^[A-Za-z0-9_]{3,16}$");
    private static final Set<String> LOGIN_CMDS = Set.of("login", "l", "log", "register", "reg");
    private static final Set<String> WEAK = Set.of("123456", "1234567", "12345678", "123456789", "password", "qwerty", "111111",
            "000000", "abc123", "123123", "654321", "azerty", "minecraft", "cmcpvp", "password1", "qwerty123", "1q2w3e", "aaaaaa");

    private final JavaPlugin plugin;
    private final MiniMessage mm = MiniMessage.miniMessage();
    private final Map<UUID, State> states = new ConcurrentHashMap<>();
    private final Set<UUID> ourTeleports = ConcurrentHashMap.newKeySet();
    /** Where each logged-in player was let out, in case another plugin later tries to send them back into the login world. */
    private final Map<UUID, Location> letOutAt = new ConcurrentHashMap<>();
    private final Map<String, Deque<Long>> ipStrikes = new ConcurrentHashMap<>();
    private final Map<String, Long> ipBlockedUntil = new ConcurrentHashMap<>();
    private final Map<String, Deque<Long>> nameFails = new ConcurrentHashMap<>();
    private final ExecutorService db = Executors.newFixedThreadPool(4, r -> { Thread t = new Thread(r, "GeoSender-login"); t.setDaemon(true); return t; });
    private final LoginRoom room;
    private final LogFilter logFilter = new LogFilter();
    private Store store;
    private ConfigurationSection cfg, msg;
    private int secondsToLogin, maxWrong, sessionMinutes, maxPerIp, minLength;
    private int ticker = -1;
    private boolean active;

    public Login(JavaPlugin plugin) {
        this.plugin = plugin;
        this.room = new LoginRoom(plugin);
    }

    // ------------------------------------------------------------------ lifecycle
    /** True when players actually have to log in here. */
    public boolean active() { return active; }

    /** AuthMe is still installed: only open the database, so /geosender login import works. Nobody is locked. */
    public boolean enableImportOnly(ConfigurationSection login, ConfigurationSection messages) {
        cfg = login;
        msg = messages;
        try {
            store = new Store(login.getConfigurationSection("database") != null ? login.getConfigurationSection("database")
                    : login.createSection("database"), plugin.getDataFolder());
            return true;
        } catch (Exception e) {
            plugin.getLogger().severe("Login: could not open the database (" + e.getMessage() + ").");
            return false;
        }
    }

    /** Returns false (and stays off) if the database can't be opened. */
    public boolean enable(ConfigurationSection login, ConfigurationSection messages) {
        cfg = login;
        msg = messages;
        secondsToLogin = Math.max(20, login.getInt("seconds-to-login", 90));
        maxWrong = Math.max(1, login.getInt("max-wrong-passwords", 5));
        sessionMinutes = Math.max(0, login.getInt("remember-minutes", 0)); // the old session-minutes key is ignored: ask every time
        maxPerIp = Math.max(1, login.getInt("max-accounts-per-ip", 3));
        minLength = Math.max(4, login.getInt("password-min-length", 6));
        try {
            store = new Store(login.getConfigurationSection("database") != null ? login.getConfigurationSection("database")
                    : login.createSection("database"), plugin.getDataFolder());
        } catch (Exception e) {
            plugin.getLogger().severe("Login: could not open the database (" + e.getMessage() + "). Fix login.database in config.yml.");
            return false;
        }
        logFilter.install();
        File build = new File(plugin.getDataFolder(), login.getString("build-file", "login/spawn.schem"));
        // a build shipped inside this server's own jar (never in the public repo) is used when none is installed
        if (!build.isFile() && plugin.getResource("login/spawn.schem") != null && build.getName().equals("spawn.schem"))
            plugin.saveResource("login/spawn.schem", false);
        room.open(login.getString("world", "geosender_login"), build,
                login.getLong("time-of-day", 6000));
        plugin.getServer().getPluginManager().registerEvents(this, plugin);
        active = true;
        current = this;
        Bukkit.getScheduler().runTaskLater(plugin, this::checkCmcpvpTour, 40L);
        ticker = Bukkit.getScheduler().runTaskTimer(plugin, this::tick, 10L, 10L).getTaskId();
        // anyone online during a /reload is treated as logged in: nobody gets locked mid-game
        plugin.getLogger().info("Login is ON (" + (store.mysql ? "MySQL, shared by every region" : "SQLite, this server only") + ").");
        return true;
    }

    public void disable() {
        if (ticker != -1) Bukkit.getScheduler().cancelTask(ticker);
        for (UUID id : new ArrayList<>(states.keySet())) {
            Player p = Bukkit.getPlayer(id);
            if (p != null) leaveRoom(p, states.get(id));
        }
        states.clear();
        if (active) { room.close(); logFilter.remove(); }
        active = false;
        if (current == this) current = null;
        db.shutdown();
        try { db.awaitTermination(3, TimeUnit.SECONDS); } catch (InterruptedException ignored) {}
        if (store != null) store.close();
    }

    public boolean isLoggedIn(Player p) {
        return active && !states.containsKey(p.getUniqueId());
    }

    // ------------------------------------------------------------------ joining
    @EventHandler(priority = EventPriority.HIGHEST)
    public void onPreLogin(AsyncPlayerPreLoginEvent e) {
        if (e.getLoginResult() != AsyncPlayerPreLoginEvent.Result.ALLOWED) return;
        String name = e.getName(), ip = e.getAddress().getHostAddress();
        Long blocked = ipBlockedUntil.get(ip);
        if (blocked != null && blocked > System.currentTimeMillis()) {
            e.disallow(AsyncPlayerPreLoginEvent.Result.KICK_OTHER, text("blocked", "minutes", Long.toString((blocked - System.currentTimeMillis()) / 60000 + 1)));
            return;
        }
        if (!NAME.matcher(name).matches()) {
            e.disallow(AsyncPlayerPreLoginEvent.Result.KICK_OTHER, text("bad-name"));
            return;
        }
        // cracked servers: a second join with the same name must not kick the real player out
        Player online = Bukkit.getPlayerExact(name);
        // (same connection = their own old session after a crash or a dropped connection: let them straight back in)
        if (online != null && online.isOnline() && !ip.equals(ip(online))) {
            e.disallow(AsyncPlayerPreLoginEvent.Result.KICK_OTHER, text("already-online"));
            return;
        }
        try {
            Store.Account a = store.find(name);
            if (a != null && !a.name().equals(name)) {
                e.disallow(AsyncPlayerPreLoginEvent.Result.KICK_OTHER, text("wrong-case", "name", a.name()));
            }
        } catch (Exception ex) {
            // checked again after joining; a database problem keeps them locked there
        }
    }

    /** Locks the player the moment they join, before any other plugin can act for them. */
    @EventHandler(priority = EventPriority.LOWEST)
    public void onJoinLock(PlayerJoinEvent e) {
        if (net.cmcpvp.geosender.Bots.is(e.getPlayer())) return;
        Player p = e.getPlayer();
        State s = new State();
        s.deadline = System.currentTimeMillis() + secondsToLogin * 1000L;
        states.put(p.getUniqueId(), s);
        hideFromEveryone(p);
    }

    /**
     * Called by GeoSender once it knows whether this join is a verified transfer.
     * verifiedTransfer = the player was already logged in on another region.
     */
    public void begin(Player p, boolean verifiedTransfer, String from) {
        State s = states.get(p.getUniqueId());
        if (s == null || !p.isOnline()) return;
        String name = p.getName(), ip = ip(p);
        db.execute(() -> {
            Store.Account a = null;
            boolean ok = false;
            for (int attempt = 0; attempt < 3 && !ok; attempt++) {
                try { a = store.find(name); ok = true; }
                catch (Exception ex) { sleep(1500); }
            }
            if (ok && a == null && fetch(name)) { // registered on another server
                try { a = store.find(name); } catch (Exception ex) { ok = false; }
            }
            Store.Account acc = a;
            if (!ok) {
                Bukkit.getScheduler().runTask(plugin, () -> { if (p.isOnline()) p.kick(text("db-down")); });
                return;
            }
            boolean session = acc != null && sessionMinutes > 0 && ip.equals(acc.lastIp())
                    && System.currentTimeMillis() - acc.lastLogin() < sessionMinutes * 60_000L;
            if (acc != null && acc.name().equals(name) && (verifiedTransfer || session)) {
                try { store.loggedIn(name, ip, System.currentTimeMillis()); } catch (Exception ignored) {}
                Bukkit.getScheduler().runTask(plugin, () -> unlock(p, verifiedTransfer ? "transfer from " + from : "session", false));
                return;
            }
            boolean wrongCase = acc != null && !acc.name().equals(name);
            Bukkit.getScheduler().runTask(plugin, () -> {
                if (!p.isOnline() || states.get(p.getUniqueId()) != s) return;
                if (wrongCase) { p.kick(text("wrong-case", "name", acc.name())); return; }
                s.account = acc;
                s.phase = acc == null ? Phase.REGISTER : Phase.LOGIN;
                enterRoom(p, s);
            });
        });
    }

    private void enterRoom(Player p, State s) {
        s.returnTo = p.getLocation();
        if (room.world() != null && s.returnTo.getWorld() == room.world()) s.returnTo = Bukkit.getWorlds().get(0).getSpawnLocation();
        s.inRoom = true;
        ourTeleports.add(p.getUniqueId());
        p.teleportAsync(room.spot()).whenComplete((ok, err) -> Bukkit.getScheduler().runTask(plugin, () -> {
            ourTeleports.remove(p.getUniqueId());
            if (!p.isOnline() || states.get(p.getUniqueId()) != s) return;
            p.setFallDistance(0);
            if (s.screen == null) s.screen = room.screenFor(p);
            draw(p, s);
        }));
        p.showTitle(Title.title(text("title"), text(s.phase == Phase.REGISTER ? "subtitle-register" : "subtitle-login"),
                Title.Times.times(Duration.ofMillis(300), Duration.ofSeconds(4), Duration.ofMillis(600))));
        hint(p, s);
    }

    private void leaveRoom(Player p, State s) {
        if (s == null) return;
        if (s.screen != null) { s.screen.remove(); s.screen = null; }
        if (s.inRoom && s.returnTo != null) {
            s.inRoom = false;
            ourTeleports.add(p.getUniqueId());
            p.teleport(s.returnTo);
            ourTeleports.remove(p.getUniqueId());
        }
    }

    /** Lets the player in. Only ever called after a correct password, a valid session or a verified transfer. */
    private void unlock(Player p, String how, boolean animate) {
        State s = states.get(p.getUniqueId());
        if (s == null || !p.isOnline()) return;
        s.phase = Phase.DONE;
        Runnable finish = () -> {
            if (!p.isOnline()) return;
            states.remove(p.getUniqueId());
            leaveRoom(p, s);
            letOutAt.put(p.getUniqueId(), p.getLocation());
            showToEveryone(p);
            p.clearTitle();
            say(p, "logged-in");
            plugin.getLogger().info(p.getName() + " logged in (" + how + ").");
            var after = AFTER_LOGIN;
            if (after != null) try { after.accept(p); } catch (Throwable t) { plugin.getLogger().log(java.util.logging.Level.WARNING, "A join step after login failed for " + p.getName(), t); }
        };
        if (animate && s.inRoom) {
            s.status = "granted";
            draw(p, s);
            p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_PLING, 0.8f, 1.6f);
            Bukkit.getScheduler().runTaskLater(plugin, finish, 20L);
        } else finish.run();
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onQuit(PlayerQuitEvent e) {
        if (net.cmcpvp.geosender.Bots.is(e.getPlayer())) return;
        Player p = e.getPlayer();
        letOutAt.remove(p.getUniqueId());
        State s = states.remove(p.getUniqueId());
        if (s != null) leaveRoom(p, s); // saved where they really were, never in the login world
        long old = System.currentTimeMillis() - 10 * 60_000L;
        nameFails.values().removeIf(q -> q.isEmpty() || q.peekLast() < old);
    }

    // ------------------------------------------------------------------ commands
    public boolean onCommand(CommandSender sender, Command cmd, String[] a) {
        if (!(sender instanceof Player p)) { sender.sendMessage("Players only."); return true; }
        String c = cmd.getName().toLowerCase(Locale.ROOT);
        if (c.equals("changepassword")) { changePassword(p, a); return true; }
        State s = states.get(p.getUniqueId());
        if (s == null) { say(p, "already-in"); return true; }
        if (s.phase == Phase.WAITING || s.phase == Phase.CHECKING || s.phase == Phase.DONE) { say(p, "wait"); return true; }
        if (c.equals("register")) register(p, s, a); else login(p, s, a);
        return true;
    }

    private void login(Player p, State s, String[] a) {
        if (s.phase == Phase.REGISTER) { status(p, s, "need-register"); return; }
        if (a.length != 1) { status(p, s, "usage-login"); return; }
        String name = p.getName(), ip = ip(p), pw = a[0];
        if (accountLocked(name)) { status(p, s, "account-locked"); return; }
        s.phase = Phase.CHECKING;
        status(p, s, "checking");
        db.execute(() -> {
            boolean right = false, error = false;
            try {
                Store.Account acc = store.find(name);
                right = acc != null && Passwords.verify(pw, acc.hash());
                if (!right && fetch(name)) { // the password was changed on another server while we couldn't hear it
                    acc = store.find(name);
                    right = acc != null && Passwords.verify(pw, acc.hash());
                }
                if (right) {
                    if (Passwords.needsUpgrade(acc.hash())) store.setHash(name, Passwords.hash(pw));
                    store.loggedIn(name, ip, System.currentTimeMillis());
                }
            } catch (Exception ex) {
                error = true;
                plugin.getLogger().warning("Login check failed for " + name + ": " + ex.getMessage());
            }
            boolean ok = right, err = error;
            Bukkit.getScheduler().runTask(plugin, () -> {
                if (!p.isOnline() || states.get(p.getUniqueId()) != s) return;
                if (ok) { unlock(p, "password", true); return; }
                s.phase = Phase.LOGIN;
                if (err) { status(p, s, "error"); return; }
                s.fails++;
                recordNameFail(name);
                p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_BASS, 0.8f, 0.6f);
                if (s.fails >= maxWrong) { strike(ip); p.kick(text("too-many-wrong")); return; }
                s.status = "wrong";
                draw(p, s);
                say(p, "wrong-password", "left", Integer.toString(maxWrong - s.fails));
            });
        });
    }

    private void register(Player p, State s, String[] a) {
        if (s.phase == Phase.LOGIN) { status(p, s, "need-login"); return; }
        if (a.length != 2) { status(p, s, "usage-register"); return; }
        if (!a[0].equals(a[1])) { status(p, s, "no-match"); return; }
        String problem = weak(p.getName(), a[0]);
        if (problem != null) { status(p, s, problem); return; }
        String name = p.getName(), ip = ip(p), pw = a[0];
        s.phase = Phase.CHECKING;
        status(p, s, "checking");
        db.execute(() -> {
            String result;
            try {
                if (store.countRegisteredFrom(ip) >= maxPerIp) result = "too-many-accounts";
                else {
                    long now = System.currentTimeMillis();
                    boolean made = store.create(new Store.Account(name.toLowerCase(Locale.ROOT), name, Passwords.hash(pw), ip, ip, now, now));
                    result = made ? "ok" : "taken";
                    if (made) share(name);
                }
            } catch (Exception ex) {
                plugin.getLogger().warning("Register failed for " + name + ": " + ex.getMessage());
                result = "error";
            }
            String r = result;
            Bukkit.getScheduler().runTask(plugin, () -> {
                if (!p.isOnline() || states.get(p.getUniqueId()) != s) return;
                if (r.equals("ok")) {
                    say(p, "registered");
                    unlock(p, "registered", true);
                    afterRegister(p);
                    return;
                }
                s.phase = r.equals("taken") ? Phase.LOGIN : Phase.REGISTER;
                status(p, s, r);
            });
        });
    }

    /** First-time extras that should wait until the new player is in (CMCPvP's lobby tour, for example). */
    private void afterRegister(Player p) {
        List<String> cmds = cfg.getStringList("after-register-commands");
        if (cmds.isEmpty()) return;
        Bukkit.getScheduler().runTaskLater(plugin, () -> {
            if (!p.isOnline() || !isLoggedIn(p)) return;
            for (String c : cmds) {
                String line = c.startsWith("/") ? c.substring(1) : c;
                String label = line.split(" ", 2)[0];
                if (Bukkit.getCommandMap().getCommand(label) != null) p.performCommand(line.replace("<player>", p.getName()));
            }
        }, 30L);
    }

    /** CMCPvP's first-join tour would start while the player is still locked: say how to move it after login. */
    private void checkCmcpvpTour() {
        File f = new File(plugin.getDataFolder().getParentFile(), "CMCPvP/config.yml");
        if (!f.isFile()) return;
        org.bukkit.configuration.file.YamlConfiguration c = org.bukkit.configuration.file.YamlConfiguration.loadConfiguration(f);
        if (c.getBoolean("lobby.first-join-tour", false))
            plugin.getLogger().warning("CMCPvP's first-join tour is on: it starts before new players have logged in. Set lobby.first-join-tour: false "
                    + "in plugins/CMCPvP/config.yml (or /pvpadmin). GeoSender plays /tour for them right after they register instead.");
    }

    private void changePassword(Player p, String[] a) {
        if (!isLoggedIn(p)) { say(p, "wait"); return; }
        if (a.length != 2) { say(p, "usage-change"); return; }
        String problem = weak(p.getName(), a[1]);
        if (problem != null) { say(p, "status." + problem, "min", Integer.toString(minLength)); return; }
        String name = p.getName(), oldPw = a[0], newPw = a[1];
        if (accountLocked(name)) { say(p, "status.account-locked"); return; }
        db.execute(() -> {
            String r;
            try {
                Store.Account acc = store.find(name);
                if (acc == null) r = "no-account";
                else if (!Passwords.verify(oldPw, acc.hash())) { recordNameFail(name); r = "wrong-old"; }
                else { store.changeHash(name, Passwords.hash(newPw), System.currentTimeMillis()); share(name); r = "changed"; }
            } catch (Exception ex) { r = "status.error"; }
            String res = r;
            Bukkit.getScheduler().runTask(plugin, () -> { if (p.isOnline()) say(p, res); });
        });
    }

    private String weak(String name, String pw) {
        if (pw.length() < minLength) return "too-short";
        if (pw.length() > 64) return "too-long";
        if (pw.equalsIgnoreCase(name) || WEAK.contains(pw.toLowerCase(Locale.ROOT))) return "too-weak";
        return null;
    }

    // ------------------------------------------------------------------ brute force
    private void recordNameFail(String name) {
        long now = System.currentTimeMillis();
        Deque<Long> q = nameFails.computeIfAbsent(name.toLowerCase(Locale.ROOT), k -> new ConcurrentLinkedDeque<>());
        q.addLast(now);
        while (!q.isEmpty() && now - q.peekFirst() > 10 * 60_000L) q.pollFirst();
    }

    /** 10 wrong passwords for one account in 10 minutes, from any IP, locks that account for the rest of the window. */
    private boolean accountLocked(String name) {
        Deque<Long> q = nameFails.get(name.toLowerCase(Locale.ROOT));
        if (q == null) return false;
        long now = System.currentTimeMillis();
        while (!q.isEmpty() && now - q.peekFirst() > 10 * 60_000L) q.pollFirst();
        return q.size() >= 10;
    }

    /** 3 kicks for wrong passwords in 15 minutes blocks the IP for 15 minutes. */
    private void strike(String ip) {
        long now = System.currentTimeMillis();
        Deque<Long> q = ipStrikes.computeIfAbsent(ip, k -> new ConcurrentLinkedDeque<>());
        q.addLast(now);
        while (!q.isEmpty() && now - q.peekFirst() > 15 * 60_000L) q.pollFirst();
        if (q.size() >= 3) {
            ipBlockedUntil.put(ip, now + 15 * 60_000L);
            plugin.getLogger().warning("Blocked " + ip + " for 15 minutes: too many wrong passwords.");
        }
        if (ipStrikes.size() > 10_000) ipStrikes.values().removeIf(d -> d.isEmpty() || now - d.peekLast() > 15 * 60_000L);
        ipBlockedUntil.values().removeIf(t -> t < now);
    }

    // ------------------------------------------------------------------ the screen
    private void tick() {
        long now = System.currentTimeMillis();
        for (Map.Entry<UUID, State> en : states.entrySet()) {
            Player p = Bukkit.getPlayer(en.getKey());
            State s = en.getValue();
            if (p == null) continue;
            if (s.phase != Phase.DONE && now > s.deadline) { p.kick(text("timeout")); continue; }
            s.ticks++;
            if (s.inRoom) { holdAtScreen(p, s); draw(p, s); }
            if (s.inRoom && s.ticks % 40 == 0) hint(p, s); // every 20 s, also for old clients that can't see the screen
        }
    }

    /** Whatever another plugin does, a locked player stays in front of the screen. */
    private void holdAtScreen(Player p, State s) {
        if (!room.ready() || ourTeleports.contains(p.getUniqueId())) return;
        Location spot = room.spot();
        if (p.getSpectatorTarget() != null) p.setSpectatorTarget(null);
        if (p.isInsideVehicle()) p.leaveVehicle();
        Location at = p.getLocation();
        if (at.getWorld() != spot.getWorld() || at.distanceSquared(spot) > 1.0) {
            ourTeleports.add(p.getUniqueId());
            p.teleport(spot);
            ourTeleports.remove(p.getUniqueId());
        }
    }

    private void draw(Player p, State s) {
        if (s.screen == null || !s.screen.isValid()) return;
        long left = Math.max(0, (s.deadline - System.currentTimeMillis() + 999) / 1000);
        boolean blink = (s.ticks / 1) % 2 == 0;
        String key = switch (s.phase) {
            case REGISTER -> "screen-register";
            case LOGIN, CHECKING -> "screen-login";
            default -> "screen-wait";
        };
        if ("granted".equals(s.status)) key = "screen-granted";
        String statusText = s.status.isEmpty() || s.status.equals("granted") ? "" : msg.getString("login.status." + s.status, "");
        s.screen.text(mm.deserialize(msg.getString("login." + key, ""),
                Placeholder.unparsed("name", p.getName()),
                Placeholder.unparsed("seconds", Long.toString(left)),
                Placeholder.unparsed("tries", Integer.toString(maxWrong - s.fails)),
                Placeholder.parsed("status", statusText == null ? "" : statusText.replace("<left>", Integer.toString(maxWrong - s.fails)).replace("<min>", Integer.toString(minLength))),
                Placeholder.unparsed("cursor", blink ? "_" : " ")));
    }

    private void status(Player p, State s, String key) {
        s.status = key;
        draw(p, s);
        String line = msg.getString("login.status." + key, "");
        if (line != null && !line.isEmpty()) p.sendMessage(mm.deserialize(msg.getString("prefix", "") + line, Placeholder.unparsed("left", Integer.toString(maxWrong - s.fails)), Placeholder.unparsed("min", Integer.toString(minLength))));
    }

    private void hint(Player p, State s) {
        say(p, s.phase == Phase.REGISTER ? "hint-register" : "hint-login");
    }

    // ------------------------------------------------------------------ locked players can't do anything
    private boolean locked(Entity e) {
        return e instanceof Player p && states.containsKey(p.getUniqueId());
    }

    private void block(Cancellable c, Entity e) {
        if (locked(e)) c.setCancelled(true);
    }

    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onMove(PlayerMoveEvent e) {
        if (!locked(e.getPlayer())) return;
        Location f = e.getFrom(), t = e.getTo();
        if (f.getX() != t.getX() || f.getY() != t.getY() || f.getZ() != t.getZ()) {
            Location back = f.clone();
            back.setYaw(t.getYaw());
            back.setPitch(t.getPitch());
            e.setTo(back); // looking around is fine, walking is not
        }
    }

    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onTeleport(PlayerTeleportEvent e) {
        Player p = e.getPlayer();
        State s = states.get(p.getUniqueId());
        if (ourTeleports.contains(p.getUniqueId())) return;
        if (s == null) {
            // logged in: nobody gets sent back into the login world (a tour ending, a saved location...), except staff
            if (room.world() != null && e.getTo().getWorld() == room.world() && !p.hasPermission("geosender.admin")) {
                Location back = letOutAt.get(p.getUniqueId());
                e.setTo(back != null && back.getWorld() != room.world() ? back : Bukkit.getWorlds().get(0).getSpawnLocation());
            }
            return;
        }
        if (!s.inRoom) return;
        // another plugin (a lobby, for example) wants them somewhere: send them there after login instead
        if (e.getTo().getWorld() != room.world()) s.returnTo = e.getTo().clone();
        e.setCancelled(true);
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onCommand(PlayerCommandPreprocessEvent e) {
        if (!locked(e.getPlayer())) return;
        String label = e.getMessage().length() > 1 ? e.getMessage().substring(1).split(" ", 2)[0].toLowerCase(Locale.ROOT) : "";
        if (label.startsWith("geosender:")) label = label.substring("geosender:".length());
        if (!LOGIN_CMDS.contains(label)) {
            e.setCancelled(true);
            State s = states.get(e.getPlayer().getUniqueId());
            if (s != null) hint(e.getPlayer(), s);
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onChat(AsyncChatEvent e) {
        if (!locked(e.getPlayer())) return;
        e.setCancelled(true);
        Player p = e.getPlayer();
        Bukkit.getScheduler().runTask(plugin, () -> { State s = states.get(p.getUniqueId()); if (s != null && p.isOnline()) hint(p, s); });
    }

    @EventHandler(priority = EventPriority.LOWEST) public void onInteract(PlayerInteractEvent e) { if (locked(e.getPlayer())) e.setCancelled(true); }
    @EventHandler(priority = EventPriority.LOWEST) public void onInteractEntity(PlayerInteractEntityEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onDrop(PlayerDropItemEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onPickup(EntityPickupItemEvent e) { block(e, e.getEntity()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onSwap(PlayerSwapHandItemsEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onConsume(PlayerItemConsumeEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onClick(InventoryClickEvent e) { block(e, e.getWhoClicked()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onDrag(InventoryDragEvent e) { block(e, e.getWhoClicked()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onOpen(InventoryOpenEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onBreak(BlockBreakEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onPlace(BlockPlaceEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onFood(FoodLevelChangeEvent e) { block(e, e.getEntity()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onDamage(EntityDamageEvent e) { block(e, e.getEntity()); }
    // other plugins' intros/tours (spectator cameras, rides, pushes) must not carry a locked player away
    @EventHandler(priority = EventPriority.LOWEST) public void onSpectate(com.destroystokyo.paper.event.player.PlayerStartSpectatingEntityEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onMount(EntityMountEvent e) { block(e, e.getEntity()); }
    @EventHandler(priority = EventPriority.LOWEST) public void onVelocity(PlayerVelocityEvent e) { block(e, e.getPlayer()); }
    @EventHandler(priority = EventPriority.LOWEST)
    public void onGameMode(PlayerGameModeChangeEvent e) {
        if (locked(e.getPlayer()) && e.getNewGameMode() == GameMode.SPECTATOR) e.setCancelled(true);
    }
    @EventHandler(priority = EventPriority.LOWEST) public void onTarget(EntityTargetEvent e) { if (locked(e.getTarget())) e.setCancelled(true); }
    @EventHandler(priority = EventPriority.LOWEST)
    public void onHit(EntityDamageByEntityEvent e) {
        Entity d = e.getDamager();
        if (d instanceof org.bukkit.entity.Projectile pr && pr.getShooter() instanceof Entity sh) d = sh;
        if (locked(d)) e.setCancelled(true);
    }

    // ------------------------------------------------------------------ visibility
    private void hideFromEveryone(Player p) {
        for (Player o : Bukkit.getOnlinePlayers()) {
            if (o == p) continue;
            p.hidePlayer(plugin, o);
            o.hidePlayer(plugin, p);
        }
    }

    private void showToEveryone(Player p) {
        for (Player o : Bukkit.getOnlinePlayers()) {
            if (o == p) continue;
            if (!states.containsKey(o.getUniqueId())) { p.showPlayer(plugin, o); o.showPlayer(plugin, p); }
        }
    }

    // ------------------------------------------------------------------ admin
    public void admin(CommandSender s, String[] a) {
        String sub = a.length > 1 ? a[1].toLowerCase(Locale.ROOT) : "";
        switch (sub) {
            case "unregister" -> {
                if (a.length < 3) { s.sendMessage("§7Usage: /geosender login unregister <name>"); return; }
                String n = a[2];
                db.execute(() -> {
                    String out;
                    try { out = store.delete(n) ? "§aDeleted the account " + n + ". They register again next join." + (FETCH != null && !store.mysql ? " §7Run it on your other servers too, or the old account comes back from there." : "") : "§7No account named " + n + "."; }
                    catch (Exception ex) { out = "§cDatabase error: " + ex.getMessage(); }
                    String o = out;
                    Bukkit.getScheduler().runTask(plugin, () -> s.sendMessage(o));
                });
                Player t = Bukkit.getPlayerExact(n);
                if (t != null && active) t.kick(text("unregistered"));
            }
            case "logout" -> {
                if (a.length < 3) { s.sendMessage("§7Usage: /geosender login logout <name>"); return; }
                String n = a[2];
                db.execute(() -> { try { store.endSession(n); } catch (Exception ignored) {} });
                Player t = Bukkit.getPlayerExact(n);
                if (t != null) t.kick(text("logged-out"));
                s.sendMessage("§aEnded " + n + "'s session.");
            }
            case "import" -> {
                s.sendMessage("§7Importing AuthMe accounts...");
                db.execute(() -> {
                    String out;
                    try { out = "§a" + AuthMeImport.run(plugin, store); }
                    catch (Exception ex) { out = "§cImport failed: " + ex.getMessage(); }
                    String o = out;
                    Bukkit.getScheduler().runTask(plugin, () -> s.sendMessage(o));
                });
            }
            default -> db.execute(() -> {
                String out;
                try { out = "§7Accounts: §f" + store.count() + "§7 · database: §f" + (store.mysql ? "MySQL (shared)" : "SQLite (this server)")
                        + "§7 · waiting to log in now: §f" + states.size(); }
                catch (Exception ex) { out = "§cDatabase error: " + ex.getMessage(); }
                String o = out;
                Bukkit.getScheduler().runTask(plugin, () -> {
                    s.sendMessage(o);
                    s.sendMessage("§7/geosender login <unregister|logout> <name> · /geosender login import");
                });
            });
        }
    }

    // ------------------------------------------------------------------ helpers
    private static String ip(Player p) {
        InetSocketAddress a = p.getAddress();
        return a == null || a.getAddress() == null ? "" : a.getAddress().getHostAddress();
    }

    private Component text(String key, String... kv) {
        TagResolver[] r = new TagResolver[kv.length / 2];
        for (int i = 0; i + 1 < kv.length; i += 2) r[i / 2] = Placeholder.unparsed(kv[i], kv[i + 1]);
        return mm.deserialize(msg.getString("login." + key, key), r);
    }

    private void say(Player p, String key, String... kv) {
        String body = msg.getString("login." + key, "");
        if (body == null || body.isEmpty()) return;
        TagResolver[] r = new TagResolver[kv.length / 2];
        for (int i = 0; i + 1 < kv.length; i += 2) r[i / 2] = Placeholder.unparsed(kv[i], kv[i + 1]);
        p.sendMessage(mm.deserialize(msg.getString("prefix", "") + body, r));
    }

    private static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}
