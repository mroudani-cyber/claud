package net.cmcpvp.geosender.login;

import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import org.bukkit.configuration.ConfigurationSection;

import java.io.File;
import java.sql.*;
import java.util.List;
import java.util.Locale;

/** Accounts table. MySQL (shared by every region) or SQLite (this server only). All calls block: never on the main thread. */
final class Store implements AutoCloseable {

    record Account(String nameLower, String name, String hash, String regIp, String lastIp, long regAt, long lastLogin) {}

    private final HikariDataSource ds;
    private final String table;
    final boolean mysql;

    Store(ConfigurationSection c, File dataFolder) throws SQLException {
        String type = c.getString("type", "SQLITE").toUpperCase(Locale.ROOT);
        String prefix = c.getString("table-prefix", "geosender_").replaceAll("[^A-Za-z0-9_]", "");
        table = prefix + "accounts";
        mysql = type.equals("MYSQL");
        HikariConfig h = new HikariConfig();
        h.setPoolName("GeoSender-db");
        if (mysql) {
            h.setDriverClassName("com.mysql.cj.jdbc.Driver");
            h.setJdbcUrl("jdbc:mysql://" + c.getString("host", "localhost") + ":" + c.getInt("port", 3306) + "/" + c.getString("name", "minecraft")
                    + "?useSSL=" + c.getBoolean("ssl", false) + "&allowPublicKeyRetrieval=true&characterEncoding=utf8&connectTimeout=5000&socketTimeout=15000");
            h.setUsername(c.getString("user", "root"));
            h.setPassword(c.getString("password", ""));
            h.setMaximumPoolSize(4);
            h.setMinimumIdle(1);
            h.setMaxLifetime(25 * 60_000L);   // under the usual 30-minute host wait_timeout
            h.setKeepaliveTime(5 * 60_000L);
        } else {
            h.setDriverClassName("org.sqlite.JDBC");
            h.setJdbcUrl("jdbc:sqlite:" + new File(dataFolder, "accounts.db").getAbsolutePath());
            h.setMaximumPoolSize(1); // SQLite: one writer
        }
        h.setConnectionTimeout(8000);
        h.setInitializationFailTimeout(10_000);
        ds = new HikariDataSource(h);
        try (Connection con = ds.getConnection(); Statement s = con.createStatement()) {
            s.executeUpdate("CREATE TABLE IF NOT EXISTS " + table + " ("
                    + "name_lower VARCHAR(16) NOT NULL PRIMARY KEY, name VARCHAR(16) NOT NULL, hash VARCHAR(255) NOT NULL, "
                    + "reg_ip VARCHAR(45), last_ip VARCHAR(45), reg_at BIGINT NOT NULL, last_login BIGINT NOT NULL DEFAULT 0, changed_at BIGINT NOT NULL DEFAULT 0)");
            boolean has = false; // tables made before 1.1.0 don't have it
            try (ResultSet r = con.getMetaData().getColumns(con.getCatalog(), null, table, "changed_at")) { has = r.next(); }
            if (!has) s.executeUpdate("ALTER TABLE " + table + " ADD COLUMN changed_at BIGINT NOT NULL DEFAULT 0");
        }
    }

    Account find(String name) throws SQLException {
        try (Connection con = ds.getConnection();
             PreparedStatement ps = con.prepareStatement("SELECT name_lower,name,hash,reg_ip,last_ip,reg_at,last_login FROM " + table + " WHERE name_lower=?")) {
            ps.setString(1, name.toLowerCase(Locale.ROOT));
            try (ResultSet r = ps.executeQuery()) {
                if (!r.next()) return null;
                return new Account(r.getString(1), r.getString(2), r.getString(3), r.getString(4), r.getString(5), r.getLong(6), r.getLong(7));
            }
        }
    }

    /** False when the name is already taken (another server may have registered it a moment ago). */
    boolean create(Account a) throws SQLException {
        try (Connection con = ds.getConnection();
             PreparedStatement ps = con.prepareStatement((mysql ? "INSERT IGNORE INTO " : "INSERT OR IGNORE INTO ") + table
                     + " (name_lower,name,hash,reg_ip,last_ip,reg_at,last_login) VALUES (?,?,?,?,?,?,?)")) {
            bind(ps, a);
            return ps.executeUpdate() == 1;
        }
    }

