package net.cmcpvp.geosender;

import com.maxmind.db.CHMCache;
import com.maxmind.db.Reader;

import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.net.InetAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.time.YearMonth;
import java.util.Map;
import java.util.logging.Logger;
import java.util.zip.GZIPInputStream;

/**
 * Country/continent lookup from the free DB-IP "IP to Country Lite" database (CC BY 4.0),
 * kept as a local file. Lookups never leave the server.
 * A new file is only swapped in after it opens and answers a test lookup, so a bad
 * download can never break a working database.
 */
final class GeoDatabase {
    record Place(String country, String continent) {}

    private static final long MAX_DOWNLOAD = 150L * 1024 * 1024;

    private final File dir;
    private final Logger log;
    private volatile Reader reader;

    GeoDatabase(File dataFolder, Logger log) {
        this.dir = new File(dataFolder, "geo");
        this.log = log;
    }

    boolean ready() { return reader != null; }

    private Path file() { return new File(dir, "dbip-country-lite.mmdb").toPath(); }

    /** Load the local file and download a fresh one when missing or older than refreshDays. Blocking: call off the main thread. */
    void loadOrUpdate(boolean autoDownload, int refreshDays) {
        dir.mkdirs();
        Path f = file();
        if (Files.exists(f)) open(f);
        boolean stale = !Files.exists(f) || age(f) > Duration.ofDays(Math.max(1, refreshDays)).toMillis();
        if (autoDownload && stale) {
            try {
                download();
            } catch (Exception e) {
                log.warning("Geo database update failed (" + e.getMessage() + ")" + (ready() ? ", keeping the current one." : ". Routing stays off until it works."));
            }
        }
        if (!ready()) log.warning("No geo database yet. Put dbip-country-lite.mmdb in plugins/GeoSender/geo/ or allow auto-download.");
    }

    private long age(Path f) {
        try { return System.currentTimeMillis() - Files.getLastModifiedTime(f).toMillis(); } catch (IOException e) { return Long.MAX_VALUE; }
    }

    private void download() throws Exception {
        HttpClient http = HttpClient.newBuilder().proxy(java.net.ProxySelector.getDefault()).connectTimeout(Duration.ofSeconds(15)).followRedirects(HttpClient.Redirect.NORMAL).build();
        YearMonth m = YearMonth.now();
        Exception last = null;
        for (int back = 0; back < 3; back++) { // this month, or the last two if not published yet
            String url = "https://download.db-ip.com/free/dbip-country-lite-" + m.minusMonths(back) + ".mmdb.gz";
            try {
                HttpResponse<InputStream> r = http.send(HttpRequest.newBuilder(URI.create(url)).timeout(Duration.ofMinutes(3))
                        .header("User-Agent", "GeoSender").GET().build(), HttpResponse.BodyHandlers.ofInputStream());
                if (r.statusCode() != 200) { r.body().close(); last = new IOException("HTTP " + r.statusCode()); continue; }
                Path tmp = new File(dir, "download.tmp").toPath();
                try (InputStream in = new LimitedStream(new GZIPInputStream(r.body()), MAX_DOWNLOAD)) {
                    Files.copy(in, tmp, StandardCopyOption.REPLACE_EXISTING);
                }
                // only accept the new file if it actually works
                try (Reader test = new Reader(tmp.toFile())) {
                    if (test.get(InetAddress.getByName("8.8.8.8"), Map.class) == null) throw new IOException("test lookup failed");
                }
                Files.move(tmp, file(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
                open(file());
                log.info("Geo database updated (" + m.minusMonths(back) + "). IP geolocation by DB-IP (db-ip.com), CC BY 4.0.");
                return;
            } catch (Exception e) {
                last = e;
            }
        }
        throw last == null ? new IOException("no download") : last;
    }

    private void open(Path f) {
        try {
            Reader next = new Reader(f.toFile(), new CHMCache());
            Reader old = reader;
            reader = next;
            if (old != null) try { old.close(); } catch (IOException ignored) {}
        } catch (IOException e) {
            log.warning("Could not open geo database: " + e.getMessage());
        }
    }

    /** Null when unknown, private or on any error. Never throws. */
    @SuppressWarnings("unchecked")
    Place lookup(InetAddress ip) {
        Reader r = reader;
        if (r == null || ip == null) return null;
        if (ip.isAnyLocalAddress() || ip.isLoopbackAddress() || ip.isSiteLocalAddress() || ip.isLinkLocalAddress()) return null;
        try {
            Map<String, Object> rec = r.get(ip, Map.class);
            if (rec == null) return null;
            String country = code(rec.get("country"), "iso_code");
            String continent = code(rec.get("continent"), "code");
            if (country == null && continent == null) return null;
            return new Place(country, continent);
        } catch (Exception e) {
            return null;
        }
    }

    @SuppressWarnings("unchecked")
    private static String code(Object section, String key) {
        if (!(section instanceof Map)) return null;
        Object v = ((Map<String, Object>) section).get(key);
        return v == null ? null : v.toString().toUpperCase();
    }

    void close() {
        Reader r = reader;
        reader = null;
        if (r != null) try { r.close(); } catch (IOException ignored) {}
    }

    /** Stops a hostile or broken download from filling the disk. */
    private static final class LimitedStream extends java.io.FilterInputStream {
        private long left;
        LimitedStream(InputStream in, long max) { super(in); left = max; }
        @Override public int read() throws IOException { if (left-- <= 0) throw new IOException("download too large"); return super.read(); }
        @Override public int read(byte[] b, int off, int len) throws IOException {
            if (left <= 0) throw new IOException("download too large");
            int n = super.read(b, off, (int) Math.min(len, left));
            if (n > 0) left -= n;
            return n;
        }
    }
}
