package dev.unstablesmp;

import dev.unstablefarlands.UnstableFarLands;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.config.FarLandsConfig;
import dev.unstablefarlands.story.OrbitalStrikes;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_124;
import net.minecraft.class_1661;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_243;
import net.minecraft.class_3222;
import net.minecraft.class_9284;
import net.minecraft.class_9334;
import net.minecraft.server.MinecraftServer;

/**
 * The FFA as its own story. No chapters: who you play decides who you are, and the world reacts.
 * ParrotX2 is the King of Nutopia, Saparata rules Cindercrest, ClownPierce is the King of the Nether,
 * SpokeIsHere leads NULL, and so on. Kings get raids on their kingdom with their own guard at their
 * side, assassins, envoys and great wars; the size of what comes adapts to how they're doing.
 * Everyone else is a wandering pro: bounty hunters, bandits, duels and offers from the kingdoms.
 *
 * Also: keeps the story's orbital strikes firing while the story itself is off, and gives every
 * firework rocket a real flight (duration 3) instead of the default 1.
 *
 * config/unstablesmp.json: roleEvents, roleEventMinutes.
 */
public final class Roles implements ModInitializer {
    /** character -> {title, kingdom, campaign side} */
    static final Map<String, String[]> ROLE = new HashMap<>();
    static final Map<String, String[]> RIVALS = new HashMap<>();
    private static final Map<UUID, St> STATE = new HashMap<>();
    private static final Deque<String> RECENT = new ArrayDeque<>();
    private static long ticks;

    static {
        role("ParrotX2", "King of Nutopia", "Nutopia Alliance", "nutopia");
        role("saparata", "King of Cindercrest", "Cindercrest", "nutopia");
        role("ClownPierce", "King of the Nether", "Nether Kingdom", "nether");
        role("SpokeIsHere", "Leader of NULL", "NULL", "free");
        role("LettuceK", "Head of the LAW", "LAW", "free");
        role("SargeLAW", "Sarge of the LAW", "LAW", "free");
        role("yungyx", "King of the Caves", "Kingdom of the Caves", "free");
        role("Jaden_MAN", "Pirate Captain", "Pirates", "free");
        rivals("Nutopia Alliance", "Nether Kingdom", "NULL");
        rivals("Cindercrest", "Nether Kingdom", "Pirates");
        rivals("Nether Kingdom", "Nutopia Alliance", "Cindercrest", "NULL");
        rivals("NULL", "LAW", "Nether Kingdom");
        rivals("LAW", "NULL", "Pirates");
        rivals("Kingdom of the Caves", "Nether Kingdom", "The Mist");
        rivals("Pirates", "LAW", "Cindercrest", "Nutopia Alliance");
    }

    private static void role(String ign, String title, String kingdom, String side) {
        ROLE.put(ign.toLowerCase(Locale.ROOT), new String[]{title, kingdom, side});
    }

    private static void rivals(String k, String... r) {
        RIVALS.put(k, r);
    }

    static final class St {
        String ign = "";
        String title = "";
        String kingdom = "";
        int level = 1;
        int deaths;
        boolean dead;
        long next;
        String foe = "";
    }

    @Override
    public void onInitialize() {
        ServerTickEvents.END_SERVER_TICK.register(Roles::tick);
        net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((d, reg, env) -> McpLink.register(d));
        ServerLifecycleEvents.SERVER_STARTED.register(server -> {
            try { // the story stays out: no chapters, no "chapter 5 as Wemmbu" pop-ups
                if (UnstableFarLands.off()) FarLandsConfig.get().mode = FarLandsConfig.Mode.SANDBOX;
            } catch (Throwable ignored) {
            }
        });
    }

    // ---------------------------------------------------------------- lookups used by Talk

    /** "King of Nutopia" etc. for a real player, or null. */
    static String title(class_3222 p) {
        St s = p == null ? null : STATE.get(p.method_5667());
        return s == null || s.title.isEmpty() ? null : s.title;
    }

    static String kingdom(class_3222 p) {
        St s = p == null ? null : STATE.get(p.method_5667());
        return s == null || s.kingdom.isEmpty() ? null : s.kingdom;
    }