    int importAll(List<Account> list) throws SQLException {
        int n = 0;
        try (Connection con = ds.getConnection();
             PreparedStatement ps = con.prepareStatement((mysql ? "INSERT IGNORE INTO " : "INSERT OR IGNORE INTO ") + table
                     + " (name_lower,name,hash,reg_ip,last_ip,reg_at,last_login) VALUES (?,?,?,?,?,?,?)")) {
            con.setAutoCommit(false);
            for (Account a : list) { bind(ps, a); n += ps.executeUpdate(); }
            con.commit();
            con.setAutoCommit(true);
        }
        return n;
    }

    void loggedIn(String name, String ip, long at) throws SQLException {
        update("UPDATE " + table + " SET last_ip=?, last_login=? WHERE name_lower=?", ip, at, name.toLowerCase(Locale.ROOT));
    }

    void setHash(String name, String hash) throws SQLException {
        update("UPDATE " + table + " SET hash=? WHERE name_lower=?", hash, name.toLowerCase(Locale.ROOT));
    }

    /** A new password (setHash alone only re-hashes the same one). */
    void changeHash(String name, String hash, long at) throws SQLException {
        update("UPDATE " + table + " SET hash=?, changed_at=? WHERE name_lower=?", hash, at, name.toLowerCase(Locale.ROOT));
    }

    /** When the password was last set: the registration, or a later change. */
    long changedAt(String name) throws SQLException {
        try (Connection con = ds.getConnection(); PreparedStatement ps = con.prepareStatement("SELECT reg_at, changed_at FROM " + table + " WHERE name_lower=?")) {
            ps.setString(1, name.toLowerCase(Locale.ROOT));
            try (ResultSet r = ps.executeQuery()) { return r.next() ? Math.max(r.getLong(1), r.getLong(2)) : 0; }
        }
    }

    /** Takes over an account from another server, replacing the one here. */
    void replace(Account a, long changedAt) throws SQLException {
        update("UPDATE " + table + " SET name=?, hash=?, reg_at=?, changed_at=?, last_login=0 WHERE name_lower=?", a.name(), a.hash(), a.regAt(), changedAt, a.nameLower());
    }

    /** Ends any saved session, so the next join asks for the password again. */
    void endSession(String name) throws SQLException {
        update("UPDATE " + table + " SET last_login=0 WHERE name_lower=?", name.toLowerCase(Locale.ROOT));
    }

    boolean delete(String name) throws SQLException {
        return update("DELETE FROM " + table + " WHERE name_lower=?", name.toLowerCase(Locale.ROOT)) == 1;
    }

    int countRegisteredFrom(String ip) throws SQLException {
        try (Connection con = ds.getConnection(); PreparedStatement ps = con.prepareStatement("SELECT COUNT(*) FROM " + table + " WHERE reg_ip=?")) {
            ps.setString(1, ip);
            try (ResultSet r = ps.executeQuery()) { return r.next() ? r.getInt(1) : 0; }
        }
    }

    int count() throws SQLException {
        try (Connection con = ds.getConnection(); Statement s = con.createStatement(); ResultSet r = s.executeQuery("SELECT COUNT(*) FROM " + table)) {
            return r.next() ? r.getInt(1) : 0;
        }
    }

    private int update(String sql, Object... args) throws SQLException {
        try (Connection con = ds.getConnection(); PreparedStatement ps = con.prepareStatement(sql)) {
            for (int i = 0; i < args.length; i++) ps.setObject(i + 1, args[i]);
            return ps.executeUpdate();
        }
    }

    private static void bind(PreparedStatement ps, Account a) throws SQLException {
        ps.setString(1, a.nameLower()); ps.setString(2, a.name()); ps.setString(3, a.hash());
        ps.setString(4, a.regIp()); ps.setString(5, a.lastIp()); ps.setLong(6, a.regAt()); ps.setLong(7, a.lastLogin());
    }

    @Override
    public void close() {
        ds.close();
    }
}
