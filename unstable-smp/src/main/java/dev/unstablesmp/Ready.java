package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.Party;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Ready check: when a party leader starts / continues / jumps to a mission, everyone gets
 * [READY] first. It starts when all are ready, after 30 seconds, or when the leader
 * clicks [START NOW]. Solo players start right away.
 */
final class Ready {
    private static final int WAIT = 30; // seconds
    private static final Map<UUID, Check> CHECKS = new HashMap<>(); // leader -> check
    private static long ticks;

    private record Check(UUID leader, String what, Runnable go, Set<UUID> waiting, long until) {}

    private Ready() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("ready").executes(c -> ready(c.getSource().method_9207(), false))
            .then(class_2170.method_9247("now").executes(c -> ready(c.getSource().method_9207(), true))));
    }

    /** Run go now (solo / disabled) or after the party is ready. */
    static void gate(class_3222 leader, String what, Runnable go) {
        List<class_3222> others = new ArrayList<>();
        try {
            if (Party.inParty(leader)) for (class_3222 m : Party.online(leader)) if (m != leader && Allies.real(leader.method_51469().method_8503(), m)) others.add(m);
        } catch (Throwable ignored) {
        }
        if (!SmpConfig.get().readyCheck || others.isEmpty()) {
            go.run();
            return;
        }
        Set<UUID> waiting = new LinkedHashSet<>();
        for (class_3222 m : others) waiting.add(m.method_5667());
        CHECKS.put(leader.method_5667(), new Check(leader.method_5667(), what, go, waiting, ticks + WAIT * 20L));
        for (class_3222 m : others) {
            m.method_64398(Txt.text("» " + leader.method_7334().name() + " wants to start " + what + ". ", class_124.field_1065)
                .method_10852(Txt.button("[READY]", "/ready", class_124.field_1060)));
            m.method_7353(Txt.text("Party ready check - type /ready", class_124.field_1054), true);
        }
        leader.method_64398(Txt.text("» Ready check sent - starting when everyone is ready (max " + WAIT + "s). ", class_124.field_1065)
            .method_10852(Txt.button("[START NOW]", "/ready now", class_124.field_1054)));
    }

    private static int ready(class_3222 p, boolean force) {
        UUID id = p.method_5667();
        if (force) {
            Check c = CHECKS.get(id);
            if (c == null) {
                Txt.tell(p, "No ready check running.", class_124.field_1080);
                return 0;
            }
            CHECKS.remove(id);
            fire(p.method_51469().method_8503(), c);
            return 1;
        }
        for (Check c : CHECKS.values()) {
            if (c.waiting.remove(id)) {
                Txt.tell(p, "You're ready!", class_124.field_1060);
                class_3222 l = p.method_51469().method_8503().method_3760().method_14602(c.leader);
                if (l != null) l.method_7353(Txt.text(p.method_7334().name() + " is ready (" + c.waiting.size() + " left)", class_124.field_1060), true);
                return 1;
            }
        }
        Txt.tell(p, "Nothing to get ready for.", class_124.field_1080);
        return 0;
    }

    private static void fire(MinecraftServer server, Check c) {
        class_3222 leader = server.method_3760().method_14602(c.leader);
        if (leader == null) return;
        try {
            for (class_3222 m : Party.online(leader)) m.method_7353(Txt.text("» Starting " + c.what + "!", class_124.field_1060), true);
            c.go.run();
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Ready check action failed: {}", t.toString());
        }
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 10 != 0 || CHECKS.isEmpty()) return;
        for (Check c : new ArrayList<>(CHECKS.values())) {
            // members who went offline don't block
            c.waiting.removeIf(u -> server.method_3760().method_14602(u) == null);
            if (c.waiting.isEmpty() || ticks >= c.until) {
                CHECKS.remove(c.leader);
                fire(server, c);
            }
        }
    }
}
