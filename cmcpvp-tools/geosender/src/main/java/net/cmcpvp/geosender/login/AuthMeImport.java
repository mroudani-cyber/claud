package net.cmcpvp.geosender.login;

import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.plugin.Plugin;

import java.io.File;
import java.sql.*;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.regex.Pattern;

/**
 * One-time copy of AuthMe accounts (its SQLite file or its MySQL table, read from plugins/AuthMe/config.yml).
 * Passwords stay as AuthMe hashed them and are upgraded the first time each player logs in.
 * Existing GeoSender accounts are never overwritten.
 */
final class AuthMeImport {
    private AuthMeImport() {}

    private static final Pattern NAME = Pattern.compile("^[A-Za-z0-9_]{3,16}$");
    private static final Pattern TABLE = Pattern.compile("^[A-Za-z0-9_]{1,64}$");

    static String run(Plugin plugin, Store store) throws Exception {
        File dir = new File(plugin.getDataFolder().getParentFile(), "AuthMe");
        YamlConfiguration c = YamlConfiguration.loadConfiguration(new File(dir, "config.yml"));
        String backend = c.getString("DataSource.backend", "SQLITE").toUpperCase(Locale.ROOT);
        String table = c.getString("DataSource.mySQLTablename", "authme");
        if (!TABLE.matcher(table).matches()) throw new IllegalStateException("AuthMe table name looks wrong: " + table);
        String col = c.getString("DataSource.mySQLColumnName", "username");
        String real = c.getString("DataSource.mySQLRealName", "realname");
        String pass = c.getString("DataSource.mySQLColumnPassword", "password");
        String ip = c.getString("DataSource.mySQLColumnIp", "ip");
        String reg = c.getString("DataSource.mySQLColumnRegisterDate", "regdate");
        for (String s : new String[]{col, real, pass, ip, reg})
            if (!TABLE.matcher(s).matches()) throw new IllegalStateException("AuthMe column name looks wrong: " + s);

        Connection con;
        if (backend.equals("MYSQL") || backend.equals("MARIADB")) {
            String url = "jdbc:mysql://" + c.getString("DataSource.mySQLHost", "127.0.0.1") + ":" + c.getString("DataSource.mySQLPort", "3306")
                    + "/" + c.getString("DataSource.mySQLDatabase", "authme") + "?useSSL=false&allowPublicKeyRetrieval=true&connectTimeout=8000";
            con = DriverManager.getConnection(url, c.getString("DataSource.mySQLUsername", ""), c.getString("DataSource.mySQLPassword", ""));
        } else {
            File db = new File(dir, c.getString("DataSource.mySQLDatabase", "authme") + ".db");
            if (!db.isFile()) db = new File(dir, "authme.db");
            if (!db.isFile()) throw new IllegalStateException("no AuthMe database found in plugins/AuthMe");
            con = DriverManager.getConnection("jdbc:sqlite:" + db.getAbsolutePath());
        }

        List<Store.Account> list = new ArrayList<>();
        int skipped = 0;
        try (con; Statement st = con.createStatement();
             ResultSet r = st.executeQuery("SELECT " + col + "," + real + "," + pass + "," + ip + "," + reg + " FROM " + table)) {
            while (r.next()) {
                String name = r.getString(2) != null && !r.getString(2).isBlank() ? r.getString(2) : r.getString(1);
                String hash = r.getString(3);
                if (name == null || !NAME.matcher(name).matches() || hash == null || hash.isBlank()) { skipped++; continue; }
                if (!(hash.startsWith("$SHA$") || hash.startsWith("$2a$") || hash.startsWith("$2b$") || hash.startsWith("$2y$"))) { skipped++; continue; }
                String lastIp = r.getString(4);
                long regAt = r.getLong(5);
                list.add(new Store.Account(name.toLowerCase(Locale.ROOT), name, hash, lastIp, lastIp, regAt > 0 ? regAt : System.currentTimeMillis(), 0));
            }
        }
        int added = store.importAll(list);
        return "Imported " + added + " AuthMe accounts (" + (list.size() - added) + " already existed"
                + (skipped > 0 ? ", " + skipped + " skipped: unsupported hash or bad name" : "") + ").";
    }
}
