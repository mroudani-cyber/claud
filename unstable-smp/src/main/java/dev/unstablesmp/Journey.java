package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryManager;
import dev.unstablekingdoms.KingdomsWorld;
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
 * The two run in separate worlds, so they are two servers; players are moved
 * with Minecraft's own transfer (target server.properties: accepts-transfers=true).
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
        if (cfg.kingdomsHost.isBlank()) {
            Txt.tell(p, "The Kingdoms server isn't set up yet (kingdomsHost in config/unstablesmp.json).", class_124.field_1061);
            return 0;
        }
        if (cfg.requireStoryForKingdoms && !Shared.finishedStory(p.method_5667())) {
            Txt.tell(p, "Finish Unstable Story first - then the Kingdoms open for you.", class_124.field_1054);
            return 0;
        }
        Txt.tell(p, "Travelling to Unstable Kingdoms...", class_124.field_1065);
        transfer(p, cfg.kingdomsHost, cfg.kingdomsPort);
        return 1;
    }

    static int toStory(class_3222 p) {
        if (!kingdomsWorld()) {
            Txt.tell(p, "You're already in Unstable Story.", class_124.field_1080);
            return 0;
        }
        SmpConfig cfg = SmpConfig.get();
        if (cfg.storyHost.isBlank()) {
            Txt.tell(p, "The Story server isn't set up (storyHost in config/unstablesmp.json).", class_124.field_1061);
            return 0;
        }
        Txt.tell(p, "Travelling to Unstable Story...", class_124.field_1065);
        transfer(p, cfg.storyHost, cfg.storyPort);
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
        if (!TOLD.add(id) || SmpConfig.get().kingdomsHost.isBlank()) return;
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
