package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.class_1799;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * How a bot hears and answers a real player. One model call understands what was said (slang, typos, voice
 * transcription errors), decides whether the bot does something about it and writes the reply, so a bot can
 * follow "go chop some trees by the river" as well as "mine". Every line any bot says is remembered, so nobody
 * repeats himself or parrots another bot, and filler ("true", "fair enough") is never accepted as an answer.
 */
final class Chat {
    private static final Map<String, Deque<String[]>> SAID = new ConcurrentHashMap<>(); // bot -> {line, time}
    private static final Deque<String[]> GLOBAL = new ArrayDeque<>();
    private static final Set<String> FILLER = Set.of("true", "true that", "fair enough", "fair", "facts", "hm", "hmm", "yeah", "yes", "ok", "okay",
        "sup", "lol", "nah", "k", "yep", "sure", "same", "real", "bet", "if you say so", "fr", "ye", "yea", "no", "what", "huh");
    private static final String[] DOS = {"none", "follow", "stop", "come", "attack", "mine", "build", "guard", "home", "travel", "dance", "bow",
        "jump", "crouch", "salute", "quest"};
    /** true while a bot answers somebody: answers are checked here, not by the repeat filter in Director.speak */
    static boolean replying;

    private Chat() {
    }

    static boolean ready() {
        return SmpConfig.get().localModelChat && Local.ready();
    }

    // ------------------------------------------------------------------ memory of what was said

