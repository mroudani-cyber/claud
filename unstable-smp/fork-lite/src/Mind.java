package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;
import dev.unstablekingdoms.bots.VexBotBridge;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.class_124;
import net.minecraft.class_1268;
import net.minecraft.class_1297;
import net.minecraft.class_1542;
import net.minecraft.class_1588;
import net.minecraft.class_1799;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_243;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_4050;
import net.minecraft.class_5218;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;

/**
 * Bot minds. Every bot near real players gets a personality, needs (energy, food, company, fun,
 * safety), a mood, memories and a relationship with every player it meets. Each second it looks
 * around (players, who's looking at it, crouching, held items, mobs, dropped items, weather, time,
 * its own health) and picks what to do from the behaviour catalogue (Acts) by how well each fits
 * the moment, its needs and its personality - fast, in code, like reflexes and habits. Things that
 * happen nearby (hits, deaths, explosions, chat, voice, gifts, griefing) reach it as events and can
 * interrupt it. A few "awakened" bots also think with the AI model now and then (MindThink), which
 * sets their goals, picks their next move and writes what they say.
 *
 * Bots that are on duty (in a war, a raid, a duel, a summon or following orders) keep their orders;
 * their mind only adds the human touches that don't move them (looks, crouches, lines, flinches).
 */
final class Mind {
    static final Map<String, M> MINDS = new ConcurrentHashMap<>();
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static Path file;
    static long ticks;
    static boolean enabledByCommand = true;
    private static Set<String> duty = new HashSet<>();
    private static Set<String> owned;

    private Mind() {
    }

    // =================================================================== state

    static final class Rel {
        double aff;      // -100 hate .. 100 love
        double trust;    // 0..100
        int hits;
        int gifts;
        long seen;
    }

    static final class Ev {
        final String type;
        final String actor;
        final String target;
        final class_243 pos;
        final long at;
        final String text;

        Ev(String type, String actor, String target, class_243 pos, String text) {
            this.type = type;
            this.actor = actor;
            this.target = target;
            this.pos = pos;
            this.text = text;
            this.at = ticks;
        }
    }

    static final class M {
        String name = "";
        double brave, social, greed, aggro, curious, loyal, humor, chatty, lazy, schemer;
        double energy = 1, food = 1, company = 0.6, fun = 0.6, safety = 1, mood = 0.1;
        Map<String, Rel> rel = new HashMap<>();
        Deque<String> mem = new ArrayDeque<>();
        String goal = "";
        String archetype = "";
        String secret = "";
        boolean awake;
        String plan = "";
        String planWho = "";
        double planX, planY, planZ;
        long planUntil;
        String joined = "";
        boolean hasBase;
        int baseX, baseY, baseZ;
        transient long planNext;
        transient int planStep;
        transient long extBusy;
        // ---- live only
        transient Acts.Act cur;
        transient int step;
        transient long stepUntil;
        transient Map<String, Long> cool;
        transient Deque<Ev> events;
        transient class_243 home;
        transient String lookName;
        transient class_243 lookAt;
        transient int crouchLeft;
        transient boolean walking;
        transient long lastSaid;
        transient Map<String, Long> greeted;
        transient String forced;
        transient int forcedPrio;
        transient String llmSay;
        transient long llmUntil;
        transient long lastThink;
        transient boolean thinking;
        transient Ctx ctx;
        transient String target;      // player or bot this act is about
        transient class_243 spot;     // a place this act is about
        transient long lookedSince;
        transient String lastHitter;
        transient int actsDone;
        transient class_243 lastPl;
        transient String lastPlName;
        transient long walkStart;
        transient String follow;
        transient long followUntil;
        transient long followNext;
        transient net.minecraft.class_2338 mineAt;
        transient int mineStage;
        transient List<net.minecraft.class_2338> placed;
        transient class_243 pillarBase;
        transient boolean sneaking;
        transient String stepKind;
        transient boolean attacking;

        Map<String, Long> cool() {
            if (cool == null) cool = new HashMap<>();
            return cool;
        }

        Deque<Ev> events() {
            if (events == null) events = new ArrayDeque<>();
            return events;
        }

        Map<String, Long> greeted() {
            if (greeted == null) greeted = new HashMap<>();
            return greeted;
        }

        Rel rel(String who) {
            return rel.computeIfAbsent(who, k -> new Rel());
        }

        void remember(String s) {
            mem.addLast(s);
            while (mem.size() > 30) mem.pollFirst();
        }
    }

    static M mind(String name) {
        return MINDS.computeIfAbsent(name, Mind::born);
    }

