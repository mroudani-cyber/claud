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
 * Ready check: when a party leader starts / continues / jumps to a mission, the others get a
 * READY / NOT YET menu and a title on screen; the leader sees who's ready and a countdown.
 * It starts when all are ready, after 10 seconds, or when the leader clicks START NOW.
 * Solo players start right away.
 */
final class Ready {
    private static final int WAIT = 10; // seconds
    private static final Map<UUID, Check> CHECKS = new HashMap<>(); // leader -> check
    private static long ticks;

    private record Check(UUID leader, String what, java.util.function.Consumer<class_3222> go, Set<UUID> waiting, long until) {}

    private Ready() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("ready").executes(c -> ready(c.getSource().method_9207(), false))
            .then(class_2170.method_9247("now").executes(c -> ready(c.getSource().method_9207(), true))));
    }

    /** Run go now (solo / disabled) or after the party is ready. */
    static void gate(class_3222 leader, String what, java.util.function.Consumer<class_3222> go) {
        List<class_3222> others = new ArrayList<>();
        try {
            if (Party.inParty(leader)) for (class_3222 m : Party.online(leader)) if (m != leader && Allies.real(leader.method_51469().method_8503(), m) && !Essentials.afk(m.method_5667())) others.add(m);
        } catch (Throwable ignored) {
        }
        if (!SmpConfig.get().readyCheck || others.isEmpty()) {
            go.accept(leader);
            return;
        }
        Set<UUID> waiting = new LinkedHashSet<>();
        for (class_3222 m : others) waiting.add(m.method_5667());
        CHECKS.put(leader.method_5667(), new Check(leader.method_5667(), what, go, waiting, ticks + WAIT * 20L));
        for (class_3222 m : others) {
            m.method_64398(Txt.text("» " + leader.method_7334().name() + " wants to start " + what + ". ", class_124.field_1065)
                .method_10852(Txt.button("[READY]", "/ready", class_124.field_1060)));
            Missions.title(List.of(m), Txt.text("READY?", class_124.field_1060).method_27692(class_124.field_1067),
                Txt.text(leader.method_7334().name() + " is starting " + what, class_124.field_1054), 60);
            menu(m, leader.method_7334().name(), what);
        }
        leader.method_64398(Txt.text("» Asked your party if they're ready - starting in " + WAIT + "s or when everyone is. ", class_124.field_1065)
            .method_10852(Txt.button("[START NOW]", "/ready now", class_124.field_1054)));
        Missions.title(List.of(leader), Txt.text("READY CHECK", class_124.field_1065).method_27692(class_124.field_1067),
            Txt.text("Starting in " + WAIT + "s - or when everyone is ready", class_124.field_1080), 40);
    }

    /** Big READY / NOT YET menu for party members. */
    private static void menu(class_3222 m, String leader, String what) {
        Gui g = new Gui("Ready check", 3, class_124.field_1060);
        g.set(11, Gui.glow(Gui.item(net.minecraft.class_1802.field_8839, "READY", class_124.field_1060, leader + " is starting " + what, "Click when you're ready")), pl -> {
            pl.method_7346();
            ready(pl, false);
        });
        g.set(13, Gui.item(net.minecraft.class_1802.field_8557, "Starts in " + WAIT + "s", class_124.field_1054, "It starts by itself if", "nobody answers"), null);
        g.set(15, Gui.item(net.minecraft.class_1802.field_8197, "NOT YET", class_124.field_1061, "Tell " + leader + " to wait"), pl -> {
            pl.method_7346();
            notYet(pl);
        });
        g.open(m);
    }

    private static void notYet(class_3222 p) {
        MinecraftServer server = p.method_51469().method_8503();
        for (Check c : new ArrayList<>(CHECKS.values())) {
            if (!c.waiting.contains(p.method_5667())) continue;
            CHECKS.remove(c.leader);
            class_3222 l = server.method_3760().method_14602(c.leader);
            if (l != null) {
                l.method_64398(Txt.text("» " + p.method_7334().name() + " isn't ready yet. ", class_124.field_1061)
                    .method_10852(Txt.button("[START ANYWAY]", "/ready now", class_124.field_1054)));
                Missions.title(List.of(l), Txt.text("NOT READY", class_124.field_1061).method_27692(class_124.field_1067),
                    Txt.text(p.method_7334().name() + " asked you to wait", class_124.field_1080), 40);
                // keep the action so [START ANYWAY] still works
                CHECKS.put(c.leader, new Check(c.leader, c.what, c.go, new LinkedHashSet<>(), Long.MAX_VALUE));
            }
            Txt.tell(p, "Told the leader to wait.", class_124.field_1080);
            return;
        }
        Txt.tell(p, "Nothing to get ready for.", class_124.field_1080);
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
            if (c.until != Long.MAX_VALUE && c.waiting.remove(id)) {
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
            List<class_3222> all = new ArrayList<>(Party.online(leader));
            if (!all.contains(leader)) all.add(leader);
            for (class_3222 m : all) m.method_7346();
            Missions.title(all, Txt.text("GO!", class_124.field_1060).method_27692(class_124.field_1067), Txt.text("Starting " + c.what, class_124.field_1068), 30);
            c.go.accept(leader); // the leader as they are now (they may have relogged)
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Ready check action failed: {}", t.toString());
        }
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 10 != 0 || CHECKS.isEmpty()) return;
        for (Check c : new ArrayList<>(CHECKS.values())) {
            // members who went offline don't block
            if (c.until == Long.MAX_VALUE) continue; // someone said "not yet": the leader decides
            c.waiting.removeIf(u -> server.method_3760().method_14602(u) == null || Essentials.afk(u)); // offline or AFK: don't wait for them
            if (ticks % 20 == 0) {
                class_3222 l = server.method_3760().method_14602(c.leader);
                long left = Math.max(0, (c.until - ticks) / 20);
                if (l != null) l.method_7353(Txt.text("Waiting for " + c.waiting.size() + " - starting in " + left + "s", class_124.field_1054), true);
                for (UUID u : c.waiting) {
                    class_3222 m = server.method_3760().method_14602(u);
                    if (m != null) m.method_7353(Txt.text("Ready check - starting in " + left + "s  (/ready)", class_124.field_1054), true);
                }
            }
            if (c.waiting.isEmpty() || ticks >= c.until) {
                CHECKS.remove(c.leader);
                fire(server, c);
            }
        }
    }
}
