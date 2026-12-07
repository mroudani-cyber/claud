package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.StoryManager;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * /update          download the newest Unstable SMP from GitHub, then restart safely
 * /update check    only check and download (installs on the next restart)
 * /update restart  restart safely now, no update check
 * /update cancel   stop a restart countdown
 *
 * "Safely" = nobody loses progress:
 *  - running replays are ended first (the story keeps the player's real inventory
 *    and position for a replay only in memory - a plain restart would lose them)
 *  - watchers get their game mode back
 *  - parties, character picks and watch state are written, a backup zip is made
 *  - then the normal Minecraft stop, which saves the world, players and story data.
 *
 * Minecraft can't start itself again: run the server with the start script from the
 * README (it starts it again after it stops), or turn on auto-restart in your host's panel.
 */
final class Restart {
    private static final int COUNTDOWN = 15; // seconds
    private static long stopAt = -1, ticks;
    private static String why = "";
    private static volatile boolean busy;

    private Restart() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("update").requires(class_2170.method_71774(class_2170.field_31839))
            .executes(c -> update(c.getSource(), true))
            .then(class_2170.method_9247("check").executes(c -> update(c.getSource(), false)))
            .then(class_2170.method_9247("restart").executes(c -> {
                schedule(c.getSource().method_9211(), "Server restart");
                return 1;
            }))
            .then(class_2170.method_9247("cancel").executes(c -> {
                boolean was = stopAt >= 0;
                stopAt = -1;
                if (was) broadcast(c.getSource().method_9211(), "Restart cancelled.", class_124.field_1060);
                else reply(c.getSource(), "No restart is planned.", class_124.field_1080);
                return was ? 1 : 0;
            })));
    }

    private static void reply(class_2168 src, String msg, class_124 color) {
        src.method_9226(() -> class_2561.method_43470(msg).method_27692(color), true);
    }

    private static int update(class_2168 src, boolean restart) {
        MinecraftServer server = src.method_9211();
        if (busy) {
            reply(src, "Already checking for an update...", class_124.field_1080);
            return 0;
        }
        busy = true;
        reply(src, "Unstable SMP " + Updater.VERSION + ": checking GitHub (" + SmpConfig.get().updateRepo + ")...", class_124.field_1065);
        Thread t = new Thread(() -> {
            String ver = null, err = null;
            try {
                ver = Updater.checkNow();
            } catch (Throwable e) {
                err = e.getMessage() != null ? e.getMessage() : e.toString();
                UnstableSmp.LOG.warn("/update failed", e);
            } finally {
                busy = false;
            }
            final String v = ver, e = err;
            server.execute(() -> {
                if (e != null) {
                    reply(src, "Update failed: " + e + ". Nothing was changed.", class_124.field_1061);
                } else if (v == null) {
                    reply(src, "Already on the newest version (" + Updater.VERSION + ").", class_124.field_1060);
                } else if (!restart) {
                    reply(src, "Unstable SMP " + v + " downloaded - it starts with the next restart (/update restart).", class_124.field_1060);
                } else {
                    reply(src, "Unstable SMP " + v + " downloaded.", class_124.field_1060);
                    schedule(server, "Updating to Unstable SMP " + v);
                }
            });
        }, "UnstableSMP-Update");
        t.setDaemon(true);
        t.start();
        return 1;
    }

    static void schedule(MinecraftServer server, String reason) {
        why = reason;
        stopAt = ticks + COUNTDOWN * 20L;
        broadcast(server, reason + " - the server restarts in " + COUNTDOWN + " seconds. Your progress is saved.", class_124.field_1065);
    }

    private static void broadcast(MinecraftServer server, String msg, class_124 color) {
        class_2561 line = class_2561.method_43470("[Unstable SMP] ").method_27692(class_124.field_1065)
            .method_10852(class_2561.method_43470(msg).method_27692(color));
        server.method_3760().method_43514(line, false);
        UnstableSmp.LOG.info("[Unstable SMP] {}", msg);
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (stopAt < 0) return;
        long left = stopAt - ticks;
        if (left > 0 && left % 20 == 0) {
            long s = left / 20;
            if (s == 10 || s <= 5) broadcast(server, "Restarting in " + s + "...", class_124.field_1054);
        }
        if (left > 0) return;
        stopAt = -1;
        broadcast(server, why + " - saving and restarting now. See you in a moment!", class_124.field_1065);
        prepare(server);
        server.method_3747(false); // normal stop: saves worlds, players and the stories' data
    }

    /** Everything the stories keep only in memory, put somewhere safe. */
    private static void prepare(MinecraftServer server) {
        boolean story = !Journey.kingdomsWorld();
        if (story) {
            for (class_3222 p : server.method_3760().method_14571()) {
                try {
                    if (Party.isLeader(p) && StoryManager.inReplay(p)) StoryManager.endReplay(p, false);
                } catch (Throwable t) {
                    UnstableSmp.LOG.warn("Could not end {}'s replay before the restart: {}", p.method_7334().name(), t.toString());
                }
            }
            try {
                Watch.releaseAll(server);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("Watch release failed: {}", t.toString());
            }
            try {
                PartySaver.save();
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("Party save failed: {}", t.toString());
            }
            CharacterMenu.save();
        }
        Extras.backup(server, "restart");
    }
}
