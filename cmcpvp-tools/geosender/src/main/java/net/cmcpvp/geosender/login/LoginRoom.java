package net.cmcpvp.geosender.login;

import org.bukkit.*;
import org.bukkit.block.BlockFace;
import org.bukkit.entity.BlockDisplay;
import org.bukkit.entity.Display;
import org.bukkit.entity.Entity;
import org.bukkit.entity.TextDisplay;
import org.bukkit.generator.ChunkGenerator;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Transformation;
import org.joml.AxisAngle4f;
import org.joml.Vector3f;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

/**
 * The login world: an empty world with the spawn build pasted in it (once), the spot where players stand,
 * and the computer screen floating in front of them.
 */
final class LoginRoom {
    /** Where the build's spawn point lands in the login world. */
    private static final int OX = 0, OY = 100, OZ = 0;

    private final JavaPlugin plugin;
    private World world;
    private Location spot;
    private BlockFace facing = BlockFace.SOUTH;
    private final List<Entity> frame = new ArrayList<>();
    private volatile boolean ready;

    LoginRoom(JavaPlugin plugin) { this.plugin = plugin; }

    static final class Void extends ChunkGenerator {} // generates nothing: an empty sky world

    World world() { return world; }
    Location spot() { return spot.clone(); }
    boolean ready() { return ready; }

    /** Main thread. Creates or loads the world, pastes the build if it changed, places the screen. */
    void open(String worldName, File buildFile, long timeOfDay) {
        world = Bukkit.getWorld(worldName);
        if (world == null) {
            world = new WorldCreator(worldName).generator(new Void()).environment(World.Environment.NORMAL)
                    .generateStructures(false).type(WorldType.FLAT).createWorld();
        }
        if (world == null) throw new IllegalStateException("could not create the login world");
        world.setDifficulty(Difficulty.PEACEFUL);
        world.setGameRule(GameRules.ADVANCE_TIME, false);
        world.setGameRule(GameRules.ADVANCE_WEATHER, false);
        world.setGameRule(GameRules.SPAWN_MOBS, false);
        world.setGameRule(GameRules.SHOW_ADVANCEMENT_MESSAGES, false);
        world.setTime(timeOfDay);
        world.setStorm(false);
        world.setAutoSave(true);

        File marker = new File(plugin.getDataFolder(), "login/.pasted");
        String stamp = buildFile.isFile() ? buildFile.getName() + ":" + buildFile.length() + ":" + buildFile.lastModified() : "none";
        String done = "";
        try { if (marker.isFile()) done = Files.readString(marker.toPath(), StandardCharsets.UTF_8).trim(); } catch (Exception ignored) {}

        spot = new Location(world, OX + 0.5, OY, OZ + 0.5);
        world.getChunkAt(spot).addPluginChunkTicket(plugin);

        if (!buildFile.isFile()) {
            platform();
            finish(BlockFace.SOUTH);
            return;
        }
        if (stamp.equals(done)) {
            finish(bestFacing());
            return;
        }
        String finalStamp = stamp;
        plugin.getLogger().info("Reading the login build " + buildFile.getName() + "...");
        Bukkit.getScheduler().runTaskAsynchronously(plugin, () -> {
            try {
                Schematic s = Schematic.load(buildFile);
                Bukkit.getScheduler().runTask(plugin, () -> {
                    plugin.getLogger().info("Pasting the login build (" + s.blockCount() + " blocks, a few seconds)...");
                    // players who join meanwhile still get a floor under them
                    platform();
                    s.paste(plugin, world, OX, OY, OZ, ok -> {
                        if (ok) {
                            try { marker.getParentFile().mkdirs(); Files.writeString(marker.toPath(), finalStamp, StandardCharsets.UTF_8); } catch (Exception ignored) {}
                            plugin.getLogger().info("Login build pasted.");
                        }
                        finish(bestFacing());
                    });
                });
            } catch (Exception e) {
                plugin.getLogger().warning("Could not read the login build " + buildFile.getName() + ": " + e.getMessage() + ". Using a plain platform.");
                Bukkit.getScheduler().runTask(plugin, () -> { platform(); finish(BlockFace.SOUTH); });
            }
        });
        finish(BlockFace.SOUTH); // usable right away; re-placed once the build is in
    }

