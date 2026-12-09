package net.cmcpvp.geosender.login;

import org.mindrot.jbcrypt.BCrypt;

import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.HexFormat;
import java.util.Locale;

/**
 * Password hashing. New passwords: PBKDF2-HMAC-SHA256, 210,000 rounds, 16-byte random salt.
 * Also checks hashes imported from AuthMe (SHA256 and BCRYPT), so imported players keep their password;
 * those are upgraded to PBKDF2 the first time the player logs in.
 */
final class Passwords {
    private Passwords() {}

    private static final int ROUNDS = 210_000;
    private static final SecureRandom RNG = new SecureRandom();

    static String hash(String password) {
        byte[] salt = new byte[16];
        RNG.nextBytes(salt);
        return "pbkdf2$" + ROUNDS + "$" + b64(salt) + "$" + b64(pbkdf2(password, salt, ROUNDS));
    }

    static boolean verify(String password, String stored) {
        if (password == null || stored == null || stored.isEmpty()) return false;
        try {
            if (stored.startsWith("pbkdf2$")) {
                String[] p = stored.split("\\$");
                if (p.length != 4) return false;
                int rounds = Integer.parseInt(p[1]);
                if (rounds < 1000 || rounds > 5_000_000) return false;
                byte[] salt = Base64.getUrlDecoder().decode(p[2]);
                byte[] want = Base64.getUrlDecoder().decode(p[3]);
                return MessageDigest.isEqual(want, pbkdf2(password, salt, rounds));
            }
            if (stored.startsWith("$SHA$")) { // AuthMe SHA256: $SHA$salt$sha256(sha256(password) + salt)
                String[] p = stored.split("\\$");
                if (p.length != 4) return false;
                String calc = sha256(sha256(password) + p[2]);
                return MessageDigest.isEqual(calc.getBytes(StandardCharsets.US_ASCII), p[3].toLowerCase(Locale.ROOT).getBytes(StandardCharsets.US_ASCII));
            }
            if (stored.startsWith("$2a$") || stored.startsWith("$2b$") || stored.startsWith("$2y$")) {
                return BCrypt.checkpw(password, "$2a$" + stored.substring(4)); // jBCrypt only reads the $2a$ prefix
            }
        } catch (RuntimeException e) {
            return false;
        }
        return false;
    }

    /** True when the stored hash is an older kind and should be replaced after a correct login. */
    static boolean needsUpgrade(String stored) {
        return stored == null || !stored.startsWith("pbkdf2$" + ROUNDS + "$");
    }

    private static byte[] pbkdf2(String password, byte[] salt, int rounds) {
        try {
            PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, rounds, 256);
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private static String sha256(String s) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private static String b64(byte[] b) { return Base64.getUrlEncoder().withoutPadding().encodeToString(b); }
}
