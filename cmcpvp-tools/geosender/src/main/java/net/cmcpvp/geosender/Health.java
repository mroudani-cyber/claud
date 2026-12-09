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
    private record State(boolean up, int failures, long checked, long latencyMs) {}

    private final Map<String, State> states = new ConcurrentHashMap<>();

    boolean isUp(String region) {
        State s = states.get(region);
        return s == null || s.up(); // unknown yet: allow, the transfer itself fails safely
    }

    String describe(String region) {
        State s = states.get(region);
        if (s == null) return "not checked yet";
        return (s.up() ? "online" : "offline") + (s.up() ? " (" + s.latencyMs() + " ms from here)" : " (" + s.failures() + " failed checks)");
    }

    /** Blocking: run off the main thread. */
    void check(String region, String host, int port, int timeoutMs, int failuresBeforeDown) {
        long t0 = System.nanoTime();
        boolean ok = ping(host, port, timeoutMs);
        long ms = (System.nanoTime() - t0) / 1_000_000;
        states.compute(region, (k, old) -> {
            int f = ok ? 0 : (old == null ? 1 : old.failures() + 1);
            boolean up = ok || f < failuresBeforeDown && (old == null || old.up());
            return new State(up, f, System.currentTimeMillis(), ok ? ms : -1);
        });
    }

    static boolean ping(String host, int port, int timeoutMs) {
        if (host == null || host.isBlank() || host.equals("change-me")) return false;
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
            int id = readVarInt(in);
            return len > 0 && len < 1 << 21 && id == 0;
        } catch (IOException e) {
            return false;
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
