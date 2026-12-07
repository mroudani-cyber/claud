package dev.unstablesmp;

import dev.unstablekingdoms.UnstableKingdoms;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/**
 * Both stories dress their characters in VexBot kits. Unstable Kingdoms carries
 * them (709 kits, including all but one the story uses) and copies them into
 * vexbot_kits/ only ONCE per version - if that was skipped or the folder was
 * reset, the story logs "VexBot kit '...' is missing" and uses a stand-in.
 * This puts back any missing kit on every server start. Existing kits (yours,
 * or edited ones) are never overwritten.
 */
final class KitRepair {
    private KitRepair() {}

    static void run() {
        Path dir = Path.of("vexbot_kits");
        int restored = 0, total = 0;
        try (InputStream idx = UnstableKingdoms.class.getResourceAsStream("/assets/unstablekingdoms/kits_index.txt")) {
            if (idx == null) {
                UnstableSmp.LOG.warn("Kit check: Unstable Kingdoms' kit list not found");
                return;
            }
            List<String> names = new String(idx.readAllBytes(), StandardCharsets.UTF_8).lines().map(String::trim)
                .filter(n -> n.endsWith(".json") && !n.contains("/") && !n.contains("\\") && !n.contains("..")).toList();
            Files.createDirectories(dir);
            for (String n : names) {
                total++;
                Path target = dir.resolve(n);
                if (Files.exists(target)) continue;
                try (InputStream in = UnstableKingdoms.class.getResourceAsStream("/assets/unstablekingdoms/kits/" + n)) {
                    if (in != null) {
                        Files.copy(in, target);
                        restored++;
                    }
                }
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Kit check failed: {}", e.toString());
            return;
        }
        if (restored > 0) UnstableSmp.LOG.info("Kit check: restored {} missing VexBot kits into {} ({} total)", restored, dir.toAbsolutePath(), total);
        else UnstableSmp.LOG.info("Kit check: all {} VexBot kits present", total);
    }
}
