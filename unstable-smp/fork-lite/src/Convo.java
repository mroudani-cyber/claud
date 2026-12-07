package dev.unstablesmp;

import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.minecraft.class_124;
import net.minecraft.class_1269;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Shift + right-click any bot - a king, a soldier, a bandit - to talk to him face to face. While you talk,
 * everything you type in chat goes only to him (nobody else sees it) and he answers in his own words, as the
 * character he is. It ends when you shift + right-click again, say bye, or walk away.
 */
final class Convo {
    static final class S {
        final String bot;
        long last;

        S(String bot) {
            this.bot = bot;
            this.last = System.currentTimeMillis();
        }
    }

    static final Map<UUID, S> TALKING = new ConcurrentHashMap<>();
    private static long ticks;

    private Convo() {
    }

    static void register() {
        UseEntityCallback.EVENT.register((player, world, hand, entity, hit) -> {
            if (world.method_8608() || !(player instanceof class_3222 p) || !(entity instanceof class_3222 b) || !player.method_5715()) return class_1269.field_5811;
            MinecraftServer s = p.method_51469().method_8503();
            String bn = b.method_7334().name();
            if (!Bots.isBot(s, bn) || Bots.isBot(s, p.method_7334().name())) return class_1269.field_5811;
            S cur = TALKING.get(p.method_5667());
            if (cur != null && cur.bot.equals(bn)) {
                end(s, p, "You stop talking to " + bn + ".");
            } else {
                start(s, p, bn);
            }
            return class_1269.field_5812;
        });
        // while you're talking to a bot, your chat is a private conversation with him
        ServerMessageEvents.ALLOW_CHAT_MESSAGE.register((msg, p, params) -> {
            S c = TALKING.get(p.method_5667());
            if (c == null) return true;
            MinecraftServer s = p.method_51469().method_8503();
            String text = msg.method_46291().getString();
            class_3222 b = Director.bot(s, c.bot);
            if (b == null) {
                TALKING.remove(p.method_5667());
                return true;
            }
            c.last = System.currentTimeMillis();
            p.method_64398(Txt.text("[you → " + c.bot + "] ", class_124.field_1080).method_10852(Txt.text(text, class_124.field_1068)));
            Mind.heard(s, p, c.bot, text);
            Capture.heard(s, p, c.bot, text);
            Director.look(c.bot, p.method_7334().name());
            Chat.handle(s, p, c.bot, text, false, false, p);
            if (text.toLowerCase(java.util.Locale.ROOT).matches("(?s)\\s*(bye|goodbye|cya|see ya|see you|gtg|later|i'?m (leaving|out))\\b.*")) {
                FfaLife.later(s, 60, () -> end(s, p, null));
            }
            return false;
        });
    }

    static void start(MinecraftServer s, class_3222 p, String bot) {
        if (!Chat.ready()) {
            Txt.tell(p, "Bots can't hold a real conversation right now: no AI model is connected (set localModelUrl to groq in config/unstablesmp).", class_124.field_1061);
            return;
        }
        TALKING.put(p.method_5667(), new S(bot));
        // he stops what he's doing to face you - even a bandit lowers his sword to hear you out
        Director.hold(bot);
        Director.stop(bot);
        Director.look(bot, p.method_7334().name());
        Txt.tell(p, "You're talking to " + bot + " (" + FfaLife.title(bot) + "). Type anything - only they hear you.", class_124.field_1065);
        Txt.tell(p, "Shift + right-click again, say bye, or walk away to stop.", class_124.field_1080);
        Chat.handle(s, p, bot, "(walks up to you and starts talking to you face to face)", false, false, p);
    }

    static void end(MinecraftServer s, class_3222 p, String why) {
        S c = TALKING.remove(p.method_5667());
        if (c == null) return;
        Director.look(c.bot, null);
        Txt.tell(p, why != null ? why : "The conversation with " + c.bot + " is over.", class_124.field_1080);
    }

    static boolean talking(String bot) {
        for (S c : TALKING.values()) if (c.bot.equals(bot)) return true;
        return false;
    }

    static void tick(MinecraftServer s) {
        if (TALKING.isEmpty() || ++ticks % 20 != 0) return;
        long now = System.currentTimeMillis();
        Iterator<Map.Entry<UUID, S>> it = TALKING.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, S> e = it.next();
            class_3222 p = s.method_3760().method_14602(e.getKey());
            class_3222 b = Director.bot(s, e.getValue().bot);
            if (p == null) {
                it.remove();
                continue;
            }
            if (b == null || !b.method_5805()) {
                it.remove();
                Txt.tell(p, e.getValue().bot + " is gone.", class_124.field_1080);
            } else if (b.method_51469() != p.method_51469() || b.method_5858(p) > 16 * 16) {
                it.remove();
                Txt.tell(p, "You walked away from " + e.getValue().bot + ".", class_124.field_1080);
                Director.look(e.getValue().bot, null);
            } else if (now - e.getValue().last > 300_000L) {
                it.remove();
                Txt.tell(p, e.getValue().bot + " lost interest.", class_124.field_1080);
                Director.look(e.getValue().bot, null);
            }
        }
    }
}
