package dev.unstablesmp;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * The slow, thoughtful half of a bot's mind. Now and then the bots closest to players (and any bot an
 * admin awakened with /mind) ask the AI model - the bundled local one, Groq, Ollama, whatever Local
 * found - what they want to do next: it sees who they are, how they feel, what's around them and what
 * happened, picks one of the behaviours that fit the moment, writes what they say and sets their goal.
 * Habits and reflexes (Mind/Acts) keep running in between, so a slow model never freezes a bot.
 */
final class MindThink {
    private static volatile boolean busy;
    private static final Pattern ACTION = Pattern.compile("(?im)^\\s*\\**action\\**\\s*[:=-]\\s*\\**\\s*([a-z0-9_]+)");
    private static final Pattern SAY = Pattern.compile("(?im)^\\s*\\**say\\**\\s*[:=-]\\s*(.+)$");
    private static final Pattern GOAL = Pattern.compile("(?im)^\\s*\\**goal\\**\\s*[:=-]\\s*(.+)$");

    private MindThink() {
    }

    static void tick(MinecraftServer s, List<class_3222> chosen) {
        if (Mind.ticks % 40 != 7 || busy || chosen.isEmpty()) return;
        SmpConfig cfg = SmpConfig.get();
        if (cfg.mindThinkers <= 0 || !Local.ready()) return;
        long gap = cfg.mindThinkSeconds * 20L;
        Mind.M pick = null;
        int i = 0;
        for (class_3222 b : chosen) {
            Mind.M m = Mind.MINDS.get(b.method_7334().name());
            boolean slot = i++ < cfg.mindThinkers;
            if (m == null || m.ctx == null || m.ctx.pl == null) continue;
            if (!(m.awake || slot && m.ctx.plDist < 24)) continue;
            if (Mind.ticks - m.lastThink < (m.awake ? gap / 2 : gap)) continue;
            if (m.cur != null && m.cur.prio >= 5) continue;
            if (pick == null || m.lastThink < pick.lastThink) pick = m;
        }
        if (pick == null) return;
        think(s, pick);
    }

    private static void think(MinecraftServer s, Mind.M m) {
        Mind.Ctx c = m.ctx;
        m.lastThink = Mind.ticks;
        List<Acts.Act> opts = Acts.options(c, m, 12);
        if (opts.isEmpty()) return;
        String pn = c.pl.method_7334().name();
        StringBuilder ids = new StringBuilder();
        for (Acts.Act a : opts) ids.append(a.id).append(", ");
        ids.append("nothing");
        String system = "You are the inner voice of " + m.name + " (" + FfaLife.title(m.name) + "), a player on a Minecraft kingdoms SMP. "
            + "Kingdoms: the Nether Kingdom (ClownPierce), Cindercrest (Saparata), Nutopia (ParrotX2), NULL (SpokeIsHere), the LAW, the Pirates. "
            + Mind.brief(m.name, pn)
            + " You are a person with your own wants, moods and plans, not a servant. Decide what you do next, the way a real player would."
            + " Reply with exactly three lines and nothing else:\nACTION: <one id from the list>\nSAY: <one short lowercase chat line under 14 words that fits the action, or none>\nGOAL: <what you want right now, under 8 words>";
        StringBuilder u = new StringBuilder();
        u.append("It is ").append(c.night ? "night" : "day").append(c.rain ? ", raining" : "").append(". ");
        u.append("Your health: ").append((int) c.me.method_6032()).append("/").append((int) c.me.method_6063()).append(". ");
        u.append(pn).append(c.plTitle == null ? "" : " (the " + c.plTitle + ")").append(" is ").append((int) c.plDist).append(" blocks away");
        if (!c.held.isEmpty()) u.append(", holding ").append(Mind.pretty(c.held));
        if (c.crouching) u.append(", crouching at you");
        if (c.looked) u.append(", looking right at you");
        u.append(". You feel: ").append(Mind.feel(c.aff)).append(" about them. ");
        if (c.bot2 != null) u.append(c.bot2.method_7334().name()).append(" (").append(FfaLife.title(c.bot2.method_7334().name())).append(") is nearby. ");
        if (c.mob != null) u.append("A hostile mob is close. ");
        List<String> ev = new ArrayList<>();
        for (Mind.Ev e : m.events()) {
            if (Mind.ticks - e.at < 2400) ev.add(e.type + (e.actor == null ? "" : " by " + e.actor) + (e.target == null ? "" : " on " + e.target));
        }
        if (!ev.isEmpty()) u.append("Just happened: ").append(String.join("; ", ev.subList(Math.max(0, ev.size() - 4), ev.size()))).append(". ");
        u.append("Server news: ").append(Roles.recent()).append(". ");
        if (m.cur != null) u.append("You are currently doing: ").append(m.cur.id).append(". ");
        u.append("\nPick ACTION from: ").append(ids);
        String sys = system;
        String user = u.toString();
        busy = true;
        Thread t = new Thread(() -> {
            String out = null;
            try {
                out = Local.line(sys, user);
            } catch (Throwable e) {
                UnstableSmp.LOG.debug("[Mind] think failed: {}", e.toString());
            } finally {
                busy = false;
            }
            String reply = out;
            if (reply == null || reply.isBlank()) return;
            s.execute(() -> apply(s, m, reply));
        }, "UnstableSMP-Mind");
        t.setDaemon(true);
        t.start();
    }

    private static void apply(MinecraftServer s, Mind.M m, String reply) {
        if (m.ctx == null) return;
        String act = find(ACTION, reply);
        String say = find(SAY, reply);
        String goal = find(GOAL, reply);
        if (goal != null && !goal.equalsIgnoreCase("none")) {
            goal = goal.replaceAll("[\"*]", "").trim();
            if (goal.length() > 60) goal = goal.substring(0, 60);
            if (!goal.equals(m.goal)) m.remember("decided: " + goal);
            m.goal = goal;
        }
        if (say != null) {
            say = Talk.clean(say.replaceAll("^[\"']|[\"']$", "")).trim();
            if (say.isEmpty() || say.equalsIgnoreCase("none") || say.equalsIgnoreCase("nothing") || say.length() > 120) say = null;
        }
        Acts.Act a = act == null ? null : Acts.byId(act.toLowerCase(Locale.ROOT));
        if (a != null && !a.react && Acts.allowed(a, m.ctx) && a.ok(m.ctx)) {
            m.forced = a.id;
            m.forcedPrio = 4;
            boolean speaks = false;
            for (String st : a.steps) {
                if (st.startsWith("say:")) speaks = true;
            }
            if (say != null) {
                if (speaks) {
                    m.llmSay = say;
                    m.llmUntil = Mind.ticks + 400;
                } else if (m.ctx.pl != null && m.ctx.plDist < 24) {
                    m.lastSaid = Mind.ticks;
                    Director.speak(s, m.name, say);
                }
            }
        } else if (say != null && m.ctx.pl != null && m.ctx.plDist < 24 && Mind.ticks - m.lastSaid > 160) {
            m.lastSaid = Mind.ticks;
            Director.speak(s, m.name, say);
        }
        UnstableSmp.LOG.debug("[Mind] {} thinks: {} / {} / {}", m.name, act, say, goal);
    }

    private static String find(Pattern p, String s) {
        Matcher mt = p.matcher(s);
        return mt.find() ? mt.group(1).trim() : null;
    }
}