    static String norm(String l) {
        return l.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9 ]", " ").replaceAll("\\s+", " ").trim();
    }

    private static Set<String> words(String n) {
        Set<String> w = new HashSet<>();
        for (String x : n.split(" ")) if (x.length() > 1) w.add(x);
        return w;
    }

    private static boolean similar(String a, String b) {
        if (a.equals(b)) return true;
        Set<String> x = words(a), y = words(b);
        if (x.isEmpty() || y.isEmpty()) return false;
        Set<String> i = new HashSet<>(x);
        i.retainAll(y);
        Set<String> u = new HashSet<>(x);
        u.addAll(y);
        if ((double) i.size() / u.size() >= 0.6) return true;
        String[] p = a.split(" "), q = b.split(" ");
        return p.length >= 4 && q.length >= 4 && p[0].equals(q[0]) && p[1].equals(q[1]) && p[2].equals(q[2]);
    }

    static boolean filler(String line) {
        String n = norm(line);
        return n.isEmpty() || FILLER.contains(n) || n.split(" ").length < 2;
    }

    /** Did this bot say something like it lately, or did anyone say exactly this in the last 15 minutes? */
    static boolean repeat(String bot, String line) {
        String n = norm(line);
        if (n.isEmpty()) return true;
        long now = System.currentTimeMillis();
        Deque<String[]> mine = SAID.get(bot);
        if (mine != null) {
            for (String[] e : mine) if (now - Long.parseLong(e[1]) < 3600_000L && similar(n, e[0])) return true;
        }
        synchronized (GLOBAL) {
            for (String[] e : GLOBAL) {
                if (now - Long.parseLong(e[1]) < 900_000L && (n.equals(e[0]) || n.split(" ").length > 3 && similar(n, e[0]))) return true;
            }
        }
        return false;
    }

    static void said(String bot, String line) {
        String n = norm(line);
        String[] e = {n, Long.toString(System.currentTimeMillis())};
        Deque<String[]> d = SAID.computeIfAbsent(bot, k -> new ArrayDeque<>());
        synchronized (d) {
            d.addLast(e);
            while (d.size() > 25) d.pollFirst();
        }
        synchronized (GLOBAL) {
            GLOBAL.addLast(e);
            while (GLOBAL.size() > 120) GLOBAL.pollFirst();
        }
    }

    private static List<String> lastLines(String bot, int n) {
        List<String> out = new ArrayList<>();
        Deque<String[]> d = SAID.get(bot);
        if (d == null) return out;
        synchronized (d) {
            for (String[] e : d) out.add(e[0]);
        }
        return out.subList(Math.max(0, out.size() - n), out.size());
    }

    // ------------------------------------------------------------------ hearing and answering

    /** A real player said something to bot. Runs the model off the server thread; falls back to the built-in answers. */
    static void handle(MinecraftServer s, class_3222 p, String bot, String text, boolean voice, boolean rally) {
        handle(s, p, bot, text, voice, rally, null);
    }

    /** whisper: a face-to-face conversation (Convo) - the answer goes only to that player. */
    static void handle(MinecraftServer s, class_3222 p, String bot, String text, boolean voice, boolean rally, class_3222 whisper) {
        String player = p.method_7334().name();
        String system = prompt(s, p, bot, voice, whisper != null);
        String user = player + (voice ? " says out loud (voice, transcription may contain mistakes): \"" : " types in chat: \"") + text + "\"";
        Thread t = new Thread(() -> {
            String[] r = null;
            try {
                r = ask(system, user, bot, 0.85);
                if (r != null && (filler(r[0]) || repeat(bot, r[0]))) {
                    String[] again = ask(system + "\nYour first try was \"" + r[0] + "\" - that is filler or something already said. Say something new and specific.", user, bot, 1.05);
                    if (again != null && !filler(again[0]) && !repeat(bot, again[0])) r = again;
                    else if (again != null && !filler(again[0])) r = again;
                }
            } catch (Exception e) {
                UnstableSmp.LOG.warn("[Talk] model failed: {}", e.toString());
            }
            final String[] res = r;
            s.execute(() -> {
                if (Director.bot(s, bot) == null) return;
                if (res == null) {
                    // no model answer: the built-in understanding and lines
                    String act = Talk.act(s, p, bot, text);
                    Talk.answerCoded(s, p, bot, text, act);
                    return;
                }
                boolean king = Mind.isKing(s, player, bot);
                String act = "none";
                if (!res[1].equals("none")) {
                    // enemies don't take orders no matter what the model wrote; kings are always obeyed
                    if (king || Mind.aff(bot, player) > -20) act = apply(s, p, bot, res[1], res[2]);
                }
                Talk.hist(bot, player, player + ": " + text);
                Talk.hist(bot, player, bot + ": " + res[0]);
                UnstableSmp.LOG.info("[Talk] {} -> {}: \"{}\" => {} [{} {}]", player, bot, text, res[0], res[1], res[2]);
                if (whisper != null) {
                    // face to face: only the player he talks to reads it (his voice is still heard nearby)
                    said(bot, res[0]);
                    Talk.spoke(bot);
                    whisper.method_64398(Txt.text("[" + FfaLife.title(bot) + "] <" + bot + "> ", net.minecraft.class_124.field_1065)
                        .method_10852(Txt.text(res[0], net.minecraft.class_124.field_1068)));
                    try {
                        Voice.say(s, bot, res[0]);
                    } catch (Throwable ignored) {
                    }
                } else {
                    replying = true;
                    try {
                        Director.speak(s, bot, res[0]);
                    } finally {
                        replying = false;
                    }
                }
                if (rally && king && !act.equals("none")) rally(s, p, bot, res[1], res[2]);
            });
        }, "UnstableSMP-Chat");
        t.setDaemon(true);
        t.start();
    }

    /** {say, do, target} from the model, or null. */
    private static String[] ask(String system, String user, String bot, double temp) throws Exception {
        JsonArray m = new JsonArray();
        m.add(Local.msg("system", system));
        m.add(Local.msg("user", user));
        JsonObject o = Local.chat(m, null, 220, 25, true, temp);
        String c = o.has("content") && !o.get("content").isJsonNull() ? o.get("content").getAsString() : "";
        c = c.replaceAll("(?s)<think>.*?</think>", "").trim();
        int a = c.indexOf('{'), b = c.lastIndexOf('}');
        if (a < 0 || b <= a) return null;
        JsonObject j = JsonParser.parseString(c.substring(a, b + 1)).getAsJsonObject();
        String say = j.has("say") && !j.get("say").isJsonNull() ? Talk.clean(j.get("say").getAsString()) : "";
        if (say == null || say.isBlank()) return null;
        say = say.toLowerCase(Locale.ROOT).replaceAll("^" + java.util.regex.Pattern.quote(bot.toLowerCase(Locale.ROOT)) + ":\\s*", "");
        boolean req = !j.has("request") || j.get("request").isJsonNull() || j.get("request").getAsBoolean();
        String d = j.has("do") && !j.get("do").isJsonNull() ? j.get("do").getAsString().toLowerCase(Locale.ROOT).trim() : "none";
        String t = j.has("target") && !j.get("target").isJsonNull() ? j.get("target").getAsString().trim() : "";
        if (!req || !List.of(DOS).contains(d)) d = "none";
        return new String[]{say, d, t};
    }

    private static String prompt(MinecraftServer s, class_3222 p, String bot, boolean voice, boolean face) {
        String player = p.method_7334().name();
        String role = Roles.title(p);
        boolean king = Mind.isKing(s, player, bot);
        double aff = Mind.aff(bot, player);
        StringBuilder b = new StringBuilder();
        b.append("You are ").append(bot).append(" (").append(FfaLife.title(bot)).append("), a real player on an Unstable SMP-style Minecraft FFA server where kingdoms fight: ")
            .append("ClownPierce's Nether Kingdom, Saparata's Cindercrest, ParrotX2's Nutopia Alliance, SpokeIsHere's NULL, the LAW, the Pirates and more. ")
            .append("You are not an assistant and not an AI: you are a player with your own opinions, mood, goals and loyalties.\n");
        String who = Personas.describe(bot);
        if (!who.isEmpty()) b.append(who).append('\n');
        b.append("Lately on the server: ").append(Roles.recent()).append(".\n");
        b.append(Mind.brief(bot, player)).append('\n');
        class_3222 me = Director.bot(s, bot);
        if (me != null) {
            class_1799 held = me.method_6047();
            b.append("Right now you have ").append((int) me.method_6032()).append("/20 health")
                .append(held.method_7960() ? ", empty hands" : ", holding " + held.method_7909().toString().replace("minecraft:", "").replace('_', ' '))
                .append(". Near you: ");
            List<String> near = new ArrayList<>();
            for (class_3222 o : s.method_3760().method_14571()) {
                if (o != me && o.method_51469() == me.method_51469() && o.method_5858(me) < 48 * 48) near.add(o.method_7334().name());
                if (near.size() >= 10) break;
            }
            b.append(near.isEmpty() ? "nobody" : String.join(", ", near)).append(".\n");
        }
        b.append("The one talking to you: ").append(player).append(role == null ? "" : ", the " + role).append('.').append(Talk.relation(bot, p)).append(' ');
        if (king) b.append("They are YOUR king: you obey every order at once, with respect.");
        else if (aff < -20) b.append("You don't like them: you refuse their orders.");
        else b.append("They are not your king: help when it suits you or your side, refuse when it doesn't.");
        b.append(Capture.context(bot, p)).append('\n');
        Deque<String> h = Talk.HISTORY.get(bot + "|" + player);
        if (h != null && !h.isEmpty()) b.append("Your conversation so far: ").append(String.join(" / ", h)).append('\n');
        List<String> mine = lastLines(bot, 8);
        if (!mine.isEmpty()) b.append("Things you already said today (never repeat them or start the same way): \"").append(String.join("\" | \"", mine)).append("\"\n");
        List<String> places = new ArrayList<>();
        for (String k : Campaign.WORLD.keySet()) if (k.startsWith("place:") && places.size() < 14) places.add(k.substring(6));
        if (!places.isEmpty()) b.append("Places you can travel to: ").append(String.join(", ", places)).append(".\n");
        b.append("""
            Understand exactly what they meant, including slang, typos, short forms and misheard words, and react like a real player would.
            Reply with JSON only: {"say": "...", "request": true|false, "do": "...", "target": "..."}
            - say: what you type in chat. lowercase, casual, at most 20 words (%s). It must answer what they actually said with something specific, \
            in your own personality. Never a bare filler like "true", "fair enough", "facts", "hm", "yeah", "ok". No emojis, no asterisks, no quotes.
            - request: true only if they asked or told YOU to do something.
            - do: one of none, follow, stop, come, attack, mine, build, guard, home, travel, dance, bow, jump, crouch, salute, quest. \
            "none" unless request is true and you agree to do it. If you refuse, do is "none" and say tells them why.
            - target: the exact player name to attack or follow, or the place to travel to; otherwise empty.""".formatted(
            face ? "this is a real face-to-face conversation: answer properly, up to 40 words, ask things back, have opinions" : Capture.longer(bot, p) ? "up to 35 words if you are negotiating" : "usually under 14"));
        return b.toString();
    }

    // ------------------------------------------------------------------ doing what was asked

    static String apply(MinecraftServer s, class_3222 p, String bot, String d, String target) {
        String player = p.method_7334().name();
        try {
            switch (d) {
                case "follow" -> {
                    class_3222 who = target.isEmpty() ? p : find(s, p, target);
                    Talk.follow(bot, (who == null ? p : who).method_7334().name());
                    return "follow";
                }
                case "stop" -> {
                    Talk.FOLLOW.remove(bot);
                    Director.stop(bot);
                    Director.hold(bot);
                    return "stop";
                }
                case "come" -> {
                    FfaLife.walk(s, bot, Director.pos(p));
                    return "come";
                }
                case "attack" -> {
                    class_3222 v = find(s, p, target);
                    if (v == null || v == p || v.method_7334().name().equals(bot)) return "none";
                    Talk.FOLLOW.remove(bot);
                    Director.stop(bot);
                    Bots.attack(bot, v.method_7334().name());
                    return "attack " + v.method_7334().name();
                }
                case "quest" -> {
                    String r = Talk.act(s, p, bot, "any work");
                    return r == null ? "none" : r;
                }
                default -> {
                    String order = switch (d) {
                        case "mine" -> "go mine";
                        case "build" -> "build a base";
                        case "guard" -> "guard this";
                        case "home" -> "go home";
                        case "travel" -> "go to " + target;
                        default -> d; // dance, bow, jump, crouch, salute
                    };
                    String r = Plans.order(s, p, bot, order);
                    if (r != null && !r.equals("gesture") && !r.equals("nospot")) {
                        Talk.FOLLOW.remove(bot);
                        Director.stop(bot);
                    }
                    return r == null ? "none" : "plan " + r;
                }
            }
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("[Talk] {} could not {} for {}: {}", bot, d, player, t.toString());
            return "none";
        }
    }

    /** The online player a name points to, allowing for partial names ("flame" -> FlameFrags). */
    private static class_3222 find(MinecraftServer s, class_3222 near, String name) {
        if (name == null || name.isBlank()) return null;
        String n = name.trim();
        class_3222 x = s.method_3760().method_14566(n);
        if (x != null) return x;
        String l = n.toLowerCase(Locale.ROOT).replace(" ", "");
        class_3222 best = null;
        double bd = Double.MAX_VALUE;
        for (class_3222 o : s.method_3760().method_14571()) {
            String on = o.method_7334().name().toLowerCase(Locale.ROOT);
            if ((on.contains(l) || l.contains(on) || Talk.mentions(l, o.method_7334().name())) && o.method_51469() == near.method_51469()) {
                double d = o.method_5858(near);
                if (d < bd) {
                    bd = d;
                    best = o;
                }
            }
        }
        return best;
    }

    /** A king talking to "everyone": all of his people in earshot do the same thing. */
    private static void rally(MinecraftServer s, class_3222 p, String bot, String d, String target) {
        String mySide = Mind.side(bot);
        for (class_3222 o : s.method_3760().method_14571()) {
            String on = o.method_7334().name();
            if (on.equals(bot) || !Bots.isBot(s, on) || o.method_51469() != p.method_51469() || o.method_5858(p) > 48 * 48) continue;
            if (!Mind.isKing(s, p.method_7334().name(), on) && !(mySide.length() > 0 && mySide.equals(Mind.side(on)))) continue;
            apply(s, p, on, d, target);
        }
    }
}
