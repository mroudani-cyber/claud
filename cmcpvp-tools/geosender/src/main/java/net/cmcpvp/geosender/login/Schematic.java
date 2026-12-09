package net.cmcpvp.geosender.login;

import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.BlockState;
import org.bukkit.block.Shelf;
import org.bukkit.block.data.BlockData;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.Plugin;

import java.io.File;
import java.io.IOException;
import java.util.*;
import java.util.logging.Logger;

/**
 * A Sponge schematic (.schem, versions 2 and 3, as WorldEdit/FAWE save them), pasted without WorldEdit.
 * Only non-air blocks are kept, so pasting into an empty world is fast.
 */
final class Schematic {
    final int width, height, length;
    /** Where the player stood when the build was copied (usually the spawn), relative to the schematic's corner. */
    final int originX, originY, originZ;
    private final String[] palette;
    private final int[] positions;   // packed index of each non-air block
    private final int[] states;      // palette id of each non-air block
    private final List<int[]> shelfPos = new ArrayList<>();
    private final List<List<Map<String, Object>>> shelfItems = new ArrayList<>();

    @SuppressWarnings("unchecked")
    private Schematic(Map<String, Object> root) throws IOException {
        Map<String, Object> s = root.containsKey("Schematic") ? (Map<String, Object>) root.get("Schematic") : root;
        width = num(s.get("Width")); height = num(s.get("Height")); length = num(s.get("Length"));
        if (width <= 0 || height <= 0 || length <= 0 || (long) width * height * length > 50_000_000L)
            throw new IOException("schematic size is not valid");
        int[] off = s.get("Offset") instanceof int[] o && o.length == 3 ? o : new int[3];
        originX = -off[0]; originY = -off[1]; originZ = -off[2];

        Map<String, Object> blocks = s.containsKey("Blocks") ? (Map<String, Object>) s.get("Blocks") : s; // v3 nests them
        Map<String, Object> pal = (Map<String, Object>) blocks.get("Palette");
        byte[] data = (byte[]) (blocks.containsKey("Data") ? blocks.get("Data") : blocks.get("BlockData"));
        if (pal == null || data == null) throw new IOException("schematic has no blocks");
        palette = new String[pal.size()];
        for (Map.Entry<String, Object> e : pal.entrySet()) {
            int id = num(e.getValue());
            if (id < 0 || id >= palette.length) throw new IOException("bad palette");
            palette[id] = e.getKey();
        }

        int total = width * height * length;
        int[] pos = new int[1 << 16], st = new int[1 << 16];
        int count = 0, i = 0;
        for (int index = 0; index < total; index++) {
            int value = 0, shift = 0;
            while (true) {
                if (i >= data.length) throw new IOException("schematic data ends early");
                int b = data[i++];
                value |= (b & 0x7F) << shift;
                if ((b & 0x80) == 0) break;
                shift += 7;
                if (shift > 28) throw new IOException("bad schematic data");
            }
            if (value < 0 || value >= palette.length) throw new IOException("bad palette id");
            if (palette[value].startsWith("minecraft:air") || palette[value].startsWith("minecraft:cave_air")
                    || palette[value].startsWith("minecraft:void_air")) continue;
            if (count == pos.length) { pos = Arrays.copyOf(pos, count * 2); st = Arrays.copyOf(st, count * 2); }
            pos[count] = index; st[count] = value; count++;
        }
        positions = Arrays.copyOf(pos, count);
        states = Arrays.copyOf(st, count);

        Object be = blocks.get("BlockEntities");
        if (be instanceof List<?> list) for (Object o : list) {
            if (!(o instanceof Map<?, ?> m)) continue;
            Map<String, Object> e = (Map<String, Object>) m;
            String id = String.valueOf(e.get("Id"));
            Map<String, Object> d = e.get("Data") instanceof Map<?, ?> dm ? (Map<String, Object>) dm : e;
            if (id.endsWith(":shelf") && e.get("Pos") instanceof int[] p && d.get("Items") instanceof List<?> items) {
                shelfPos.add(p);
                shelfItems.add((List<Map<String, Object>>) items);
            }
        }
    }

    static Schematic load(File f) throws IOException {
        return new Schematic(Nbt.read(f));
    }

    int blockCount() { return positions.length; }

    private static int num(Object o) { return o instanceof Number n ? n.intValue() : 0; }