    /** Who hired the assassin and why: {what he says, the reason shown to the player}. */
    static String[] contract(MinecraftServer server, class_3222 p) {
        St s = STATE.get(p.method_5667());
        String kingdom = s == null ? "" : s.kingdom;
        String title = s == null || s.title.isEmpty() ? "nobody" : s.title.toLowerCase(Locale.ROOT);
        String name = p.method_7334().name().toLowerCase(Locale.ROOT);
        // somebody who really hates this player pays first
        String hater = null;
        double worst = -40;
        for (Mind.M m : Mind.MINDS.values()) {
            Mind.Rel r = m.rel.get(p.method_7334().name());
            if (r != null && r.aff < worst) {
                worst = r.aff;
                hater = m.name;
            }
        }
        if (hater != null) {
            return new String[]{hater.toLowerCase(Locale.ROOT) + " paid me. said you'd know why, " + name + ".",
                hater + " put gold on your head after what you did to them."};
        }
        String[] rivals = RIVALS.getOrDefault(kingdom, new String[0]);
        if (rivals.length > 0) {
            String rk = rivals[FfaLife.R.nextInt(rivals.length)];
            String ruler = rk;
            for (String[] r : FfaLife.RULERS) if (r[0].equals(rk)) ruler = r[1];
            String[][] lines = {
                {"the " + rk.toLowerCase(Locale.ROOT) + " sends its regards, " + title + ".", ruler + " of the " + rk + " wants the " + title + " dead before the next war."},
                {ruler.toLowerCase(Locale.ROOT) + " pays well for a crown. yours, specifically.", ruler + " offered a fortune for the head of the " + title + "."},
                {"nothing personal. " + ruler.toLowerCase(Locale.ROOT) + " just wants your kingdom without a king.", "the " + rk + " is trying to take " + kingdom + " by killing its ruler."}};
            return lines[FfaLife.R.nextInt(lines.length)];
        }
        int deaths = s == null ? 0 : s.deaths;
        return deaths > 2
            ? new String[]{"you've made too many enemies, " + name + ". one of them finally paid.", "someone you wronged hired a killer."}
            : new String[]{"there's a bounty on you, " + name + ". nothing personal.", "a bounty was placed on your head - nobody says by whom."};
    }

    static String recent() {
        synchronized (RECENT) {
            return RECENT.isEmpty() ? "nothing big yet" : String.join("; ", RECENT);
        }
    }

    private static void remember(String what) {
        synchronized (RECENT) {
            RECENT.addLast(what);
            while (RECENT.size() > 5) RECENT.removeFirst();
        }
    }

    // ---------------------------------------------------------------- tick

    private static void tick(MinecraftServer server) {
        ticks++;
        try {
            if (UnstableFarLands.off()) OrbitalStrikes.tick(server); // story orbital rods fire again
        } catch (Throwable t) {
            if (ticks % 6000 == 1) UnstableSmp.LOG.warn("Orbital tick failed: {}", t.toString());
        }
        try {
            if (ticks % 40 == 0) fireworks(server);
            if (ticks % 20 == 0) roles(server);
        } catch (Throwable t) {
            if (ticks % 6000 == 0) UnstableSmp.LOG.warn("Roles tick failed: {}", t.toString());
        }
    }

    private static void fireworks(MinecraftServer server) {
        for (class_3222 p : server.method_3760().method_14571()) {
            class_1661 inv = p.method_31548();
            for (int i = 0; i < inv.method_5439(); i++) {
                class_1799 st = inv.method_5438(i);
                if (st == null || st.method_7960() || !st.method_31574(class_1802.field_8639)) continue;
                class_9284 fw = st.method_58694(class_9334.field_49616);
                if (fw == null) {
                    st.method_57379(class_9334.field_49616, new class_9284(3, List.of()));
                } else if (fw.comp_2391() < 3 && fw.comp_2392().isEmpty()) {
                    st.method_57379(class_9334.field_49616, new class_9284(3, fw.comp_2392()));
                }
            }
        }
    }

