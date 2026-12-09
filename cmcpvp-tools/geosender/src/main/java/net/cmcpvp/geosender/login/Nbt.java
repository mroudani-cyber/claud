package net.cmcpvp.geosender.login;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Minimal reader for gzipped NBT (what .schem files are). Compounds become Maps, lists become Lists. */
final class Nbt {
    private Nbt() {}

    /** Hard cap on what one file may make us allocate, so a broken or hostile file can't eat the heap. */
    private static final int MAX_ARRAY = 64 * 1024 * 1024;

    @SuppressWarnings("unchecked")
    static Map<String, Object> read(File f) throws IOException {
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(new FileInputStream(f), 1 << 16)))) {
            int type = in.readUnsignedByte();
            if (type != 10) throw new IOException("not an NBT compound");
            in.readUTF();
            return (Map<String, Object>) tag(in, 10, 0);
        }
    }

    private static Object tag(DataInputStream in, int type, int depth) throws IOException {
        if (depth > 64) throw new IOException("NBT nested too deep");
        switch (type) {
            case 1: return in.readByte();
            case 2: return in.readShort();
            case 3: return in.readInt();
            case 4: return in.readLong();
            case 5: return in.readFloat();
            case 6: return in.readDouble();
            case 7: { byte[] b = new byte[len(in)]; in.readFully(b); return b; }
            case 8: { byte[] b = new byte[in.readUnsignedShort()]; in.readFully(b); return new String(b, StandardCharsets.UTF_8); }
            case 9: {
                int et = in.readUnsignedByte(), n = len(in);
                List<Object> l = new ArrayList<>(Math.min(n, 4096));
                for (int i = 0; i < n; i++) l.add(tag(in, et, depth + 1));
                return l;
            }
            case 10: {
                Map<String, Object> m = new LinkedHashMap<>();
                while (true) {
                    int t = in.readUnsignedByte();
                    if (t == 0) return m;
                    String k = in.readUTF();
                    m.put(k, tag(in, t, depth + 1));
                }
            }
            case 11: { int n = len(in); int[] a = new int[n]; for (int i = 0; i < n; i++) a[i] = in.readInt(); return a; }
            case 12: { int n = len(in); long[] a = new long[n]; for (int i = 0; i < n; i++) a[i] = in.readLong(); return a; }
            default: throw new IOException("unknown NBT tag " + type);
        }
    }

    private static int len(DataInputStream in) throws IOException {
        int n = in.readInt();
        if (n < 0 || n > MAX_ARRAY) throw new IOException("NBT array too large");
        return n;
    }
}