    /** A small floor under the spot, only where nothing is built. */
    private void platform() {
        for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) {
            var b = world.getBlockAt(OX + x, OY - 1, OZ + z);
            if (b.getType().isAir()) b.setType(x == 0 && z == 0 ? Material.GOLD_BLOCK : Material.POLISHED_BLACKSTONE, false);
        }
    }

    /** The direction with the most open space in front of the spot, so the screen never sits inside a wall. */
    private BlockFace bestFacing() {
        BlockFace best = BlockFace.SOUTH;
        int bestOpen = -1;
        for (BlockFace f : new BlockFace[]{BlockFace.SOUTH, BlockFace.EAST, BlockFace.NORTH, BlockFace.WEST}) {
            int open = 0;
            for (int i = 1; i <= 12; i++) {
                boolean clear = true;
                for (int up = 0; up <= 3; up++)
                    if (!world.getBlockAt(OX + f.getModX() * i, OY + up, OZ + f.getModZ() * i).isPassable()) { clear = false; break; }
                if (!clear) break;
                open++;
            }
            if (open > bestOpen) { bestOpen = open; best = f; }
        }
        return best;
    }

    private void finish(BlockFace f) {
        facing = f;
        spot.setYaw(yaw(f));
        spot.setPitch(0);
        world.setSpawnLocation(spot);
        buildFrame();
        ready = true;
    }

    private static float yaw(BlockFace f) {
        return switch (f) { case NORTH -> 180f; case EAST -> -90f; case WEST -> 90f; default -> 0f; };
    }

    // ------------------------------------------------------------------ the computer screen
    private static final float W = 3.6f, H = 2.1f, T = 0.12f, DIST = 3.4f, EYE = 1.62f;

    private Location screenCenter() {
        return spot.clone().add(facing.getModX() * DIST, EYE, facing.getModZ() * DIST);
    }

    private void buildFrame() {
        frame.forEach(Entity::remove);
        frame.clear();
        Location c = screenCenter();
        boolean alongX = facing.getModX() != 0; // looking along X: the screen spans Z
        frame.add(box(c, alongX, W + 0.22f, H + 0.22f, T, Material.BLACK_CONCRETE, 0));                // bezel
        frame.add(box(c, alongX, W + 0.30f, 0.05f, T + 0.02f, Material.RED_CONCRETE, -(H / 2 + 0.16f))); // red light strip
        frame.add(box(c, alongX, 0.10f, 0.06f, T + 0.04f, Material.REDSTONE_LAMP, -(H / 2 + 0.06f)));    // power light
    }

    private BlockDisplay box(Location center, boolean alongX, float w, float h, float t, Material m, float dy) {
        float sx = alongX ? t : w, sz = alongX ? w : t;
        Location at = center.clone().add(0, dy, 0);
        at.setYaw(0); at.setPitch(0);
        return world.spawn(at, BlockDisplay.class, d -> {
            d.setBlock(m.createBlockData());
            d.setPersistent(false);
            d.setBrightness(new Display.Brightness(15, 15));
            d.setTransformation(new Transformation(new Vector3f(-sx / 2, -h / 2, -sz / 2), new AxisAngle4f(),
                    new Vector3f(sx, h, sz), new AxisAngle4f()));
        });
    }

    /** One player's own screen text, visible only to them. Placed just in front of the bezel. */
    TextDisplay screenFor(org.bukkit.entity.Player p) {
        Location c = screenCenter().subtract(facing.getModX() * (T / 2 + 0.03), 0, facing.getModZ() * (T / 2 + 0.03));
        c.setYaw(yaw(facing.getOppositeFace()));
        c.setPitch(0);
        c.add(0, -H / 2 + 0.08, 0); // text grows upwards from its anchor
        return world.spawn(c, TextDisplay.class, d -> {
            d.setPersistent(false);
            d.setVisibleByDefault(false);
            d.setBillboard(Display.Billboard.FIXED);
            d.setBrightness(new Display.Brightness(15, 15));
            d.setAlignment(TextDisplay.TextAlignment.CENTER);
            d.setLineWidth(170);
            d.setShadowed(false);
            d.setDefaultBackground(false);
            d.setBackgroundColor(Color.fromARGB(255, 10, 10, 14));
            float s = 0.8f;
            d.setTransformation(new Transformation(new Vector3f(), new AxisAngle4f(), new Vector3f(s, s, s), new AxisAngle4f()));
            p.showEntity(plugin, d);
        });
    }

    void close() {
        frame.forEach(Entity::remove);
        frame.clear();
    }
}
