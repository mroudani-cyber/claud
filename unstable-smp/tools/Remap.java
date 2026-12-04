import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

/**
 * Remaps the official (obfuscated) Minecraft server jar to Fabric intermediary
 * names using a tiny v1 file. Method/field names are looked up through the
 * class hierarchy, because intermediary lists an inherited method only on the
 * class or interface that first declares it.
 */
public class Remap {
    static final Map<String, String> M = new HashMap<>();
    static final Map<String, List<String>> SUPERS = new HashMap<>();

    static String lookup(String owner, String key, Set<String> seen) {
        if (owner == null || !seen.add(owner)) return null;
        String v = M.get(owner + "." + key);
        if (v != null) return v;
        for (String s : SUPERS.getOrDefault(owner, List.of())) {
            v = lookup(s, key, seen);
            if (v != null) return v;
        }
        return null;
    }

    public static void main(String[] a) throws Exception {
        for (String l : Files.readAllLines(Path.of(a[0]))) {
            String[] p = l.split("\t");
            switch (p[0]) {
                case "CLASS" -> M.put(p[1], p[2]);
                case "FIELD" -> M.put(p[1] + "." + p[3], p[4]);
                case "METHOD" -> M.put(p[1] + "." + p[3] + p[2], p[4]);
                default -> {}
            }
        }
        Map<String, byte[]> classes = new LinkedHashMap<>();
        try (ZipInputStream in = new ZipInputStream(new FileInputStream(a[1]))) {
            ZipEntry e;
            while ((e = in.getNextEntry()) != null) {
                if (!e.getName().endsWith(".class")) continue;
                byte[] b = in.readAllBytes();
                ClassReader cr = new ClassReader(b);
                List<String> sup = new ArrayList<>();
                if (cr.getSuperName() != null) sup.add(cr.getSuperName());
                sup.addAll(Arrays.asList(cr.getInterfaces()));
                SUPERS.put(cr.getClassName(), sup);
                classes.put(cr.getClassName(), b);
            }
        }
        Remapper r = new Remapper() {
            @Override public String map(String n) { return M.getOrDefault(n, n); }
            @Override public String mapMethodName(String owner, String name, String desc) {
                if (name.startsWith("<")) return name;
                String v = lookup(owner, name + desc, new HashSet<>());
                return v != null ? v : name;
            }
            @Override public String mapFieldName(String owner, String name, String desc) {
                String v = lookup(owner, name, new HashSet<>());
                return v != null ? v : name;
            }
        };
        try (ZipOutputStream out = new ZipOutputStream(new FileOutputStream(a[2]))) {
            for (var en : classes.entrySet()) {
                ClassReader cr = new ClassReader(en.getValue());
                ClassWriter cw = new ClassWriter(0);
                cr.accept(new ClassRemapper(cw, r), 0);
                out.putNextEntry(new ZipEntry(r.map(en.getKey()) + ".class"));
                out.write(cw.toByteArray());
                out.closeEntry();
            }
        }
    }
}
