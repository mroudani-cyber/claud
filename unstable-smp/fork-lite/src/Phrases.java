package dev.unstablesmp;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * What bots say when no AI model answers, and the small talk they make on their own. Every
 * category has many lines with blanks filled from the moment ({p} the player, {t} their title,
 * {me} the bot, {k} the bot's side, {w} weather, {tod} time of day, {item} what the player holds,
 * {foe} a rival, {friend} a nearby bot, {dead} who just died, {ev} the latest big event).
 * A bot never reuses a line until it has gone through most of that category.
 */
final class Phrases {
    private static final Map<String, String[]> P = new HashMap<>();
    private static final Map<String, Deque<Integer>> USED = new ConcurrentHashMap<>();
    private static final Deque<String> GLOBAL = new ArrayDeque<>();

    private Phrases() {
    }

    private static void p(String cat, String... lines) {
        P.put(cat, lines);
    }

    static boolean has(String cat) {
        return P.containsKey(cat);
    }

    /** A fresh line of the category with the blanks filled, or "" if the category is unknown. */
    static String say(String bot, String cat, Map<String, String> v) {
        String[] lines = P.get(cat);
        if (lines == null || lines.length == 0) return "";
        Deque<Integer> used = USED.computeIfAbsent(bot + "|" + cat, k -> new ArrayDeque<>());
        int keep = Math.max(1, lines.length * 3 / 4);
        String out = null;
        for (int tries = 0; tries < 12 && out == null; tries++) {
            int i = FfaLife.R.nextInt(lines.length);
            if (used.contains(i)) continue;
            String s = fill(lines[i], v);
            synchronized (GLOBAL) {
                if (GLOBAL.contains(s)) continue;
            }
            used.addLast(i);
            while (used.size() > keep) used.pollFirst();
            out = s;
        }
        if (out == null) {
            int i = FfaLife.R.nextInt(lines.length);
            out = fill(lines[i], v);
        }
        synchronized (GLOBAL) {
            GLOBAL.addLast(out);
            while (GLOBAL.size() > 80) GLOBAL.pollFirst();
        }
        return out;
    }

    private static String fill(String s, Map<String, String> v) {
        if (s.indexOf('{') < 0) return s;
        StringBuilder b = new StringBuilder();
        int i = 0;
        while (i < s.length()) {
            char c = s.charAt(i);
            int j = c == '{' ? s.indexOf('}', i) : -1;
            if (j > i) {
                String key = s.substring(i + 1, j);
                String val = v == null ? null : v.get(key);
                b.append(val == null || val.isEmpty() ? dflt(key) : val);
                i = j + 1;
            } else {
                b.append(c);
                i++;
            }
        }
        return b.toString();
    }

    private static String dflt(String key) {
        return switch (key) {
            case "p" -> "you";
            case "t" -> "pro";
            case "k" -> "my people";
            case "w" -> "this weather";
            case "tod" -> "today";
            case "item" -> "that";
            case "foe" -> "the nether";
            case "friend" -> "the others";
            case "dead" -> "them";
            case "ev" -> "everything going on";
            default -> "";
        };
    }