    private static void roles(MinecraftServer server) {
        SmpConfig cfg = SmpConfig.get();
        List<UUID> online = new ArrayList<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            online.add(id);
            St s = STATE.computeIfAbsent(id, k -> new St());
            StoryCharacter c = Kits.plays(id);
            String ign = c == null ? "" : c.ign;
            if (!ign.equals(s.ign)) assign(server, p, s, ign);
            boolean deadNow = p.method_6032() <= 0.0F;
            if (deadNow && !s.dead) s.deaths++;
            s.dead = deadNow;
            if (!cfg.roleEvents || !Free.is(p) || s.ign.isEmpty()) continue;
            long now = System.currentTimeMillis();
            if (s.next == 0) s.next = now + 90_000L;
            if (now >= s.next && !p.method_7325() && !deadNow) {
                int min = Math.max(3, Math.min(60, cfg.roleEventMinutes));
                s.next = now + min * 60_000L + FfaLife.R.nextInt(120_000);
                event(server, p, s);
            }
        }
        STATE.keySet().retainAll(online);
    }

    private static void assign(MinecraftServer server, class_3222 p, St s, String ign) {
        s.ign = ign;
        s.level = 1;
        s.deaths = 0;
        s.foe = "";
        s.next = System.currentTimeMillis() + 90_000L;
        String name = p.method_7334().name();
        if (ign.isEmpty()) {
            s.title = "";
            s.kingdom = "";
            FfaLife.TITLES.remove(name);
            return;
        }
        String[] r = ROLE.get(ign.toLowerCase(Locale.ROOT));
        if (r != null) {
            s.title = r[0];
            s.kingdom = r[1];
            try {
                Campaign.P cp = Campaign.state(p);
                if (cp != null && cp.side.isEmpty()) cp.side = r[2];
            } catch (Throwable ignored) {
            }
            Missions.title(List.of(p), Txt.text(r[0].toUpperCase(Locale.ROOT), class_124.field_1065),
                Txt.text("Your people look to you. Your enemies are watching.", class_124.field_1080), 80);
            Txt.tell(p, "You are the " + r[0] + ". " + r[1] + "'s soldiers fight for you; "
                + String.join(", ", RIVALS.getOrDefault(r[1], new String[]{"everyone"})) + " want you gone.", class_124.field_1065);
            for (class_3222 o : server.method_3760().method_14571()) {
                if (o != p && Allies.real(server, o)) Txt.tell(o, "⚑ " + name + " has taken the throne: " + r[0] + ".", class_124.field_1065);
            }
            remember(name + " became " + r[0]);
        } else {
            s.title = "Wandering pro";
            s.kingdom = "";
            Missions.title(List.of(p), Txt.text("A WANDERING PRO", class_124.field_1068),
                Txt.text("No crown, no kingdom. Every kingdom wants you - or your head.", class_124.field_1080), 80);
        }
        FfaLife.TITLES.put(name, s.title);
    }

    // ---------------------------------------------------------------- adaptive events

    private static void event(MinecraftServer server, class_3222 p, St s) {
        if (Bots.lowMemory() || FfaLife.ENCS_VIEW().size() >= 3 || !Bots.available()) return;
        String name = p.method_7334().name();
        // adapt: struggling players get breathing room, winning players get bigger fights
        boolean struggling = s.deaths >= 2;
        s.level = struggling ? Math.max(1, s.level - 1) : Math.min(4, s.level + 1);
        s.deaths = 0;
        int roll = FfaLife.R.nextInt(100);
        if (s.kingdom.isEmpty()) {
            FfaLife.Type t = struggling ? FfaLife.Type.ENVOY
                : roll < 35 ? FfaLife.Type.HUNT : roll < 60 ? FfaLife.Type.BANDITS : roll < 80 ? FfaLife.Type.DUEL : FfaLife.Type.ENVOY;
            String why = switch (t) {
                case HUNT -> "A bounty has been put on your head. Hunters are coming.";
                case BANDITS -> "Bandits heard a pro was travelling alone.";
                case DUEL -> "Another pro wants to know who's stronger.";
                default -> "An envoy is looking for you - a kingdom wants to hire you.";
            };
            Txt.tell(p, "⚠ " + why, class_124.field_1065);
            if (FfaLife.start(server, p, t, false)) remember(name + ": " + t.label.toLowerCase(Locale.ROOT));
            return;
        }
        if (struggling) {
            Txt.tell(p, "⚑ Your advisors beg for a truce. An envoy rides out.", class_124.field_1065);
            if (FfaLife.start(server, p, FfaLife.Type.ENVOY, false)) remember(s.title + " sent for peace");
            return;
        }
        if (roll < 20) {
            Txt.tell(p, "⚠ Someone has paid for the " + s.title + "'s head. Watch your back.", class_124.field_1061);
            if (FfaLife.start(server, p, FfaLife.Type.ASSASSIN, false)) remember("an assassin hunted the " + s.title);
            return;
        }
        String[] rivals = RIVALS.getOrDefault(s.kingdom, new String[]{"Nether Kingdom"});
        String foe = !s.foe.isEmpty() && FfaLife.R.nextBoolean() ? s.foe : rivals[FfaLife.R.nextInt(rivals.length)];
        boolean grudge = foe.equals(s.foe);
        s.foe = foe;
        boolean great = s.level >= 3 && roll >= 80;
        int own = Math.min(7, 2 + s.level);
        int enemy = Math.min(8, 3 + s.level);
        String head = great ? "GREAT WAR" : "RAID";
        String line = grudge ? foe + " is back for revenge." : foe + " marches on " + s.kingdom + ".";
        Missions.title(List.of(p), Txt.text(head, class_124.field_1061), Txt.text(line + " Your guard rallies to you.", class_124.field_1080), 70);
        for (class_3222 o : server.method_3760().method_14571()) {
            if (o != p && Allies.real(server, o) && o.method_51469() == p.method_51469() && o.method_5858(p) < 40000.0) {
                Txt.tell(o, "⚔ " + foe + " attacks the " + s.title + " (" + name + ")!", class_124.field_1061);
            }
        }
        class_243 at = new class_243(p.method_23317() + 20.0, p.method_23318(), p.method_23321());
        String res = FfaLife.customWar(server, p, at, s.kingdom, foe, own, enemy, great ? 2 : 0, great ? 3 : 0, "kit");
        if (res.startsWith("error")) {
            Txt.tell(p, "The scouts were wrong - no army came.", class_124.field_1080);
        } else {
            remember(foe + " attacked the " + s.title + (great ? " in a great war" : ""));
        }
    }
}