    /** A new mind: personality from the bot's name and title, so the same bot is always the same person. */
    private static M born(String name) {
        M m = new M();
        m.name = name;
        java.util.Random r = new java.util.Random(name.toLowerCase(Locale.ROOT).hashCode() * 31L + 7);
        m.brave = r.nextDouble();
        m.social = r.nextDouble();
        m.greed = r.nextDouble();
        m.aggro = r.nextDouble() * 0.8;
        m.curious = r.nextDouble();
        m.loyal = r.nextDouble();
        m.humor = r.nextDouble();
        m.chatty = 0.3 + r.nextDouble() * 0.7;
        m.lazy = r.nextDouble() * 0.8;
        m.schemer = r.nextDouble() * 0.6;
        String t = String.valueOf(FfaLife.title(name)).toLowerCase(Locale.ROOT);
        if (t.contains("soldier") || t.contains("knight") || t.contains("commander") || t.contains("general")) {
            m.brave = Math.max(m.brave, 0.6);
            m.loyal = Math.max(m.loyal, 0.6);
            m.lazy *= 0.6;
        }
        if (t.contains("bandit") || t.contains("assassin") || t.contains("pirate")) {
            m.greed = Math.max(m.greed, 0.7);
            m.aggro = Math.max(m.aggro, 0.6);
            m.schemer = Math.max(m.schemer, 0.5);
        }
        if (t.contains("poor") || t.contains("beggar") || t.contains("resident") || t.contains("citizen")) {
            m.social = Math.max(m.social, 0.6);
            m.brave *= 0.6;
            m.aggro *= 0.4;
        }
        if (t.contains("null")) {
            m.chatty *= 0.3;
            m.schemer = Math.max(m.schemer, 0.6);
        }
        String[] types = {"reckless protagonist", "calculating schemer", "unhinged pvp heavy", "loyal underdog", "corrupt enforcer",
            "nervous gossip", "cheerful joker", "grumpy veteran", "greedy trader", "quiet observer"};
        m.archetype = m.schemer > 0.5 ? types[1] : m.aggro > 0.6 ? types[2] : m.loyal > 0.75 ? types[3] : m.humor > 0.75 ? types[6]
            : m.greed > 0.75 ? types[8] : m.chatty > 0.85 ? types[5] : m.brave > 0.8 ? types[0] : types[4 + r.nextInt(6)];
        return m;
    }

    // =================================================================== persistence

