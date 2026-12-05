package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.ChapterCast;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryManager;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1270;
import net.minecraft.class_1277;
import net.minecraft.class_1657;
import net.minecraft.class_1661;
import net.minecraft.class_1707;
import net.minecraft.class_1713;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.class_3917;
import net.minecraft.class_5218;
import net.minecraft.class_5250;
import net.minecraft.class_747;
import net.minecraft.class_9290;
import net.minecraft.class_9296;
import net.minecraft.class_9334;
import net.minecraft.server.MinecraftServer;

/**
 * Character picker: a chest menu with a head for every Unstable SMP character.
 * Opens on a player's first join to the Story server, and any time with /characters.
 *
 * Picking goes straight through UnstableStory's own Party.pick, so it follows the
 * story's rules exactly:
 *  - solo players and party leaders play one of the characters that have their
 *    own storyline (ChapterCast.PLAYABLE) - the story ignores any other pick;
 *  - party members can be any character: they take over that character whenever
 *    it is in the leader's mission, and watch otherwise.
 */
final class CharacterMenu {
    private static Path file;
    private static final Gson GSON = new Gson();
    /** uuid -> last picked character id ("" = default). Also marks "has seen the picker". */
    private static Map<String, String> picks = new HashMap<>();
    private static String lastJson = "";
    private static final Map<UUID, Long> OPEN_AT = new HashMap<>();
    private static final Set<UUID> ONLINE = new HashSet<>();
    private static long ticks;
    private static Map<UUID, StoryCharacter> partyChars;

    private CharacterMenu() {}

    /** Playable characters first (they have storylines), then everyone else by role. */
    private static List<StoryCharacter> ordered() {
        // Wemmbu, then characters with a story of their own, then the other playable ones
        List<StoryCharacter> out = new ArrayList<>(List.of(StoryCharacter.WEMMBU));
        for (StoryCharacter c : ChapterCast.PLAYABLE) if (!out.contains(c) && counts(c)[0] > 0) out.add(c);
        for (StoryCharacter c : ChapterCast.PLAYABLE) if (!out.contains(c)) out.add(c);
        for (StoryCharacter.Role r : StoryCharacter.Role.values()) {
            for (StoryCharacter c : StoryCharacter.values()) if (c.role == r && !out.contains(c)) out.add(c);
        }
        return out;
    }

    // ---------------------------------------------------------------- data

