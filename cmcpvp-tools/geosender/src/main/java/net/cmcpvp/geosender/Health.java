package net.cmcpvp.geosender;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Pings the other regions the way a Minecraft client lists a server (handshake + status request).
 * A region only counts as down after several failures in a row, and up again after one success,
 * so a single lost packet never blocks transfers and a dead server never receives players.
 */
final class Health {
    private record State(String address, boolean up, int failures, long latencyMs, int players, int max) {}
    /** What a status ping told us; players and max are -1 when the server didn't say. */
    record Answer(int players, int max) {}


    private final Map<String, State> states = new ConcurrentHashMap<>();

    boolean isUp(String region) {
        State s = states.get(region);
        return s == null || s.up(); // unknown yet: allow, the transfer itself fails safely
    }

    /** It answered the last check, so it is really there (isUp also says yes when nothing is known yet). */
    boolean answered(String region) {
        State s = states.get(region);
        return s != null && s.up() && s.failures() == 0;
    }

    /** Free places at the last check, or a big number when the server doesn't say. */
    int room(String region) {
        State s = states.get(region);
        return s == null || s.max() <= 0 || s.players() < 0 ? Integer.MAX_VALUE : Math.max(0, s.max() - s.players());
    }

    /** Every slot taken at the last check. Unknown counts as not full. */
    boolean isFull(String region) {
        State s = states.get(region);
        return s != null && s.up() && s.max() > 0 && s.players() >= s.max();
    }

    /** Players online there, or -1 when unknown. */
    int players(String region) {
        State s = states.get(region);
        return s == null || !s.up() ? -1 : s.players();
    }

    String describe(String region) {
        State s = states.get(region);
        if (s == null) return "not checked yet";
        if (!s.up()) return "offline (" + s.failures() + " failed checks)";
        return "online (" + s.latencyMs() + " ms from here" + (s.players() < 0 ? "" : ", " + s.players() + "/" + s.max() + " players") + (isFull(region) ? ", full" : "") + ")";
    }

    /** Blocking: run off the main thread. */
    void check(String region, String host, int port, int timeoutMs, int failuresBeforeDown) {
        long t0 = System.nanoTime();
        Answer got = ping(host, port, timeoutMs);
        long ms = (System.nanoTime() - t0) / 1_000_000;
        String address = host + ":" + port;
        states.compute(region, (k, before) -> {
            State old = before != null && before.address().equals(address) ? before : null; // new address: old failures don't count
            if (got != null) return new State(address, true, 0, ms, got.players(), got.max());
            int f = old == null ? 1 : old.failures() + 1;
            boolean up = f < failuresBeforeDown && (old == null || old.up());
            return new State(address, up, f, -1, -1, -1);
        });
    }

    /** Null when the server didn't answer like a Minecraft server. */
    static Answer ping(String host, int port, int timeoutMs) {
        if (host == null || host.isBlank() || host.equals("change-me")) return null;
        try (Socket s = new Socket()) {
            s.connect(new InetSocketAddress(host, port), timeoutMs);
            s.setSoTimeout(timeoutMs);
            OutputStream out = s.getOutputStream();
            // handshake: id 0, protocol -1 (any), host, port, next state 1 (status)
            ByteArrayOutputStream hs = new ByteArrayOutputStream();
            varInt(hs, 0); varInt(hs, -1);
            byte[] h = host.getBytes(StandardCharsets.UTF_8);
            varInt(hs, h.length); hs.write(h);
            hs.write((port >> 8) & 0xFF); hs.write(port & 0xFF);
            varInt(hs, 1);
            packet(out, hs.toByteArray());
            packet(out, new byte[]{0}); // status request
            out.flush();
            DataInputStream in = new DataInputStream(s.getInputStream());
            int len = readVarInt(in);
            if (len <= 0 || len >= 1 << 21 || readVarInt(in) != 0) return null;
            int size = readVarInt(in);
            if (size <= 0 || size > len) return new Answer(-1, -1);
            byte[] json = new byte[size];
            in.readFully(json);
            return count(new String(json, StandardCharsets.UTF_8));
        } catch (IOException | RuntimeException e) {
            return null;
        }
    }

    private static Answer count(String json) {
        try {
            var pl = com.google.gson.JsonParser.parseString(json).getAsJsonObject().getAsJsonObject("players");
            return new Answer(pl.get("online").getAsInt(), pl.get("max").getAsInt());
        } catch (RuntimeException e) {
            return new Answer(-1, -1); // it answers, it just hides its player count
        }
    }

    private static void packet(OutputStream out, byte[] body) throws IOException {
        ByteArrayOutputStream b = new ByteArrayOutputStream();
        varInt(b, body.length);
        b.write(body);
        out.write(b.toByteArray());
    }

    private static void varInt(ByteArrayOutputStream o, int v) {
        while ((v & ~0x7F) != 0) { o.write((v & 0x7F) | 0x80); v >>>= 7; }
        o.write(v);
    }

    private static int readVarInt(DataInputStream in) throws IOException {
        int v = 0, n = 0, b;
        do {
            b = in.readUnsignedByte();
            v |= (b & 0x7F) << (7 * n++);
            if (n > 5) throw new IOException("varint too big");
        } while ((b & 0x80) != 0);
        return v;
    }
}
