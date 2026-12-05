package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryManager;
import dev.unstablekingdoms.KingdomsWorld;
import java.nio.file.Files;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;
import net.minecraft.class_9151;
import net.minecraft.server.MinecraftServer;

/**
 * The order of play: Unstable Story first, then Unstable Kingdoms.
 * The two run in separate worlds of the same server: /kingdoms and /story switch the server's
 * world (save, restart into the other world, everyone comes along). Only if kingdomsHost /
 * storyHost are set in the config are players sent to a separate server instead.
 *
 *   /kingdoms  (story server)   go to Unstable Kingdoms
 *   /story     (kingdoms server) go back to Unstable Story
 */
final class Journey {
    private static final Set<UUID> TOLD = new HashSet<>();
    /** Kingdoms server: players to send back to the story, with the tick to do it. */
    private static final Map<UUID, Long> BOUNCE = new HashMap<>();
    private static long ticks;

    private Journey() {}

    static boolean kingdomsWorld() {
        try {
            return KingdomsWorld.active();
        } catch (Throwable t) {
            return false;
        }
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("kingdoms").executes(c -> toKingdoms(c.getSource().method_9207())));
        d.register(class_2170.method_9247("story").executes(c -> toStory(c.getSource().method_9207())));
    }

    private static void transfer(class_3222 p, String host, int port) {
        p.field_13987.method_14364(new class_9151(host, port));
    }

    static int toKingdoms(class_3222 p) {
        if (kingdomsWorld()) {
            Txt.tell(p, "You're already in Unstable Kingdoms.", class_124.field_1080);
            return 0;
        }
        SmpConfig cfg = SmpConfig.get();
        if (cfg.requireStoryForKingdoms && !op(p) && !Shared.finishedStory(p.method_5667())) {
            Txt.tell(p, "Finish Unstable Story first - then the Kingdoms open for you.", class_124.field_1054);
            return 0;
        }
        if (!cfg.kingdomsHost.isBlank()) { // a separate Kingdoms server is set up: send them there
            Txt.tell(p, "Travelling to Unstable Kingdoms...", class_124.field_1065);
            transfer(p, cfg.kingdomsHost, cfg.kingdomsPort);
            return 1;
        }
        // One server: Kingdoms is its own world on this server - switch to it.
        String w = find(Mode.Kind.KINGDOMS, "kingdoms");
        return switchTo(p, w, Mode.Kind.KINGDOMS, "Unstable Kingdoms");
    }

    static int toStory(class_3222 p) {
        if (!kingdomsWorld() && !Mode.smp()) {
            Txt.tell(p, "You're already in Unstable Story.", class_124.field_1080);
            return 0;
        }
        SmpConfig cfg = SmpConfig.get();
        if (!cfg.storyHost.isBlank()) {
            Txt.tell(p, "Travelling to Unstable Story...", class_124.field_1065);
            transfer(p, cfg.storyHost, cfg.storyPort);
            return 1;
        }
        String w = find(Mode.Kind.STORY, "world");
        return switchTo(p, w, Mode.Kind.STORY, "Unstable Story");
    }

    private static boolean op(class_3222 p) {
        return net.minecraft.class_2170.method_71774(net.minecraft.class_2170.field_31839).test(p.method_64396());
    }

    /** The world folder of that kind on this server: "world" for the story if it is one, else the first; else a new folder. */
    private static String find(Mode.Kind kind, String fresh) {
        java.util.List<String> all = Mode.worlds();
        if (all.contains(fresh) && Mode.modeOf(fresh) == kind) return fresh;
        for (String w : all) if (Mode.modeOf(w) == kind) return w;
        return fresh; // doesn't exist yet: the server creates it on the restart
    }

    /**
     * Switch this server to another world (everyone goes along - it's one server). Admins can always;
     * anyone else only when they're the only player online.
     */
    private static int switchTo(class_3222 p, String w, Mode.Kind kind, String what) {
        MinecraftServer server = p.method_51469().method_8503();
        long others = server.method_3760().method_14571().stream().filter(o -> o != p && Allies.real(server, o)).count();
        if (!op(p) && others > 0) {
            Txt.tell(p, what + " is a different world on this server - going there takes everyone along. Ask an admin (/" 
                + (kind == Mode.Kind.KINGDOMS ? "kingdoms" : "story") + ").", class_124.field_1054);
            return 0;
        }
        if (w.equals(Mode.level())) {
            Txt.tell(p, "This server already plays " + w + ".", class_124.field_1080);
            return 0;
        }
        if (Files.isDirectory(Mode.root().resolve(w)) && Mode.modeOf(w) != kind) Mode.setMode(w, kind);
        if (!Mode.writeLevelName(w)) {
            Txt.tell(p, "Could not change server.properties - see the log.", class_124.field_1061);
            return 0;
        }
        boolean fresh = !Files.isDirectory(Mode.root().resolve(w));
        Restart.schedule(server, "Going to " + what + " (world " + w + (fresh ? ", made fresh" : "") + ")");
        return 1;
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 40 != 0) return;
        boolean kingdoms = kingdomsWorld();
        Set<UUID> online = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            online.add(id);
            Shared.rememberName(id, p.method_7334().name());
            if (kingdoms) kingdomsTick(server, p, id);
            else storyTick(p, id);
        }
        TOLD.retainAll(online); // tell again next login
        BOUNCE.keySet().retainAll(online);
    }

    private static void storyTick(class_3222 p, UUID id) {
        PlayerProgress pr;
        try {
            pr = StoryManager.progress(p);
        } catch (Throwable t) {
            return;
        }
        if (pr == null || !pr.finished) return;
        boolean first = !Shared.finishedStory(id);
        if (first) {
            Shared.markFinished(id);
            Extras.discord("**" + p.method_7334().name() + "** finished Unstable Story!");
        }
        if (!TOLD.add(id)) return;
        p.method_64398(Txt.text(first ? "You finished Unstable Story! The Kingdoms await. " : "Your story is done - the Kingdoms await. ", class_124.field_1065)
            .method_10852(Txt.button("[ENTER UNSTABLE KINGDOMS]", "/kingdoms", class_124.field_1060)));
    }

    private static void kingdomsTick(MinecraftServer server, class_3222 p, UUID id) {
        SmpConfig cfg = SmpConfig.get();
        if (!cfg.requireStoryForKingdoms || cfg.storyHost.isBlank() || Shared.finishedStory(id)) return;
        Long at = BOUNCE.get(id);
        if (at == null) {
            BOUNCE.put(id, ticks + 100);
            Txt.tell(p, "Unstable Kingdoms comes after the story. Sending you to Unstable Story...", class_124.field_1054);
        } else if (ticks >= at) {
            BOUNCE.remove(id);
            transfer(p, cfg.storyHost, cfg.storyPort);
        }
    }
}