    static void start(MinecraftServer server) {
        file = server.method_27050(class_5218.field_24188).resolve("unstablesmp-characters.json");
        picks = new HashMap<>();
        try {
            if (Files.exists(file)) {
                Map<String, String> m = GSON.fromJson(Files.readString(file), new TypeToken<Map<String, String>>() {}.getType());
                if (m != null) picks = new HashMap<>(m);
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read {}: {}", file, e.toString());
        }
        lastJson = GSON.toJson(picks);
    }

    static void save() {
        if (file == null) return;
        String json = GSON.toJson(picks);
        if (json.equals(lastJson)) return;
        try {
            Path tmp = file.resolveSibling(file.getFileName() + ".tmp");
            Files.writeString(tmp, json);
            Files.move(tmp, file, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            lastJson = json;
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not write {}: {}", file, e.toString());
        }
    }

    @SuppressWarnings("unchecked")
    private static Map<UUID, StoryCharacter> partyChars() {
        if (partyChars == null) {
            try {
                Field f = Party.class.getDeclaredField("CHAR");
                f.setAccessible(true);
                partyChars = (Map<UUID, StoryCharacter>) f.get(null);
            } catch (Throwable t) {
                partyChars = new HashMap<>();
                UnstableSmp.LOG.error("Can't read party character picks - they won't survive restarts: {}", t.toString());
            }
        }
        return partyChars;
    }

    private static boolean member(class_3222 p) {
        return Party.inParty(p) && !Party.isLeader(p);
    }

    /** What the player plays now (null = the mission's own character). */
    private static StoryCharacter current(class_3222 p) {
        return member(p) ? Party.character(p) : StoryManager.pov(StoryManager.progress(p));
    }

    /** After a restart, put a party member's character pick back (the story keeps it in memory only). */
    static void restoreMemberPick(class_3222 p) {
        if (!member(p) || Party.character(p) != null) return;
        String id = picks.get(p.method_5667().toString());
        StoryCharacter c = id == null || id.isEmpty() ? null : StoryCharacter.byId(id);
        if (c != null) partyChars().put(p.method_5667(), c);
    }

    // ---------------------------------------------------------------- tick

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 20 != 0) return;
        Set<UUID> now = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            now.add(id);
            String key = id.toString();
            // First time on the Story server: show the picker a few seconds after joining.
            if (!ONLINE.contains(id) && !picks.containsKey(key)) OPEN_AT.put(id, ticks + 60);
            Long at = OPEN_AT.get(id);
            if (at != null && ticks >= at) {
                OPEN_AT.remove(id);
                open(p, 0);
                Txt.tell(p, "Pick who you play in the story. Change it any time with /characters.", class_124.field_1076);
            }
            // Just joined a party: play the character they picked in this menu (the story itself
            // only knows picks made while already in the party, so they'd get Wemmbu's kit and
            // the picked character would stay a bot).
            if (member(p) && MEMBERS.add(id)) applyWish(p, picks.get(key));
            if (!member(p)) MEMBERS.remove(id);
            // Keep picks made through the story's own journal / commands too.
            if (member(p)) {
                StoryCharacter c = Party.character(p);
                if (c != null) picks.put(key, c.id());
            }
        }
        ONLINE.clear();
        ONLINE.addAll(now);
        OPEN_AT.keySet().retainAll(now);
        MEMBERS.retainAll(now);
        save();
    }

    private static final Set<UUID> MEMBERS = new HashSet<>();

    private static void applyWish(class_3222 p, String id) {
        if (Party.character(p) != null || id == null || id.isEmpty()) return;
        StoryCharacter c = StoryCharacter.byId(id);
        if (c == null) return;
        class_3222 leader = Party.leader(p);
        if (c == StoryManager.pov(StoryManager.progress(leader))) {
            Txt.tell(p, leader.method_7334().name() + " already plays " + c.displayName
                + " - you play the mission's own character. Pick someone else with /characters.", class_124.field_1054);
            return;
        }
        Party.pick(p, c); // the story's own pick: takes the bot's place and gives its kit
        warnNoKit(p, c);
        joinScene(p);
    }

    /**
     * After a party member picks: if the story didn't put them in the scene (their character's
     * bot wasn't standing there yet), bring them to the leader - where the party's story is.
     */
    static void joinScene(class_3222 p) {
        try {
            if (!member(p) || Party.spectating(p)) return;
            class_3222 leader = Party.leader(p);
            if (leader == p || leader.method_51469() == null) return;
            dev.unstablefarlands.story.PlayerProgress pr = StoryManager.progress(leader);
            if (!pr.started || pr.finished) return;
            boolean far = p.method_51469() != leader.method_51469() || p.method_5858(leader) > 32 * 32;
            if (!far) return;
            p.method_48105(leader.method_51469(), leader.method_23317() + 1.5, leader.method_23318(), leader.method_23321() + 1.5,
                java.util.Set.of(), p.method_36454(), 0.0F, true);
            p.field_6017 = 0.0;
            Txt.tell(p, "Brought you to " + leader.method_7334().name() + " - that's where your party's story is.", class_124.field_1076);
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Could not bring {} to the party: {}", p.method_7334().name(), t.toString());
        }
    }

    /** The story silently skips the kit when a character has none for this part. */
    private static void warnNoKit(class_3222 p, StoryCharacter c) {
        try {
            dev.unstablefarlands.story.PlayerProgress pr = StoryManager.progress(p);
            if (pr.chapter != null && Party.takesOver(p) && dev.unstablefarlands.story.StoryCast.kitFor(c, pr.chapter.part) == null) {
                Txt.tell(p, c.displayName + " has no kit in this part of the story - you keep your current gear.", class_124.field_1054);
            }
        } catch (Throwable ignored) {
        }
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("characters").executes(c -> open(c.getSource().method_9207(), 0)));
        d.register(class_2170.method_9247("character").executes(c -> open(c.getSource().method_9207(), 0)));
    }

    // ---------------------------------------------------------------- menu

    static void openFirst(class_3222 p) {
        open(p, 0);
    }

    static int open(class_3222 p, int page) {
        if (Mode.smp()) return Kits.open(p); // on the SMP map you pick a character with their kit
        if (!Mode.story()) {
            Txt.tell(p, "Characters are for Unstable Story - use /story to go there.", class_124.field_1080);
            return 0;
        }
        List<StoryCharacter> all = ordered();
        Gui g0 = new Gui("", 6);
        int per = g0.innerCount();
        int pages = (all.size() + per - 1) / per;
        int pg = Math.max(0, Math.min(page, pages - 1));
        boolean member = member(p);
        StoryCharacter cur = current(p);
        Map<StoryCharacter, String> takenBy = takenInParty(p);

        Gui g = new Gui("Characters  " + (pg + 1) + "/" + pages, 6, class_124.field_1065);
        dev.unstablefarlands.story.PlayerProgress pr = StoryManager.progress(p);
        if (member && pr.started && !pr.finished && pr.chapter != null && !StoryManager.paused(pr)) {
            final int step = pr.step;
            final StoryChapter ch = pr.chapter;
            SCENE.set(c -> {
                if (ch.playAs == c || StoryManager.pov(pr) == c) return true;
                boolean[] on = ChapterCast.onStage(ch, c);
                return step >= 0 && step < on.length && on[step];
            });
        } else {
            SCENE.remove();
        }
        for (int i = 0; i < per && pg * per + i < all.size(); i++) {
            StoryCharacter c = all.get(pg * per + i);
            g.set(g.inner(i), head(c, member, c == cur, takenBy.get(c)), pl -> choose(pl, c));
        }
        if (pg > 0) g.set(g.bottom(0), Gui.item(class_1802.field_8107, "\u00ab Previous page", class_124.field_1068), pl -> open(pl, pg - 1));
        if (pg < pages - 1) g.set(g.bottom(8), Gui.item(class_1802.field_8107, "Next page \u00bb", class_124.field_1068), pl -> open(pl, pg + 1));
        class_1799 def = Gui.item(class_1802.field_8137, member ? "Mission's own character" : "Wemmbu (default)", class_124.field_1065,
            member ? "You play whoever the mission gives you." : "The main storyline.");
        if (cur == null || (!member && cur == StoryCharacter.WEMMBU)) Gui.glow(def);
        g.set(g.bottom(2), def, pl -> choose(pl, null));
        g.set(g.bottom(4), Gui.item(class_1802.field_8529, "How it works", class_124.field_1054, member
            ? new String[] {"You're in a party: pick ANY character.", "You become them whenever they're", "in the mission, and watch otherwise."}
            : new String[] {"Gold = has their own storyline.", "Gray = join a party and pick them", "to play them in a friend's story."}), null);
        g.set(g.bottom(6), Gui.item(class_1802.field_8077, "Close", class_124.field_1061), class_3222::method_7346);
        SCENE.remove();
        g.open(p);
        return 1;
    }

    private static Map<StoryCharacter, String> takenInParty(class_3222 p) {
        Map<StoryCharacter, String> out = new EnumMap<>(StoryCharacter.class);
        if (!Party.inParty(p)) return out;
        class_3222 leader = Party.leader(p);
        for (class_3222 m : Party.online(p)) {
            if (m == p) continue;
            StoryCharacter c = m == leader ? StoryManager.pov(StoryManager.progress(m)) : Party.character(m);
            if (c != null) out.put(c, m.method_7334().name());
        }
        return out;
    }

    /** [missions played AS this character, Wemmbu's main-story missions they appear in] */
    private static final Map<StoryCharacter, int[]> COUNTS = new EnumMap<>(StoryCharacter.class);

    static int[] counts(StoryCharacter c) {
        return COUNTS.computeIfAbsent(c, k -> {
            int own = 0, in = 0;
            for (StoryChapter ch : StoryChapter.values()) if (ch.playAs == k) own++;
            for (StoryChapter ch : StoryChapter.story()) {
                try {
                    if (ch.playAs == null && ChapterCast.playable(ch, k)) in++;
                } catch (Throwable ignored) {
                }
            }
            return new int[] {own, in};
        });
    }

    private static class_1799 head(StoryCharacter c, boolean member, boolean selected, String taken) {
        boolean story = ChapterCast.PLAYABLE.contains(c);
        boolean canPick = member || story;
        class_1799 s = Gui.skinHead(c.ign);
        class_124 color = !canPick ? class_124.field_1080 : story ? class_124.field_1065 : class_124.field_1060;
        // Real in-game name as the title, the story's nickname under it.
        boolean ownStory = story && (c == StoryCharacter.WEMMBU || counts(c)[0] > 0);
        s.method_57379(class_9334.field_49631, Gui.title((selected ? "\u2714 " : "") + c.ign + (ownStory ? "  \u2605 OWN STORY" : ""), color));
        List<class_2561> lore = new ArrayList<>();
        lore.add(plain(Gui.LINE, class_124.field_1063));
        if (ownStory) lore.add(Gui.title("\u2605 HAS THEIR OWN STORY \u2605", class_124.field_1054));
        if (!c.displayName.equalsIgnoreCase(c.ign)) lore.add(plain("\"" + c.displayName + "\"", class_124.field_1068));
        lore.add(plain(role(c.role), roleColor(c.role)));
        lore.add(plain(" ", class_124.field_1080));
        if (story) {
            int[] n = counts(c);
            if (c == StoryCharacter.WEMMBU) {
                lore.add(plain("\u2726 The main storyline (" + n[1] + " missions)", class_124.field_1054));
            } else {
                if (n[0] > 0) lore.add(plain("\u2726 Own missions as " + c.displayName + ": " + n[0], class_124.field_1054));
                else lore.add(plain("\u2726 No storyline of their own", class_124.field_1080));
                lore.add(plain("\u2726 Plays the " + n[1] + " main-story missions " + c.displayName + " is in,", class_124.field_1054));
                lore.add(plain("   from " + c.displayName + "'s side", class_124.field_1054));
            }
        } else {
            lore.add(plain("\u2726 No missions of their own - join a party", class_124.field_1080));
            lore.add(plain("   and take " + c.displayName + "'s place in the story", class_124.field_1080));
        }
        if (taken != null) lore.add(plain("\u2726 Played by " + taken + " in your party", class_124.field_1076));
        if (member) {
            Boolean here = inScene(c);
            if (here != null) lore.add(here
                ? plain("\u2726 In the current scene - you play right away", class_124.field_1060)
                : plain("\u2726 Not in this scene - you'll WATCH until they appear", class_124.field_1054));
        }
        if (selected) lore.add(plain("\u25b6 SELECTED", class_124.field_1060));
        else if (canPick) {
            lore.add(plain(" ", class_124.field_1080));
            lore.add(plain("\u00bb Click to play as " + c.displayName, class_124.field_1054));
        }
        else lore.add(plain("\u2716 Party members only", class_124.field_1061));
        s.method_57379(class_9334.field_49632, new class_9290(lore));
        if (selected || ownStory) Gui.glow(s);
        return s;
    }

    /** For party members: is this character on stage in the party's current step? null = no mission running. */
    private static Boolean inScene(StoryCharacter c) {
        return SCENE.get() == null ? null : SCENE.get().apply(c);
    }

    private static final ThreadLocal<java.util.function.Function<StoryCharacter, Boolean>> SCENE = new ThreadLocal<>();

    private static class_124 roleColor(StoryCharacter.Role r) {
        return switch (r) {
            case PLAYER -> class_124.field_1065;
            case COMPANION, ALLY -> class_124.field_1060;
            case ANTAGONIST, BOSS -> class_124.field_1079;
            case ENEMY -> class_124.field_1061;
            case NPC -> class_124.field_1075;
        };
    }

    private static class_1799 item(class_1792 it, String name, class_124 color, List<String> lines) {
        class_1799 s = new class_1799(it);
        s.method_57379(class_9334.field_49631, plain(name, color));
        List<class_2561> lore = new ArrayList<>();
        for (String l : lines) lore.add(plain(l, class_124.field_1080));
        if (!lore.isEmpty()) s.method_57379(class_9334.field_49632, new class_9290(lore));
        return s;
    }

    private static class_5250 plain(String s, class_124 color) {
        return class_2561.method_43470(s).method_27694(st -> st.method_10977(color).method_10978(false));
    }

    private static String role(StoryCharacter.Role r) {
        return switch (r) {
            case PLAYER -> "Protagonist";
            case COMPANION -> "Companion";
            case ANTAGONIST -> "Antagonist";
            case ALLY -> "Ally";
            case BOSS -> "Boss";
            case NPC -> "Side character";
            case ENEMY -> "Enemy";
        };
    }

    /** Admin: set what someone plays, exactly as if they had clicked it in the menu. */
    static void set(class_3222 p, StoryCharacter c) {
        choose(p, c);
    }

    private static void choose(class_3222 p, StoryCharacter c) {
        boolean member = member(p);
        if (c != null && !member && !ChapterCast.PLAYABLE.contains(c)) {
            // Remember it: they become this character as soon as they join a party.
            p.method_7346();
            picks.put(p.method_5667().toString(), c.id());
            save();
            Txt.tell(p, "You'll play " + c.displayName + " when you join a friend's party (/storyparty or /flstory party join <player>). "
                + c.displayName + " has no storyline of their own to play alone.", class_124.field_1076);
            return;
        }
        p.method_7346();
        if (member) {
            Party.pick(p, c); // null = mission's own character
            if (c != null) warnNoKit(p, c);
            joinScene(p);
        } else {
            Party.pick(p, c == null ? StoryCharacter.WEMMBU : c);
            StoryMenu.afterPick(p, c); // picking alone doesn't start anything in the story - get them playing
        }
        picks.put(p.method_5667().toString(), c == null ? "" : c.id());
        save();
    }
}