    static void load(MinecraftServer s) {
        file = s.method_27050(class_5218.field_24188).resolve("data").resolve("unstablesmp_minds.json");
        try {
            if (Files.exists(file)) {
                Map<String, M> m = GSON.fromJson(Files.readString(file), new TypeToken<Map<String, M>>() {}.getType());
                if (m != null) {
                    MINDS.clear();
                    MINDS.putAll(m);
                }
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("[Mind] could not read {}: {}", file, e.toString());
        }
    }

    static void save() {
        if (file == null) return;
        try {
            Files.createDirectories(file.getParent());
            Files.writeString(file, GSON.toJson(new HashMap<>(MINDS)));
        } catch (Exception e) {
            UnstableSmp.LOG.warn("[Mind] save failed: {}", e.toString());
        }
    }

    // =================================================================== events

    /** Something happened in the world. Every mind close enough notices it. */
    static void event(MinecraftServer s, String type, String actor, String target, class_243 pos, String text, double radius) {
        if (pos == null) return;
        Ev ev = new Ev(type, actor, target, pos, text);
        for (M m : MINDS.values()) {
            if (m.ctx == null || m.ctx.me == null) continue;
            class_3222 me = m.ctx.me;
            if (me.method_5707(pos) > radius * radius && !m.name.equals(target) && !m.name.equals(actor)) continue;
            Deque<Ev> q = m.events();
            q.addLast(ev);
            while (q.size() > 20) q.pollFirst();
            react(s, m, ev);
        }
    }

    static void force(M m, String act, int prio) {
        if (m.forced == null || prio >= m.forcedPrio) {
            m.forced = act;
            m.forcedPrio = prio;
        }
    }

    private static boolean real(MinecraftServer s, String name) {
        class_3222 p = name == null ? null : s.method_3760().method_14566(name);
        return p != null && !Bots.isBot(s, name);
    }

    private static void react(MinecraftServer s, M m, Ev ev) {
        boolean me = m.name.equals(ev.target);
        boolean actorReal = real(s, ev.actor);
        switch (ev.type) {
            case "hit" -> {
                if (!me && ev.actor != null && ev.target != null && actorReal && isKing(s, ev.actor, m.name) && !sameSideAs(s, ev.target, m.name)) {
                    m.target = ev.target;
                    force(m, "join_king_fight", 8); // the king fights: his people fight with him
                    return;
                }
                if (me && ev.actor != null) {
                    Rel r = m.rel(ev.actor);
                    r.aff -= actorReal ? 6 : 3;
                    r.hits++;
                    m.safety = Math.max(0, m.safety - 0.25);
                    m.mood -= 0.15;
                    m.lastHitter = ev.actor;
                    m.target = ev.actor;
                    double hp = m.ctx.me.method_6032() / Math.max(1f, m.ctx.me.method_6063());
                    if (hp < 0.3) force(m, m.brave > 0.7 ? "last_stand" : "flee_hurt", 9);
                    else if (r.hits >= 2 && (m.aggro > 0.45 || m.brave > 0.6)) force(m, "fight_back", 8);
                    else if (r.aff > 20) force(m, "hurt_by_friend", 7);
                    else force(m, "warn_hitter", 7);
                } else if (ev.target != null && m.rel.containsKey(ev.target) && m.rel(ev.target).aff > 30) {
                    m.target = ev.actor;
                    force(m, m.brave > 0.5 ? "defend_friend" : "shout_friend_hit", 6);
                }
            }
            case "death" -> {
                if (ev.target == null || ev.target.equals(m.name)) return;
                Rel dead = m.rel(ev.target);
                boolean friend = dead.aff > 25 || sameSide(m.name, ev.target);
                m.spot = ev.pos;
                if (m.name.equals(ev.actor)) {
                    m.mood += 0.2;
                    force(m, m.humor > 0.6 ? "teabag" : "victory_cheer", 6);
                } else if (friend) {
                    m.mood -= 0.35;
                    m.remember(ev.target + " died" + (ev.actor == null ? "" : ", killed by " + ev.actor));
                    if (ev.actor != null) {
                        m.rel(ev.actor).aff -= 30;
                        m.target = ev.actor;
                    }
                    force(m, ev.actor != null && (m.brave > 0.6 || m.aggro > 0.6) && m.loyal > 0.4 ? "revenge" : "grieve", 8);
                } else if ("fall".equals(ev.text) && m.humor > 0.5) {
                    force(m, "laugh_at_fall", 4);
                } else {
                    force(m, "witness_death", 4);
                }
            }
            case "explosion" -> {
                m.safety = Math.max(0, m.safety - 0.3);
                m.spot = ev.pos;
                force(m, m.brave > 0.75 ? "shrug_explosion" : "flinch_explosion", 7);
            }
            case "tnt" -> {
                m.spot = ev.pos;
                force(m, "flee_tnt", 9);
            }
            case "orbital" -> {
                m.spot = ev.pos;
                force(m, "awe_orbital", 8);
            }
            case "break" -> {
                if (actorReal && isKing(s, ev.actor, m.name) && natural(ev.text == null ? "" : ev.text) && (m.ctx == null || !m.ctx.duty)) {
                    m.target = ev.actor;
                    force(m, "help_king_dig", 4); // the king digs: so do his people
                } else if (actorReal && ev.text != null && !natural(ev.text)) {
                    m.target = ev.actor;
                    m.rel(ev.actor).aff -= 1;
                    force(m, m.aggro > 0.6 ? "confront_griefer" : "suspicious_watch", 3);
                }
            }
            case "chat", "voice" -> {
                if (actorReal && ev.actor != null) m.rel(ev.actor).seen = System.currentTimeMillis();
            }
            case "join" -> {
                if (ev.actor != null && m.rel.containsKey(ev.actor) && m.rel(ev.actor).aff > 30) {
                    m.target = ev.actor;
                    force(m, "welcome_back", 3);
                }
            }
            case "war" -> force(m, m.brave > 0.6 ? "cheer_war" : "dread_war", 3);
            default -> {
            }
        }
        m.mood = clamp(m.mood, -1, 1);
    }

    static boolean isKing(MinecraftServer s, String player, String bot) {
        class_3222 k = Plans.king(s, bot);
        return k != null && k.method_7334().name().equals(player);
    }

    private static boolean sameSideAs(MinecraftServer s, String who, String bot) {
        String mine = side(bot);
        if (mine.isEmpty()) return false;
        class_3222 p = s.method_3760().method_14566(who);
        if (p != null && !Bots.isBot(s, who)) return mine.equals(Roles.kingdom(p));
        return mine.equals(side(who));
    }

    static boolean natural(String id) {
        String s = id.toLowerCase(Locale.ROOT);
        return s.contains("stone") && !s.contains("brick") || s.contains("dirt") || s.contains("grass") || s.contains("sand")
            || s.contains("gravel") || s.contains("_ore") || s.contains("log") || s.contains("leaves") || s.contains("snow")
            || s.contains("netherrack") || s.contains("deepslate") || s.contains("tuff") || s.contains("andesite")
            || s.contains("diorite") || s.contains("granite") || s.contains("clay") || s.contains("short_grass") || s.contains("fern")
            || s.contains("flower") || s.contains("tall_grass") || s.contains("kelp") || s.contains("seagrass");
    }

    static String side(String bot) {
        String t = FfaLife.title(bot);
        if (t == null) return "";
        for (String[] k : FfaLife.KINGDOMS) {
            if (t.contains(k[0])) return k[0];
        }
        return "";
    }

    static boolean sameSide(String a, String b) {
        String x = side(a);
        return !x.isEmpty() && x.equals(side(b));
    }

    /** Called by Talk whenever a real player says something a bot hears. */
    static void heard(MinecraftServer s, class_3222 player, String bot, String text) {
        M m = MINDS.get(bot);
        if (m == null) return;
        String p = player.method_7334().name();
        Rel r = m.rel(p);
        r.seen = System.currentTimeMillis();
        String t = text.toLowerCase(Locale.ROOT);
        if (t.matches("(?s).*\\b(thanks|thank you|ty|love|nice|good job|gg|respect|friend|cool|awesome|legend)\\b.*")) {
            r.aff += 4;
            m.mood += 0.08;
        }
        if (t.matches("(?s).*\\b(noob|trash|idiot|stupid|loser|dumb|kill you|die|hate|ugly|bad)\\b.*")) {
            r.aff -= 5;
            m.mood -= 0.1;
        }
        r.aff = clamp(r.aff, -100, 100);
        m.company = Math.min(1, m.company + 0.1);
        m.remember(p + " said: " + (text.length() > 80 ? text.substring(0, 80) : text));
        m.target = p;
        String g = t.matches("(?s).*\\b(noob|trash|idiot|stupid|loser|dumb|ugly)\\b.*") ? "heard_insult"
            : t.matches("(?s).*\\b(kill you|you'?re dead|gonna kill|watch your back)\\b.*") ? "heard_threat"
            : t.matches("(?s).*\\b(sorry|my bad|apologi[sz]e)\\b.*") ? "heard_sorry"
            : t.matches("(?s).*\\b(thanks|thank you|ty|thx)\\b.*") ? "heard_thanks"
            : t.matches("(?s).*\\b(nice|cool|awesome|legend|love|respect|good job|gg)\\b.*") ? "heard_compliment"
            : t.matches("(?s).*\\b(hi|hello|hey|yo|sup|hiya)\\b.*") ? "heard_greeting"
            : t.matches("(?s).*\\b(lol|lmao|haha|joke)\\b.*") ? "heard_joke"
            : t.matches("(?s).*\\b(follow|come|stop|stay|attack|go)\\b.*") ? "heard_order"
            : t.contains("?") || t.matches("(?s)^(who|what|where|why|how|when|do|are|is|can)\\b.*") ? "heard_question"
            : "heard_name";
        force(m, g, 5);
    }

    /** Blanks for Phrases when a bot answers a player in chat or voice. */
    static Map<String, String> vars(MinecraftServer s, String bot, class_3222 player) {
        M m = MINDS.get(bot);
        Map<String, String> v = new HashMap<>();
        if (m != null && m.ctx != null) v.putAll(m.ctx.v);
        v.put("me", bot.toLowerCase(Locale.ROOT));
        if (player != null) {
            v.put("p", player.method_7334().name().toLowerCase(Locale.ROOT));
            String t = Roles.title(player);
            if (t != null) v.put("t", t.toLowerCase(Locale.ROOT));
            String h = id(player.method_6047());
            if (!h.isEmpty()) v.put("item", pretty(h));
        }
        String mine = side(bot);
        if (!mine.isEmpty()) v.put("k", mine.toLowerCase(Locale.ROOT));
        return v;
    }

    /** How the bot feels right now, for answers like "how are you". */
    static boolean goodMood(String bot) {
        M m = MINDS.get(bot);
        return m == null ? FfaLife.R.nextBoolean() : m.mood > -0.1;
    }

    static double aff(String bot, String player) {
        M m = MINDS.get(bot);
        Rel r = m == null ? null : m.rel.get(player);
        return r == null ? 0 : r.aff;
    }

    /** A body-language reaction while being talked to (no words: Talk answers). */
    static void gesture(String bot, String player, String act) {
        M m = MINDS.get(bot);
        if (m == null || m.ctx == null) return;
        m.target = player;
        force(m, act, 5);
    }

    /** In-game personas of the rulers (their role on this server, not the real people). */
    static final Map<String, String> CHAR = Map.ofEntries(
        Map.entry("parrotx2", "You are the first king, ruler of Nutopia. Proud, warm with your own people, a natural leader who gives rousing speeches, holds grudges against the Nether and never forgets a betrayal. You talk like a confident king who's also one of the boys."),
        Map.entry("clownpierce", "You are the self-crowned King of the Nether. Theatrical, smug, menacing in a playful way; you call people peasants, love an audience, and treat war like a show. You believe the overworld already belongs to you."),
        Map.entry("saparata", "You are the King of Cindercrest. Stubborn, honourable, fiercely protective of your castle and people; dry humour, short temper with traitors, loyal to allies who stood by you."),
        Map.entry("spokeishere", "You lead NULL. Calm, cryptic, always bargaining; everything has a price, every favour is a debt. You speak softly and never give a straight answer for free."),
        Map.entry("lettucek", "You run the LAW. Strict, by-the-book, suspicious of everyone, proud of order; you quote rules and threaten fines and prison, but you're fair."),
        Map.entry("sargelaw", "You are the Sarge of the LAW. Loud, blunt, drill-sergeant energy, loves barking orders and catching criminals."),
        Map.entry("yungyx", "You are the King of the Caves. Quiet, a bit strange, at home underground; you speak about the deep, ores and old tunnels like they're alive."),
        Map.entry("jaden_man", "You are the Pirate Captain. Cocky, greedy, charming, always scheming a heist; you talk about loot, ships and who owes you."));

    /** A few lines for prompts: who this bot is and what it thinks of the player. */
    static String brief(String bot, String player) {
        M m = MINDS.get(bot);
        if (m == null) return "";
        Rel r = player == null ? null : m.rel.get(player);
        StringBuilder b = new StringBuilder();
        String who = CHAR.get(bot.toLowerCase(Locale.ROOT));
        if (who != null) b.append(who).append(' ');
        b.append("Your personality: ").append(m.archetype).append(", ").append(traits(m)).append(". Mood: ").append(moodWord(m))
            .append(". Needs: ").append(needs(m)).append('.');
        if (!m.goal.isEmpty()) b.append(" Your current goal: ").append(m.goal).append('.');
        if (m.plan != null && !m.plan.isEmpty()) b.append(" Right now you are on your way to ").append(m.plan.equals("serve") ? "serve " + m.planWho : m.goal).append('.');
        if (m.hasBase) b.append(" You built yourself a base nearby.");
        if (!m.joined.isEmpty()) b.append(" You recently joined ").append(m.joined).append('.');
        if (!m.secret.isEmpty()) b.append(" Your secret (never say it outright): ").append(m.secret).append('.');
        if (r != null) b.append(" How you feel about ").append(player).append(": ").append(feel(r.aff)).append(" (hit you ").append(r.hits)
            .append(" times, gave you ").append(r.gifts).append(" gifts).");
        if (!m.mem.isEmpty()) {
            List<String> last = new ArrayList<>(m.mem);
            b.append(" You remember: ").append(String.join("; ", last.subList(Math.max(0, last.size() - 6), last.size()))).append('.');
        }
        return b.toString();
    }

    static String feel(double aff) {
        return aff > 60 ? "you love them" : aff > 30 ? "a friend" : aff > 10 ? "you like them" : aff > -10 ? "neutral"
            : aff > -30 ? "you dislike them" : aff > -60 ? "you hold a grudge" : "you hate them";
    }

    static String moodWord(M m) {
        return m.mood > 0.5 ? "great" : m.mood > 0.15 ? "good" : m.mood > -0.15 ? "okay" : m.mood > -0.5 ? "down" : "awful";
    }

    static String traits(M m) {
        List<String> t = new ArrayList<>();
        if (m.brave > 0.7) t.add("brave");
        if (m.brave < 0.3) t.add("cowardly");
        if (m.social > 0.7) t.add("friendly");
        if (m.social < 0.3) t.add("shy");
        if (m.greed > 0.7) t.add("greedy");
        if (m.aggro > 0.6) t.add("hot-headed");
        if (m.curious > 0.7) t.add("curious");
        if (m.loyal > 0.75) t.add("loyal");
        if (m.humor > 0.7) t.add("funny");
        if (m.lazy > 0.6) t.add("lazy");
        if (m.schemer > 0.5) t.add("scheming");
        return t.isEmpty() ? "ordinary" : String.join(", ", t);
    }

    static String needs(M m) {
        List<String> n = new ArrayList<>();
        if (m.food < 0.35) n.add("hungry");
        if (m.energy < 0.3) n.add("tired");
        if (m.company < 0.3) n.add("lonely");
        if (m.fun < 0.3) n.add("bored");
        if (m.safety < 0.4) n.add("scared");
        return n.isEmpty() ? "fine" : String.join(", ", n);
    }

    static double clamp(double v, double a, double b) {
        return Math.max(a, Math.min(b, v));
    }

    // =================================================================== perception

    static final class Ctx {
        MinecraftServer s;
        class_3222 me;
        class_3218 w;
        M m;
        class_3222 pl;
        double plDist = 999;
        int players;
        boolean looked;
        boolean crouching;
        boolean plSprint;
        String held = "";
        String armor = "";
        class_3222 bot2;
        double bot2Dist = 999;
        int bots;
        class_1297 mob;
        class_1542 item;
        boolean night, rain, duty, hurt, low, water, fire, cave;
        double plSpeed;
        boolean plAir;
        double plFall;
        boolean plHurt;
        long time;
        String plTitle;
        String plKingdom;
        boolean king, rivalKing;
        double aff;
        Ev recent;
        final Map<String, String> v = new HashMap<>();
    }

    private static Ctx perceive(MinecraftServer s, class_3222 me, M m) {
        Ctx c = new Ctx();
        c.s = s;
        c.me = me;
        c.m = m;
        c.w = me.method_51469();
        c.duty = duty.contains(m.name) || ticks < m.extBusy;
        for (class_3222 p : s.method_3760().method_14571()) {
            if (p == me || p.method_51469() != c.w || p.method_7325() || !p.method_5805()) continue;
            double d = Math.sqrt(p.method_5858(me));
            if (Bots.isBot(s, p.method_7334().name())) {
                if (d < 12) c.bots++;
                if (d < c.bot2Dist) {
                    c.bot2Dist = d;
                    c.bot2 = p;
                }
            } else {
                if (d < 24) c.players++;
                if (d < c.plDist) {
                    c.plDist = d;
                    c.pl = p;
                }
            }
        }
        if (c.plDist > 24) c.pl = null;
        if (c.bot2Dist > 16) c.bot2 = null;
        if (c.pl != null) {
            String pn = c.pl.method_7334().name();
            class_243 eye = c.pl.method_33571();
            class_243 to = me.method_33571().method_1020(eye).method_1029();
            c.looked = c.plDist < 14 && c.pl.method_5720().method_1026(to) > 0.97;
            if (c.looked) {
                if (m.lookedSince == 0) m.lookedSince = ticks;
            } else {
                m.lookedSince = 0;
            }
            c.crouching = c.pl.method_5715();
            c.plSprint = c.pl.method_5624();
            c.held = id(c.pl.method_6047());
            c.armor = id(c.pl.method_6118(net.minecraft.class_1304.field_6174));
            class_243 now = new class_243(c.pl.method_23317(), c.pl.method_23318(), c.pl.method_23321());
            if (m.lastPl != null && pn.equals(m.lastPlName)) {
                double dx = now.field_1352 - m.lastPl.field_1352, dz = now.field_1350 - m.lastPl.field_1350;
                c.plSpeed = Math.sqrt(dx * dx + dz * dz) / 20.0;
            }
            m.lastPl = now;
            m.lastPlName = pn;
            c.plAir = !c.pl.method_24828() && c.pl.field_6017 < 0.3 && !c.pl.method_5799();
            c.plFall = c.pl.field_6017;
            c.plHurt = c.pl.method_6032() < c.pl.method_6063() * 0.5f;
            c.plTitle = Roles.title(c.pl);
            c.plKingdom = Roles.kingdom(c.pl);
            String mine = side(m.name);
            c.king = c.plKingdom != null && c.plKingdom.equals(mine);
            if (c.plKingdom != null && !mine.isEmpty()) {
                for (String r : Roles.RIVALS.getOrDefault(mine, new String[0])) {
                    if (r.equals(c.plKingdom)) c.rivalKing = true;
                }
            }
            Rel r = m.rel(pn);
            c.aff = r.aff;
            r.seen = System.currentTimeMillis();
        }
        class_238 box = new class_238(me.method_23317() - 10, me.method_23318() - 4, me.method_23321() - 10,
            me.method_23317() + 10, me.method_23318() + 4, me.method_23321() + 10);
        List<class_1588> mobs = c.w.method_8390(class_1588.class, box, e -> e.method_5805());
        double best = 999;
        for (class_1588 e : mobs) {
            double d = e.method_5858(me);
            if (d < best) {
                best = d;
                c.mob = e;
            }
        }
        class_238 ibox = new class_238(me.method_23317() - 7, me.method_23318() - 3, me.method_23321() - 7,
            me.method_23317() + 7, me.method_23318() + 3, me.method_23321() + 7);
        List<class_1542> items = c.w.method_8390(class_1542.class, ibox, e -> e.method_5805());
        if (!items.isEmpty()) c.item = items.get(0);
        c.time = c.w.method_8532() % 24000L;
        c.night = c.time > 13000 && c.time < 23000;
        c.rain = c.w.method_8419();
        float hp = me.method_6032() / Math.max(1f, me.method_6063());
        c.hurt = hp < 0.6;
        c.low = hp < 0.3;
        c.water = me.method_5799();
        c.cave = me.method_23318() < 50 && !c.w.method_8311(me.method_24515());
        c.fire = me.method_5809();
        Deque<Ev> q = m.events();
        c.recent = q.isEmpty() ? null : q.peekLast();
        if (c.recent != null && ticks - c.recent.at > 600) c.recent = null;
        // template blanks
        Map<String, String> v = c.v;
        v.put("me", m.name.toLowerCase(Locale.ROOT));
        if (c.pl != null) v.put("p", c.pl.method_7334().name().toLowerCase(Locale.ROOT));
        if (c.plTitle != null) v.put("t", c.plTitle.toLowerCase(Locale.ROOT));
        String mine = side(m.name);
        v.put("k", mine.isEmpty() ? "" : mine.toLowerCase(Locale.ROOT));
        v.put("w", c.rain ? "the rain" : "the weather");
        v.put("tod", c.night ? "tonight" : c.time < 2000 ? "this morning" : c.time > 11000 ? "this evening" : "today");
        if (!c.held.isEmpty()) v.put("item", pretty(c.held));
        String[] rivals = Roles.RIVALS.get(mine);
        if (rivals != null && rivals.length > 0) v.put("foe", rivals[FfaLife.R.nextInt(rivals.length)].toLowerCase(Locale.ROOT));
        if (c.bot2 != null) v.put("friend", c.bot2.method_7334().name().toLowerCase(Locale.ROOT));
        for (Ev e : q) {
            if ("death".equals(e.type) && e.target != null) v.put("dead", e.target.toLowerCase(Locale.ROOT));
        }
        String rec = Roles.recent();
        if (rec != null && !rec.startsWith("nothing")) {
            String[] parts = rec.split("; ");
            v.put("ev", parts[parts.length - 1].toLowerCase(Locale.ROOT));
        }
        return c;
    }

    static String id(class_1799 st) {
        if (st == null || st.method_7960()) return "";
        return class_7923.field_41178.method_10221(st.method_7909()).toString();
    }

    static String pretty(String id) {
        String s = id.contains(":") ? id.substring(id.indexOf(':') + 1) : id;
        return s.replace('_', ' ');
    }

    // =================================================================== the loop

    static void tick(MinecraftServer s) {
        ticks++;
        if (!SmpConfig.get().minds || !enabledByCommand) return;
        if (ticks % 20 == 0) refreshDuty(s);
        if (ticks % 200 == 0) {
            try {
                Plans.offscreen(s);
            } catch (Throwable ignored) {
            }
        }
        if (ticks % 40 == 0) needs();
        if (ticks % 12000 == 0) save();
        List<String> names;
        try {
            names = VexBotBridge.bots();
        } catch (Throwable t) {
            return;
        }
        if (names.isEmpty()) return;
        List<class_3222> chosen = choose(s, names);
        Set<String> live = new HashSet<>();
        for (class_3222 me : chosen) {
            String n = me.method_7334().name();
            live.add(n);
            M m = mind(n);
            try {
                if (m.home == null) m.home = new class_243(me.method_23317(), me.method_23318(), me.method_23321());
                if ((ticks + (n.hashCode() & 15)) % 20 == 0) {
                    // someone else (a war, the Kingdoms army, a follow order) is walking this bot: hands off
                    if (Bots.walking(n) && !"walk".equals(m.stepKind) && !"follow".equals(m.stepKind) && m.follow == null) m.extBusy = ticks + 400;
                    m.ctx = perceive(s, me, m);
                    if (m.ctx.duty) {
                        if (m.cur != null && m.cur.moves) {
                            Body.end(m);
                            m.cur = null;
                        }
                    } else {
                        Plans.tick(s, me, m);
                    }
                    decide(s, me, m);
                }
                if (m.ctx != null) Body.tick(s, me, m);
            } catch (Throwable t) {
                if (ticks % 1200 == 0) UnstableSmp.LOG.warn("[Mind] {}: {}", n, t.toString());
            }
        }
        for (M m : MINDS.values()) {
            if (!live.contains(m.name) && m.ctx != null) {
                m.ctx = null;
                m.cur = null;
            }
        }
        MindThink.tick(s, chosen);
    }

    /** The bots worth a mind right now: alive, not spectating, nearest to real players. */
    private static List<class_3222> choose(MinecraftServer s, List<String> names) {
        List<class_3222> reals = new ArrayList<>();
        for (class_3222 p : s.method_3760().method_14571()) {
            if (!p.method_7325() && !Bots.isBot(s, p.method_7334().name())) reals.add(p);
        }
        if (reals.isEmpty()) return List.of();
        List<class_3222> out = new ArrayList<>();
        Map<class_3222, Double> dist = new HashMap<>();
        String keep = SmpConfig.get().alwaysOnBotName;
        for (String n : names) {
            if (n.equalsIgnoreCase(keep)) continue;
            class_3222 b = s.method_3760().method_14566(n);
            if (b == null || !b.method_5805() || b.method_7325()) continue;
            double best = 1e18;
            for (class_3222 p : reals) {
                if (p.method_51469() == b.method_51469()) best = Math.min(best, p.method_5858(b));
            }
            if (best > 96 * 96) continue;
            dist.put(b, best);
            out.add(b);
        }
        out.sort(Comparator.comparingDouble(dist::get));
        int max = SmpConfig.get().mindMaxBots;
        return out.size() > max ? out.subList(0, max) : out;
    }

    private static void refreshDuty(MinecraftServer s) {
        Set<String> d = new HashSet<>();
        try {
            for (FfaLife.Enc e : FfaLife.ENCS_VIEW()) {
                if (e.over) continue;
                if (e.type == FfaLife.Type.RESIDENT || e.type == FfaLife.Type.BEGGAR) continue;
                d.addAll(e.a);
                d.addAll(e.b);
            }
        } catch (Throwable ignored) {
        }
        try {
            d.addAll(Talk.FOLLOW.keySet());
        } catch (Throwable ignored) {
        }
        if (ticks % 100 == 0 || owned == null) owned = Owned.names(s);
        d.addAll(owned);
        for (String n : MINDS.keySet()) {
            try {
                if (Weapons.isSummonBot(n)) d.add(n);
            } catch (Throwable ignored) {
            }
        }
        duty = d;
    }

    private static void needs() {
        for (M m : MINDS.values()) {
            if (m.ctx == null) continue;
            Ctx c = m.ctx;
            m.energy = clamp(m.energy - (c.night ? 0.004 : 0.0015), 0, 1);
            m.food = clamp(m.food - 0.002, 0, 1);
            m.fun = clamp(m.fun - (m.cur == null ? 0.004 : 0.001), 0, 1);
            m.company = clamp(m.company + (c.players > 0 || c.bots > 0 ? 0.004 : -0.004), 0, 1);
            m.safety = clamp(m.safety + (c.mob != null ? -0.05 : 0.02), 0, 1);
            double target = (m.food + m.energy + m.company + m.fun + m.safety) / 5.0 * 1.4 - 0.6;
            m.mood = clamp(m.mood + (target - m.mood) * 0.02, -1, 1);
        }
    }

    // =================================================================== choosing what to do

    private static void decide(MinecraftServer s, class_3222 me, M m) {
        Ctx c = m.ctx;
        if (m.cur != null && m.forced == null) return; // finish what you're doing
        if (m.cur != null && m.forced != null && m.cur.prio >= m.forcedPrio) return;
        Acts.Act next = null;
        if (m.forced != null) {
            next = Acts.byId(m.forced);
            m.forced = null;
            m.forcedPrio = 0;
            if (next != null && (!Acts.allowed(next, c) || !next.ok(c))) next = null;
        }
        if (next == null) next = Acts.pick(c, m);
        if (next != null) start(m, next);
    }

    static void start(M m, Acts.Act a) {
        Body.end(m);
        m.cur = a;
        m.step = 0;
        m.stepUntil = 0;
        m.cool().put(a.id, ticks + a.cool * 20L);
        m.actsDone++;
        m.fun = clamp(m.fun + a.fun, 0, 1);
        m.company = clamp(m.company + (a.social ? 0.05 : 0), 0, 1);
    }

    // =================================================================== /mind command

    @SuppressWarnings({"unchecked", "rawtypes"})
    static void register(com.mojang.brigadier.CommandDispatcher<net.minecraft.class_2168> d) {
        d.register((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) ((com.mojang.brigadier.builder.LiteralArgumentBuilder) net.minecraft.class_2170.method_9247("mind")
            .requires(net.minecraft.class_2170.method_71774(net.minecraft.class_2170.field_31839)))
            .executes(cx -> list((net.minecraft.class_2168) cx.getSource())))
            .then(net.minecraft.class_2170.method_9247("on").executes(cx -> toggle((net.minecraft.class_2168) cx.getSource(), true))))
            .then(net.minecraft.class_2170.method_9247("off").executes(cx -> toggle((net.minecraft.class_2168) cx.getSource(), false))))
            .then(net.minecraft.class_2170.method_9244("bot", com.mojang.brigadier.arguments.StringArgumentType.word())
                .executes(cx -> show((net.minecraft.class_2168) cx.getSource(), com.mojang.brigadier.arguments.StringArgumentType.getString(cx, "bot")))
                .then(net.minecraft.class_2170.method_9247("awaken").executes(cx -> awaken((net.minecraft.class_2168) cx.getSource(),
                    com.mojang.brigadier.arguments.StringArgumentType.getString(cx, "bot"), true)))
                .then(net.minecraft.class_2170.method_9247("sleep").executes(cx -> awaken((net.minecraft.class_2168) cx.getSource(),
                    com.mojang.brigadier.arguments.StringArgumentType.getString(cx, "bot"), false)))));
    }

    private static void say(net.minecraft.class_2168 src, String text, class_124 color) {
        src.method_9226(() -> Txt.text(text, color), false);
    }

    private static int toggle(net.minecraft.class_2168 src, boolean on) {
        enabledByCommand = on;
        say(src, "Bot minds " + (on ? "on." : "off (bots only follow their orders)."), class_124.field_1065);
        return 1;
    }

    private static int list(net.minecraft.class_2168 src) {
        say(src, "Bot minds: " + (SmpConfig.get().minds && enabledByCommand ? "on" : "off") + ", " + Acts.count() + " behaviours, AI model: "
            + (Local.ready() ? "ready" : "none (phrase engine)") + (LocalBrain.ready() ? " (bundled)" : ""), class_124.field_1065);
        int n = 0;
        for (M m : MINDS.values()) {
            if (m.ctx == null) continue;
            say(src, (m.awake ? "* " : "- ") + m.name + " (" + m.archetype + ", " + moodWord(m) + ") doing: "
                + (m.cur == null ? "nothing" : m.cur.id) + (m.goal.isEmpty() ? "" : " | goal: " + m.goal), class_124.field_1080);
            if (++n >= 15) break;
        }
        if (n == 0) say(src, "No bot near a player right now.", class_124.field_1080);
        return 1;
    }

    private static int show(net.minecraft.class_2168 src, String bot) {
        M m = MINDS.get(bot);
        if (m == null) {
            say(src, "No mind for " + bot + " yet.", class_124.field_1061);
            return 0;
        }
        say(src, m.name + ": " + brief(bot, null), class_124.field_1080);
        say(src, "Doing: " + (m.cur == null ? "nothing" : m.cur.id) + ", behaviours done: " + m.actsDone + (m.awake ? ", awakened" : ""),
            class_124.field_1080);
        return 1;
    }

    private static int awaken(net.minecraft.class_2168 src, String bot, boolean on) {
        M m = mind(bot);
        m.awake = on;
        say(src, bot + (on ? " is awakened: it thinks with the AI model whenever a player is near." : " is back to habits only."),
            class_124.field_1065);
        return 1;
    }
}