    static {
        // ---- greetings
        p("greet", "hey {p}.", "yo {p}", "oh, hey.", "sup {p}", "hey. didn't see you there.", "{p}! you're alive.",
            "evening {p}.", "hi. you lost?", "hey hey.", "look who it is.", "oh it's {p}. hi.", "yo. what's up.",
            "hey, nice {item}.", "hey {p}, been a while.", "heyo.", "well well. {p}.", "hi {p}. careful out here.");
        p("greet_friend", "{p}!! good to see you.", "there's my favourite person.", "{p}! you made it.", "ayy {p}.",
            "missed you, {p}.", "finally, a friendly face.", "{p}! come here.", "you good, {p}? i heard about {ev}.",
            "my guy {p}.", "knew you'd show up.", "{p}! stick with me today.", "ha, {p}. we're still breathing.");
        p("greet_enemy", "you. again.", "keep walking, {p}.", "what do you want.", "didn't think you'd show your face here.",
            "{p}. i haven't forgotten.", "careful. i'm watching you.", "back off.", "oh great. you.",
            "one more step and we have a problem.", "you've got some nerve.", "say what you came to say.");
        p("greet_king", "my king.", "your majesty.", "{t}. we're with you.", "long live the {t}.", "orders, my king?",
            "the {t} walks among us.", "ready when you are, my king.", "it's an honour, {t}.", "we hold the line for you.",
            "{t}! the men will be glad you're here.", "at your service, my king.");
        p("greet_rival_king", "the {t}, in person. bold.", "you're a long way from your throne, {t}.",
            "funny, you look smaller up close.", "the {t}, walking alone? brave or stupid.", "my king would pay a lot for your head.");
        // ---- conversation
        p("agree", "yeah, fair.", "true that.", "can't argue with that.", "facts.", "100%.", "yeah i think so too.",
            "fair point.", "makes sense.", "i'm with you on that.", "you're not wrong.", "honestly yeah.", "that's real.");
        p("disagree", "nah.", "i don't buy it.", "hard disagree.", "you sure about that?", "that's not how i see it.",
            "nope.", "eh, not really.", "says you.", "i doubt it.", "lol no.");
        p("unknown", "no clue honestly.", "couldn't tell you.", "ask someone with a crown.", "i just got here, man.",
            "why would i know that?", "good question. no idea.", "depends who's winning.", "ask me after the war.",
            "beats me.", "no idea, sorry.", "i don't really follow that stuff.", "hm. ask around {k}.");
        p("confused", "what?", "huh?", "say that again?", "i didn't catch that.", "you lost me.", "what are you on about.",
            "come again?", "sorry, what?", "i'm confused.", "?");
        p("generic", "if you say so.", "fair enough.", "we'll see about that.", "keep your sword close out here.",
            "the kingdoms are restless {tod}.", "nobody's safe on this map.", "you hear the war drums?", "alright.",
            "heh.", "sounds like trouble.", "stay sharp.", "interesting.", "huh. ok.", "noted.", "i'll remember that.",
            "that's one way to see it.", "makes you think.", "whatever you say.", "right.", "mhm.", "funny you say that.",
            "you're a strange one, {p}.", "lot of talk for {tod}.", "i've heard worse ideas.");
        p("how_good", "honestly? good. {w}'s nice.", "not bad. alive, which is something.", "pretty good actually.",
            "good. ate today.", "chilling. you?", "doing alright. you?", "can't complain.", "better now you're here.");
        p("how_bad", "rough day.", "tired. the war doesn't stop.", "been better.", "lost a friend. so.", "hungry and cold.",
            "not great, {p}.", "honestly? scared.", "don't ask.");
        p("thanks", "anytime.", "np.", "don't mention it.", "you'd do the same.", "all good.", "yeah of course.",
            "you owe me one though.", "sure thing.");
        p("thanks_given", "thanks {p}, really.", "you're alright, {p}.", "appreciate it.", "oh nice, thanks!",
            "for me? thanks.", "i won't forget this.", "you didn't have to. thanks.", "legend. thank you.", "ty {p}.");
        p("insulted", "say that in a 1v1.", "big words for someone holding {item}.", "keep talking.", "ok.", "cry about it.",
            "you done?", "wow. ouch. anyway.", "i've been called worse by better.", "come say it closer.", "lol ok {p}.",
            "you'll regret that.", "remember who you said that to.");
        p("complimented", "oh, thanks.", "haha, you too.", "stop it.", "appreciate that, {p}.", "finally someone notices.",
            "you're alright yourself.", "heh. thanks.");
        p("bye", "later {p}.", "see you around.", "stay alive out there.", "cya.", "watch your back.", "bye {p}.",
            "don't die.", "until next time.", "go on then.", "peace.");
        p("name", "i'm {me}.", "{me}. you?", "name's {me}.", "they call me {me}.", "{me}. remember it.");
        p("follow_yes", "lead the way.", "right behind you.", "ok, going.", "sure, i'll come.", "let's move.", "on it.");
        p("follow_no", "nah, i'm good here.", "can't. got my post.", "not right now.", "go without me.", "i don't trust you that much.");
        p("stay_yes", "ok, i'll wait here.", "holding.", "not moving.", "sure, i'll stay.");
        // ---- moods and situations
        p("hurt", "ow.", "agh-", "that hurt.", "i'm bleeding here.", "need to heal.", "not good, not good.", "ugh.");
        p("low", "i need help!", "i'm almost dead!", "someone cover me!", "i'm out, i'm out!", "not like this!", "fall back!");
        p("flee", "nope, i'm out.", "run!", "not today!", "too many of them!", "go go go!", "everyone for themselves!");
        p("warn_hit", "hey! watch it.", "careful where you swing.", "do that again and see.", "what was that for?",
            "{p}. stop.", "you want a fight?", "last warning.");
        p("fight_back", "you asked for it.", "alright, let's go.", "come on then!", "big mistake, {p}.", "your funeral.");
        p("apology", "my bad.", "sorry, slipped.", "oops. sorry.", "didn't mean that.", "sorry {p}.");
        p("forgive", "fine. we're good.", "alright, i'll let it go.", "apology accepted. this time.", "eh, forget it.");
        p("victory", "gg.", "ez.", "that's how it's done.", "who's next?", "stay down.", "for {k}!", "rest easy.",
            "one less problem.", "told you.");
        p("taunt", "that all you got?", "come on, {p}.", "you swing like a villager.", "keep running.",
            "is that netherite or plastic?", "i've fought zombies scarier than you.", "nice armor. shame about the user.");
        p("grief", "no... {dead}.", "they got {dead}.", "{dead} didn't deserve that.", "rest easy, {dead}.",
            "i was just talking to {dead}.", "who did this to {dead}?", "not {dead}. not like that.");
        p("revenge", "you'll pay for {dead}.", "that was my friend, {p}.", "i'm coming for you, {p}.", "this isn't over.",
            "remember {dead}? i do.", "you picked the wrong one.");
        p("explosion", "WHAT was that?", "explosion! get down!", "my ears...", "who's blowing stuff up?", "that came from over there.",
            "tnt! move!", "the ground's shaking.");
        p("tnt", "tnt! run!", "it's lit, it's lit!", "get away from that!", "who placed that?!", "nope nope nope.");
        p("night", "it's getting dark.", "night again. stay close.", "i hate the night out here.", "hear that? zombies.",
            "should light something up.", "stars are out at least.", "nothing good happens at night.");
        p("morning", "morning.", "sun's up. finally.", "made it through the night.", "new day, same war.", "good morning {p}.");
        p("rain", "great. rain.", "i'm soaked.", "this rain won't stop.", "storm's coming.", "smells like rain.");
        p("hungry", "i'm starving.", "anyone got food?", "haven't eaten since yesterday.", "my stomach's eating itself.",
            "would kill for some bread.", "{p}, got any food?");
        p("eat", "mm.", "finally, food.", "better.", "needed that.", "*crunch* sorry.");
        p("bored", "so... bored.", "nothing ever happens.", "anyone want to do something?", "i'm gonna go dig a hole.",
            "how long do we stand here?", "wake me up when there's a war.", "*yawn*");
        p("curious_item", "ooh, what's that {item}?", "where'd you get that {item}?", "nice {item}.", "can i see the {item}?",
            "that {item} looks expensive.", "is that real {item}?");
        p("awe_gear", "full netherite? who are you.", "that gear... respect.", "you're stacked, {p}.", "rich kid.",
            "please don't point that at me.", "that's a lot of enchants.");
        p("mock_gear", "leather armour, really?", "you came to fight in that?", "is that iron? brave.",
            "you'll need more than that out here.", "cute sword.");
        p("ask_food", "spare some food, {p}?", "got anything to eat?", "i'd trade anything for steak right now.",
            "please, just one bread.", "my family hasn't eaten in days.");
        p("offer_food", "here, take some food.", "you look hungry. here.", "catch.", "eat something, {p}.", "share's fair.");
        p("gift_give", "here. for you.", "take this, i don't need it.", "a gift. don't make it weird.", "consider it thanks.",
            "here, you'll need this more than me.");
        p("stolen", "hey! that was mine!", "thief!", "put that back, {p}.", "i saw that.", "you just took my stuff?");
        p("joke", "why did the creeper cross the road? to get to the other ssssside.", "i'd tell you a nether joke but it's too hot.",
            "my sword's name is steve. don't ask.", "you know what's worse than a creeper? two creepers.",
            "i trained for this. by which i mean i hit a cow once.", "zombies are just people who skipped breakfast.",
            "my king said hold the line. nobody told me which line.", "i'm not lost, i'm exploring aggressively.");
        p("laugh", "lmao.", "hahaha.", "lol.", "bro.", "i can't.", "that's hilarious.", "dying.", "pff.");
        p("gossip", "you hear? {ev}.", "word is {foe} is planning something.", "don't tell anyone, but {ev}.",
            "people are saying {friend} can't be trusted.", "i heard the {foe} are coming this way.",
            "someone's been stealing from the stash.", "they say {dead} was betrayed.", "rumour is there's a bounty out.",
            "the kings are nervous. you can feel it.", "{friend} owes half the map money.");
        p("lore", "{k} wasn't always like this.", "my father fought for {k}.", "they say the nether king never sleeps.",
            "nutopia's the last free city, if you believe that.", "null soldiers don't talk. ever. creepy.",
            "the law thinks it runs this place.", "cindercrest used to be beautiful.", "pirates own the seas now.");
        p("recruit", "{k} could use someone like you.", "ever thought about joining {k}?", "we pay in diamonds and loyalty.",
            "fight with us, {p}. you'd be a legend.", "the {foe} won't stop. join us.");
        p("challenge", "you and me, {p}. 1v1.", "think you can take me?", "spar? first hit wins.", "let's see what you've got.");
        p("refuse", "no.", "not happening.", "i'll pass.", "ask someone else.", "nope.", "absolutely not.");
        p("secret", "between us? i don't trust my own captain.", "i hid diamonds near the old tree.", "the king's scared. i saw it.",
            "{friend} talks to the {foe} at night.", "i'm thinking of leaving {k}.", "i know who killed {dead}.");
        p("suspicious", "why are you breaking stuff here?", "what are you digging for?", "hey. that's not yours.",
            "i'm watching you, {p}.", "planning something?", "you're quiet. too quiet.");
        p("stared_at", "...what?", "can i help you?", "you're staring.", "something on my face?", "take a picture.", "hi?");
        p("scared", "i don't like this.", "something's wrong.", "did you hear that?", "i want to go home.", "stay close, please.");
        p("cheer", "let's goooo!", "yes!!", "that's what i'm talking about!", "for {k}!", "we're winning!", "huge!");
        p("mourn_player", "rip {dead}.", "f.", "{dead} went down.", "we lost {dead}.", "that one hurt.");
        p("laugh_fall", "lmao they fell.", "gravity: 1, {dead}: 0.", "who taught {dead} to walk.", "f in the chat for {dead}.");
        p("rage", "who did this?!", "i'll find them.", "nobody touches my friends.", "i'm done being nice.");
        p("relief", "phew.", "that was close.", "we made it.", "okay. okay. we're fine.", "never doing that again.");
        p("dread", "this is gonna be bad.", "i've got a bad feeling.", "war's coming. i can smell it.", "say goodbye to your friends.");
        p("orbital", "look up!", "what is that light?!", "orbital! run!", "the sky's falling!", "who has that kind of power?");
        p("mob", "zombie!", "skeleton over there.", "watch the creeper!", "mobs, behind you!", "ugh, spiders.");
        p("water", "can't swim in this armour!", "help, water!", "getting out, getting out.");
        p("lava", "HOT HOT HOT", "lava!", "i'm burning!");
        p("dig", "gonna dig a bit.", "might find something down here.", "stone, stone, more stone.", "ooh, ore.");
        p("build", "let me put a block here.", "quick wall.", "this'll help.", "up we go.");
        p("work", "back to work.", "someone has to do this.", "almost done.", "just a bit more.");
        p("bot_chat", "you see {p} earlier?", "how's your sword arm?", "i'm so tired.", "think we'll get paid this week?",
            "{foe} again, huh.", "remember {dead}?", "i miss the old days.", "you hungry?", "my feet hurt.",
            "the king's in a mood.", "watch the tree line.", "you owe me a steak.", "who's on night watch?");
        p("bot_reply", "yeah.", "tell me about it.", "same.", "don't start.", "ha, true.", "shh, someone's coming.",
            "later.", "no way.", "i know right.", "maybe.", "you always say that.");
        p("argue", "that was MY kill.", "you're doing it wrong.", "stop pushing.", "who made you captain?", "say that again.",
            "you're the reason we lost.");
        p("make_up", "okay, we're good.", "sorry about earlier.", "truce?", "fine. friends.");
        p("guard", "nobody gets past.", "holding this spot.", "eyes open.", "all quiet.", "stay back from the gate.");
        p("bow", "*bows*", "my king.", "for you, {t}.", "we kneel.");
        p("invite", "come with me, i'll show you something.", "follow me, {p}.", "this way.", "come on, quick.");
        p("directions", "{k} is that way.", "head toward the sun, you'll find it.", "past the hills, then left.",
            "follow the road, can't miss it.");
        p("lonely", "anyone there?", "it's quiet.", "hello?", "nobody comes out here.");
        p("sleepy", "so tired.", "i could sleep for a week.", "*yawn*", "night shift again...");
        p("dance", "ayy.", "party!", "let's gooo.", "vibing.");
        p("death_witness", "did you see that?!", "they're dead.", "{dead} just died over there.", "someone's killing people.");
        p("ask_help", "can you help me?", "need a hand, {p}.", "watch my back?", "please, help.");
        p("help_yes", "i got you.", "on my way.", "i'll help.", "say less.");
        p("trade", "i'll trade you for that {item}.", "what do you want for it?", "got gold? we can talk.",
            "everything has a price.");
        p("lie", "i was here all day, didn't see anything.", "no idea who did it.", "trust me.", "would i lie to you?");
        p("betray_hint", "loyalty is expensive these days.", "kings come and go.", "a smart man picks the winning side.",
            "i'm just waiting for the right moment.");
    }
}
