package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.unstablefarlands.arena.Arena;
import dev.unstablefarlands.integration.VexBotBridge;
import dev.unstablefarlands.story.Party;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2186;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Allies: friends who fight on the same side. Works on both servers (Story and
 * Kingdoms) and is saved. Allies - and members of the same story party - can't
 * hurt each other.
 *
 *   /allies                  menu
 *   /allies add <player>     send an ally request
 *   /allies accept <player>  accept one
 *   /allies remove <name>    stop being allies
 *   /allies list
 */
public final class Allies {
    /** target -> (requester, expiry millis) */
    private static final Map<UUID, Map<UUID, Long>> REQUESTS = new HashMap<>();

    private Allies() {}

    static boolean real(MinecraftServer server, class_3222 p) {
        try {
            return !VexBotBridge.isBot(server, p.method_7334().name());
        } catch (Throwable t) {
            return true;
        }
    }

    /** Same story party (story world only). */
    static boolean sameParty(class_3222 a, class_3222 b) {
        try {
            UUID pa = Party.storyId(a);
            return pa != null && pa.equals(Party.storyId(b));
        } catch (Throwable t) {
            return false;
        }
    }

    static boolean friends(class_3222 a, class_3222 b) {
        return Shared.allied(a.method_5667(), b.method_5667()) || sameParty(a, b);
    }

    /** ALLOW_DAMAGE hook. */
    static boolean allowDamage(class_1309 victim, class_1282 source, float amount) {
        if (!SmpConfig.get().protectPartyAndAllies) return true;
        if (!(victim instanceof class_3222 v) || !(source.method_5529() instanceof class_3222 a) || a == v) return true;
        MinecraftServer server = v.method_51469().method_8503();
        if (!real(server, v) || !real(server, a)) return true;
        if (Builder.inColosseum(v) && Builder.inColosseum(a)) return true; // arena duels: anything goes (knock-outs, no deaths)
        boolean party = sameParty(a, v);
        boolean protect = Shared.allied(a.method_5667(), v.method_5667()) || (party && !SmpConfig.get().partyFriendlyFire);
        // party friendly fire is on: hits land, but a party member can never kill another one by accident
        if (!protect && party && amount >= v.method_6032()) {
            v.method_6033(Math.max(1f, v.method_6032() - Math.max(0, amount - 1)));
            return false;
        }
        if (!protect) return true;
        if (SmpConfig.get().allowArenaDuels) {
            try {
                if (Arena.in(v) && Arena.in(a)) return true;
            } catch (Throwable ignored) {
            }
        }
        return false;
    }

    static void register(CommandDispatcher<class_2168> d) {
        // Not "/ally": Unstable Kingdoms has its own "/ally <hero>".
        d.register(class_2170.method_9247("allies")
            .executes(c -> Menus.allies(c.getSource().method_9207()))
            .then(class_2170.method_9247("list").executes(c -> list(c.getSource().method_9207())))
            .then(class_2170.method_9247("add").then(class_2170.method_9244("player", class_2186.method_9305())
                .executes(c -> request(c.getSource().method_9207(), class_2186.method_9315(c, "player")))))
            .then(class_2170.method_9247("accept").then(class_2170.method_9244("player", class_2186.method_9305())
                .executes(c -> accept(c.getSource().method_9207(), class_2186.method_9315(c, "player")))))
            .then(class_2170.method_9247("remove").then(class_2170.method_9244("name", StringArgumentType.word())
                .executes(c -> remove(c.getSource().method_9207(), StringArgumentType.getString(c, "name"))))));
    }

    static int request(class_3222 from, class_3222 to) {
        if (from == to) {
            Txt.tell(from, "You can't ally yourself.", class_124.field_1061);
            return 0;
        }
        if (Shared.allied(from.method_5667(), to.method_5667())) {
            Txt.tell(from, to.method_7334().name() + " is already your ally.", class_124.field_1080);
            return 0;
        }
        // If they already asked us, just accept.
        Map<UUID, Long> mine = REQUESTS.get(from.method_5667());
        if (mine != null && mine.getOrDefault(to.method_5667(), 0L) > System.currentTimeMillis()) {
            return accept(from, to);
        }
        REQUESTS.computeIfAbsent(to.method_5667(), k -> new HashMap<>()).put(from.method_5667(), System.currentTimeMillis() + 120_000L);
        Txt.tell(from, "Ally request sent to " + to.method_7334().name() + ".", class_124.field_1060);
        to.method_64398(Txt.text(from.method_7334().name() + " wants to be your ally. ", class_124.field_1054)
            .method_10852(Txt.button("[ACCEPT]", "/allies accept " + from.method_7334().name(), class_124.field_1060)));
        return 1;
    }

    static int accept(class_3222 me, class_3222 from) {
        Map<UUID, Long> mine = REQUESTS.get(me.method_5667());
        Long until = mine == null ? null : mine.remove(from.method_5667());
        if (until == null || until < System.currentTimeMillis()) {
            Txt.tell(me, from.method_7334().name() + " hasn't sent you an ally request.", class_124.field_1061);
            return 0;
        }
        Shared.ally(me.method_5667(), from.method_5667());
        Txt.tell(me, "You and " + from.method_7334().name() + " are now allies.", class_124.field_1065);
        Txt.tell(from, "You and " + me.method_7334().name() + " are now allies.", class_124.field_1065);
        return 1;
    }

    static int remove(class_3222 me, String name) {
        for (UUID id : Shared.allies(me.method_5667())) {
            if (Shared.name(id).equalsIgnoreCase(name)) {
                Shared.unally(me.method_5667(), id);
                Txt.tell(me, "You and " + Shared.name(id) + " are no longer allies.", class_124.field_1080);
                class_3222 other = me.method_51469().method_8503().method_3760().method_14602(id);
                if (other != null) Txt.tell(other, me.method_7334().name() + " ended your alliance.", class_124.field_1080);
                return 1;
            }
        }
        Txt.tell(me, name + " isn't your ally.", class_124.field_1061);
        return 0;
    }

    private static int list(class_3222 me) {
        var ids = Shared.allies(me.method_5667());
        if (ids.isEmpty()) {
            Txt.tell(me, "No allies yet. Use /allies add <player>.", class_124.field_1080);
            return 1;
        }
        MinecraftServer server = me.method_51469().method_8503();
        StringBuilder sb = new StringBuilder("Allies: ");
        boolean first = true;
        for (UUID id : ids) {
            if (!first) sb.append(", ");
            first = false;
            sb.append(Shared.name(id)).append(server.method_3760().method_14602(id) != null ? " (online)" : "");
        }
        Txt.tell(me, sb.toString(), class_124.field_1065);
        return 1;
    }

    /** Players who sent me an ally request that's still open. */
    static java.util.List<UUID> requestsTo(class_3222 me) {
        Map<UUID, Long> m = REQUESTS.get(me.method_5667());
        java.util.List<UUID> out = new java.util.ArrayList<>();
        if (m != null) m.forEach((id, t) -> { if (t > System.currentTimeMillis()) out.add(id); });
        return out;
    }

    static void tick(MinecraftServer server) {
        long now = System.currentTimeMillis();
        REQUESTS.values().forEach(m -> m.values().removeIf(t -> t < now));
        REQUESTS.values().removeIf(Map::isEmpty);
    }
}