    /** Newer blocks this server may not know, swapped for the closest ones it does. */
    private static final String[][] SWAPS = {
            {"polished_cinnabar_", "red_nether_brick_"}, {"polished_cinnabar", "red_nether_bricks"},
            {"cinnabar_brick_", "red_nether_brick_"}, {"cinnabar_bricks", "red_nether_bricks"},
            {"chiseled_cinnabar", "chiseled_red_sandstone"}, {"cinnabar", "red_nether_bricks"},
            {"polished_sulfur_", "smooth_sandstone_"}, {"polished_sulfur", "smooth_sandstone"},
            {"sulfur_brick_", "sandstone_"}, {"sulfur_bricks", "cut_sandstone"},
            {"chiseled_sulfur", "chiseled_sandstone"}, {"sulfur", "sandstone"},
            {"_wool_slab", "_carpet"}, {"_wool_stairs", "_wool"},
    };

    /** Turns palette entries into this server's block data, with fallbacks. Main thread (createBlockData). */
    private BlockData[] resolve(Logger log) {
        BlockData[] out = new BlockData[palette.length];
        Set<String> missing = new TreeSet<>();
        for (int i = 0; i < palette.length; i++) {
            String s = palette[i];
            BlockData d = tryData(s);
            if (d == null) {
                String base = s.contains("[") ? s.substring(0, s.indexOf('[')) : s;
                String props = s.contains("[") ? s.substring(s.indexOf('[')) : "";
                for (String[] sw : SWAPS) if (base.contains(sw[0])) {
                    String nb = base.replace(sw[0], sw[1]);
                    d = tryData(nb + props);
                    if (d == null) d = tryData(nb);
                    break;
                }
                if (d == null) d = tryData(base); // same block, properties this version doesn't have
                if (d == null) missing.add(base);
            }
            out[i] = d;
        }
        if (!missing.isEmpty()) log.warning("Login build: " + missing.size() + " block types this server doesn't know were left out: " + missing);
        return out;
    }

    private static BlockData tryData(String s) {
        try { return Bukkit.createBlockData(s); } catch (IllegalArgumentException e) { return null; }
    }

    /**
     * Pastes so the schematic's origin lands on (x, y, z). Spread over ticks so the server never freezes.
     * Calls done(true) when finished, done(false) if it failed.
     */
    void paste(Plugin plugin, World w, int x, int y, int z, java.util.function.Consumer<Boolean> done) {
        BlockData[] data = resolve(plugin.getLogger());
        int bx = x - originX, by = y - originY, bz = z - originZ;
        int area = width * length;
        // load every chunk the build touches first
        int cx0 = bx >> 4, cz0 = bz >> 4, cx1 = (bx + width - 1) >> 4, cz1 = (bz + length - 1) >> 4;
        for (int cx = cx0; cx <= cx1; cx++) for (int cz = cz0; cz <= cz1; cz++) w.getChunkAt(cx, cz).addPluginChunkTicket(plugin);
        int perTick = 40_000;
        int[] next = {0};
        Bukkit.getScheduler().runTaskTimer(plugin, task -> {
            try {
                int end = Math.min(positions.length, next[0] + perTick);
                for (int k = next[0]; k < end; k++) {
                    BlockData d = data[states[k]];
                    if (d == null) continue;
                    int idx = positions[k];
                    int py = idx / area, rem = idx % area, pz = rem / width, px = rem % width;
                    int wy = by + py;
                    if (wy < w.getMinHeight() || wy >= w.getMaxHeight()) continue;
                    w.getBlockAt(bx + px, wy, bz + pz).setBlockData(d, false);
                }
                next[0] = end;
                if (end >= positions.length) {
                    task.cancel();
                    fillShelves(w, bx, by, bz);
                    for (int cx = cx0; cx <= cx1; cx++) for (int cz = cz0; cz <= cz1; cz++) w.getChunkAt(cx, cz).removePluginChunkTicket(plugin);
                    done.accept(true);
                }
            } catch (Throwable t) {
                task.cancel();
                plugin.getLogger().warning("Login build paste failed: " + t);
                done.accept(false);
            }
        }, 1L, 1L);
    }

    private void fillShelves(World w, int bx, int by, int bz) {
        for (int i = 0; i < shelfPos.size(); i++) {
            int[] p = shelfPos.get(i);
            Block b = w.getBlockAt(bx + p[0], by + p[1], bz + p[2]);
            BlockState st = b.getState(false);
            if (!(st instanceof Shelf shelf)) continue;
            for (Map<String, Object> it : shelfItems.get(i)) {
                Material m = Material.matchMaterial(String.valueOf(it.get("id")));
                int slot = num(it.get("Slot")), count = Math.max(1, num(it.get("count")));
                if (m == null || !m.isItem() || slot < 0 || slot >= shelf.getInventory().getSize()) continue;
                shelf.getInventory().setItem(slot, new ItemStack(m, Math.min(count, m.getMaxStackSize())));
            }
        }
    }
}
