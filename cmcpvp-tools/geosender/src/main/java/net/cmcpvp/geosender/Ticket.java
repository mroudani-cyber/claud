package net.cmcpvp.geosender;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * A signed, single-use transfer ticket, stored on the client as a Minecraft cookie
 * when one server sends the player to another.
 *
 *   payload = v1|name|uuid|ipHash|from|to|issuedMillis|nonce|auth|pref
 * A nonce starting with "r." means the other server was stopping, so the player can be offered the way back.
 *   ticket  = base64url(payload) "." base64url(HMAC-SHA256(secret, payload))
 *
 * The receiving server only trusts it when the signature matches, it is not expired,
 * it names this player and (optionally) comes from the same IP, it was meant for this
 * server, and its nonce has never been seen before.
 */
final class Ticket {
    /** Two hosts are rarely on exactly the same time. */
    private static final long CLOCK_DRIFT = 30_000;
    static final int MAX_BYTES = 4096; // cookies are capped at 5 KiB

    final String name, from, to, nonce, pref;
    final UUID uuid;
    final String ipHash;
    final long issued;
    final boolean auth;

    private Ticket(String name, UUID uuid, String ipHash, String from, String to, long issued, String nonce, boolean auth, String pref) {
        this.name = name; this.uuid = uuid; this.ipHash = ipHash; this.from = from; this.to = to;
        this.issued = issued; this.nonce = nonce; this.auth = auth; this.pref = pref;
    }

    private static final SecureRandom RNG = new SecureRandom();
    /** nonce -> expiry millis, so a ticket can never be replayed while it is still valid */
    private static final Map<String, Long> USED = new ConcurrentHashMap<>();

    static Ticket create(String name, UUID uuid, String ip, String secret, String from, String to, boolean auth, String pref, boolean stopping) {
        byte[] n = new byte[16];
        RNG.nextBytes(n);
        return new Ticket(name, uuid, ipHash(ip, secret), from, to, System.currentTimeMillis(),
                (stopping ? "r." : "") + Base64.getUrlEncoder().withoutPadding().encodeToString(n), auth, pref == null ? "" : pref);
    }

    boolean stopping() { return nonce.startsWith("r."); }

    byte[] encode(String secret) {
        String payload = String.join("|", "v1", name, uuid.toString(), ipHash, from, to,
                Long.toString(issued), nonce, auth ? "1" : "0", pref);
        Base64.Encoder b = Base64.getUrlEncoder().withoutPadding();
        String t = b.encodeToString(payload.getBytes(StandardCharsets.UTF_8)) + "." + b.encodeToString(hmac(secret, payload));
        return t.getBytes(StandardCharsets.US_ASCII);
    }

    /** Result of checking an incoming ticket. ticket is null unless ok. */
    record Check(Ticket ticket, String problem) {
        boolean ok() { return ticket != null; }
    }

    static Check verify(byte[] raw, String secret, String expectName, UUID expectUuid, String ip, String thisServer,
                        long lifetimeMillis, boolean bindIp) {
        if (raw == null || raw.length == 0) return new Check(null, "no ticket");
        if (raw.length > MAX_BYTES) return new Check(null, "ticket too large");
        try {
            String s = new String(raw, StandardCharsets.US_ASCII);
            int dot = s.indexOf('.');
            if (dot <= 0) return new Check(null, "malformed");
            Base64.Decoder d = Base64.getUrlDecoder();
            String payload = new String(d.decode(s.substring(0, dot)), StandardCharsets.UTF_8);
            byte[] sig = d.decode(s.substring(dot + 1));
            // constant-time compare, so the signature can't be guessed byte by byte
            if (!MessageDigest.isEqual(sig, hmac(secret, payload))) return new Check(null, "bad signature");
            String[] p = payload.split("\\|", -1);
            if (p.length != 10 || !"v1".equals(p[0])) return new Check(null, "unknown format");
            Ticket t = new Ticket(p[1], UUID.fromString(p[2]), p[3], p[4], p[5], Long.parseLong(p[6]), p[7], "1".equals(p[8]), p[9]);
            long now = System.currentTimeMillis();
            if (t.issued > now + CLOCK_DRIFT) return new Check(null, "the clock on " + t.from + " is " + (t.issued - now) / 1000 + " s ahead of this one, fix the server time");
            if (now - t.issued > lifetimeMillis) return new Check(null, "expired " + (now - t.issued - lifetimeMillis) / 1000 + " s ago, or the server clocks differ");
            if (!t.name.equalsIgnoreCase(expectName) || !t.uuid.equals(expectUuid)) return new Check(null, "wrong player");
            if (bindIp && !MessageDigest.isEqual(t.ipHash.getBytes(StandardCharsets.US_ASCII), ipHash(ip, secret).getBytes(StandardCharsets.US_ASCII)))
                return new Check(null, "different IP");
            if (!t.to.equalsIgnoreCase(thisServer)) return new Check(null, "meant for " + t.to);
            sweep(now);
            if (USED.putIfAbsent(t.nonce, t.issued + lifetimeMillis) != null) return new Check(null, "already used");
            return new Check(t, null);
        } catch (RuntimeException e) {
            return new Check(null, "malformed");
        }
    }

    private static void sweep(long now) {
        if (USED.size() > 256) USED.entrySet().removeIf(e -> e.getValue() < now);
    }

    /** IPs are never stored in clear in the ticket: only a keyed hash. */
    private static String ipHash(String ip, String secret) {
        byte[] h = hmac(secret, "ip:" + (ip == null ? "" : ip));
        return Base64.getUrlEncoder().withoutPadding().encodeToString(java.util.Arrays.copyOf(h, 12));
    }

    private static byte[] hmac(String secret, String data) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            return mac.doFinal(data.getBytes(StandardCharsets.UTF_8));
        } catch (Exception e) {
            throw new IllegalStateException("HMAC unavailable", e);
        }
    }

    static String newSecret() {
        byte[] b = new byte[32];
        RNG.nextBytes(b);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(b);
    }
}
