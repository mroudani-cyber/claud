package dev.unstablesmp;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_3222;

/**
 * The chapters of the beta storyline "The Nether War". Events, places, people and numbers follow
 * Parrot's video "50,000 Player Minecraft War: Nether VS Overworld"; every line here is written
 * in our own words (no captions are copied).
 */
final class BetaScript {
    private BetaScript() {}

    private static List<Beta.Chapter> chapters;

    static List<Beta.Chapter> chapters() {
        if (chapters == null) chapters = make();
        return chapters;
    }

    // ================================================================= step makers

    static final class S {
        final List<Beta.Step> l = new ArrayList<>();

        S say(String who, String text) {
            int dur = 40 + (int) (text.length() * 1.6);
            l.add(r -> {
                if (r.first()) Beta.say(r, who, text);
                if (r.age() % 4 == 0 && r.age() < text.length() * 1.2) Beta.blip(r, who);
                return r.age() >= dur;
            });
            return this;
        }

        S narr(String text) {
            return say("narrator", text);
        }

        S title(String t, String sub) {
            l.add(r -> {
                Missions.title(r.online(), Gui.title(t, class_124.field_1065), Gui.plain(sub, class_124.field_1080), 60);
                return true;
            });
            return this;
        }

        S tp(String site, String point) {
            l.add(r -> {
                Beta.teleport(r, site, point);
                return true;
            });
            return this;
        }

        S npc(String id, String who, String site, String point, int dx, int dy, int dz, float yaw) {
            l.add(r -> {
                Beta.npc(r, id, who, site, point, dx, dy, dz, yaw);
                return true;
            });
            return this;
        }

        S gone(String... ids) {
            l.add(r -> {
                for (String id : ids) Beta.npcGone(r, id);
                return true;
            });
            return this;
        }

        /** Objective: get within `radius` blocks of a point. */
        S go(String site, String point, int radius, String label) {
            l.add(r -> {
                Builder.Place pl = Beta.place(site, point);
                if (pl == null) return true;
                r.goal = site + "|" + point;
                double best = Double.MAX_VALUE;
                for (class_3222 p : r.online()) {
                    if (!p.method_51469().method_27983().method_29177().toString().equals(pl.dim())) continue;
                    double dx = p.method_23317() - pl.x(), dz = p.method_23321() - pl.z(), dy = p.method_23318() - pl.y();
                    best = Math.min(best, Math.sqrt(dx * dx + dz * dz + dy * dy * 0.25));
                }
                if (r.first()) for (class_3222 p : r.online()) Txt.tell(p, "» " + label, class_124.field_1065);
                Beta.showBar(r, label + (best < Double.MAX_VALUE ? "  (" + Math.round(best) + " blocks)" : ""), best == Double.MAX_VALUE ? 0 : (float) (1 - Math.min(1, best / 200)));
                if (best <= radius) {
                    r.checkpoint = site + "|" + point;
                    r.goal = null;
                    return true;
                }
                return false;
            });
            return this;
        }

        /** Soldiers to beat: waits until they are all gone (or 6 minutes). */
        S fight(String site, String point, int count, String kind, int spread, String label) {
            int[] total = {0};
            l.add(r -> {
                if (r.first()) {
                    Beta.wave(r, site, point, count, kind, spread);
                    total[0] = count;
                    for (class_3222 p : r.online()) Txt.tell(p, "» " + label, class_124.field_1061);
                }
                if (r.age() < 10) return false;
                int left = Beta.waveLeft(r);
                Beta.showBar(r, label + "  (" + left + " left)", total[0] == 0 ? 0 : 1f - (float) left / total[0]);
                return left == 0 || r.age() > 6 * 60 * 20;
            });
            return this;
        }

        S spawn(String site, String point, int count, String kind, int spread) {
            l.add(r -> {
                Beta.wave(r, site, point, count, kind, spread);
                return true;
            });
            return this;
        }

        S clearWave() {
            return cmd("kill @e[tag=usmp_wave]");
        }

        S strikes(int everySeconds) {
            l.add(r -> {
                r.strikeEvery = everySeconds;
                r.nextStrike = r.tick + 20L * Math.min(everySeconds, 8);
                return true;
            });
            return this;
        }

        S fog(boolean on) {
            l.add(r -> {
                r.fog = on;
                if (!on) Beta.cmd(r, "effect clear @a[tag=usmp_beta_p] minecraft:darkness");
                return true;
            });
            return this;
        }

        S cmd(String c) {
            l.add(r -> {
                Beta.cmd(r, c);
                return true;
            });
            return this;
        }

        S at(String site, String point, String c) {
            l.add(r -> {
                Beta.cmdAt(r, site, point, c);
                return true;
            });
            return this;
        }

        S effect(String effect, int seconds, int amp) {
            return cmd("effect give @a[tag=usmp_beta_p] " + effect + " " + seconds + " " + amp + " true");
        }

        S give(String item) {
            l.add(r -> {
                for (class_3222 p : r.online()) {
                    class_1799 st = Kits.item(r.server, item);
                    if (st != null && !p.method_31548().method_7394(st)) p.method_7328(st, false);
                }
                return true;
            });
            return this;
        }

        S sound(String id, float pitch) {
            return cmd("execute as @a[tag=usmp_beta_p] at @s run playsound " + id + " master @s ~ ~ ~ 1 " + pitch);
        }

        /** The chapter's gear: Parrot-style netherite set plus these. */
        S kit(String... extra) {
            l.add(r -> {
                Beta.loadout(r, extra);
                return true;
            });
            return this;
        }

        S wait(int seconds) {
            l.add(r -> r.age() >= seconds * 20L);
            return this;
        }
    }

    // ================================================================= the chapters

    private static List<Beta.Chapter> make() {
        List<Beta.Chapter> c = new ArrayList<>();

        // ---------------------------------------------------------- 1
        S s = new S();
        s.title("THE NETHER WAR", "1. Into High Water")
            .kit(Kits.BOW, "minecraft:arrow 64", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_water_breathing\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_water_breathing\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_water_breathing\"}]")
            .narr("The Unstable SMP: the biggest hardcore server, split into the Overworld, the Nether and the End.")
            .narr("The Nether attacked. In a few hours King ClownPierce took most of Spawn.")
            .narr("At Ntopia the Overworld held for over two hours - and won. But the war is far from over.")
            .narr("Parrot's kingdom and Cinderest - the kingdom of King Saps, who overthrew Parrot in the civil war - are now allies, for now.")
            .tp("ntopia", "table")
            .npc("saps", "saps", "ntopia", "table", 0, 0, 6, 180).npc("reina", "reina", "ntopia", "table", -2, 0, 0, 0).npc("theo", "theo", "ntopia", "table", 2, 0, 0, 0)
            .say("saps", "A day since Ntopia and not a word from Clown. Anyone heard anything?")
            .say("saps", "One of my scouts did: Clown gives a speech at his castle. In about an hour.")
            .say("parrot", "Then we go. Reina, Theo, Saps - grab supplies.")
            .gone("saps", "reina", "theo")
            .tp("highwater", "spawn")
            .npc("saps", "saps", "highwater", "spawn", 2, 0, 1, -90).npc("reina", "reina", "highwater", "spawn", 2, 0, -1, -90).npc("theo", "theo", "highwater", "spawn", 3, 0, 0, -90)
            .narr("The plan: sneak into High Water City. Clown took it at the start of the war, and its portal leads straight to his castle.")
            .say("reina", "They walled the whole place in.")
            .say("parrot", "Invisibility and water breathing, everyone. Armor off. We go in under the water.")
            .effect("minecraft:invisibility", 240, 0).effect("minecraft:water_breathing", 240, 0)
            .gone("saps", "reina", "theo")
            .go("highwater", "cove", 6, "Swim to the cove under the walls")
            .say("parrot", "We break in through the wall. ...Who has a pickaxe? I don't have a pickaxe.")
            .say("theo", "You didn't bring a pickaxe to the stealth mission? Lock in, Parrot.")
            .say("parrot", "Once we're inside: no talking. There's a cave up through the island.")
            .go("highwater", "columns", 4, "Take the water columns up into the city")
            .npc("saps", "saps", "highwater", "portal", 2, 0, 1, 180).npc("reina", "reina", "highwater", "columns", 1, 0, 2, 0).npc("theo", "theo", "highwater", "columns", -1, 0, 2, 0)
            .say("parrot", "Reina, Theo: stay here and keep watch - we'll need this way back out.")
            .say("parrot", "Saps, with me. I memorized the coordinates of Clown's castle when we raided his vault, about a year ago.")
            .go("highwater", "portal", 3, "Go through the portal to the Nether")
            .gone("saps");
        c.add(new Beta.Chapter("Into High Water", "0:00-0:10", "Sneak through High Water City to Clown's castle", s.l));

        // ---------------------------------------------------------- 2
        s = new S();
        s.title("THE NETHER WAR", "2. The Emperor's Speech")
            .kit(Kits.BOW, "minecraft:arrow 64", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]")
            .tp("clowncastle", "spawn")
            .npc("saps", "saps", "clowncastle", "spawn", 1, 0, 1, 180)
            .npc("clown", "clown", "clowncastle", "torin", 0, 0, 0, 180).npc("torin", "torin", "clowncastle", "torin", 2, 0, 0, 180)
            .say("saps", "That's Clown. And Torin.")
            .say("parrot", "We could take them right here... no carts, no gear. A 2v2 here is not winnable.")
            .go("clowncastle", "hide", 4, "Hide at the edge of the plaza and listen")
            .say("torin", "We had Reina's army beaten at Ntopia. Why pull back? And why the Great Sea, of all places?")
            .say("clown", "We would have lost too many. This war isn't only against the Overworld - Spoke and his army in the End can hit us any moment.")
            .gone("clown", "torin")
            .npc("clown", "clown", "clowncastle", "balcony", 0, 0, 0, 180)
            .spawn("clowncastle", "arena", 60, "crowd", 34)
            .sound("minecraft:event.raid.horn", 1f)
            .say("clown", "Players of the Nether. My army. I stand before you today not as your commander - as your emperor.")
            .say("clown", "Our invasion was a triumph. In a single day we wiped out more than ten thousand players and took every major city.")
            .say("clown", "We stepped back at Ntopia, yes. But our enemies are on their knees.")
            .say("clown", "Next we march to a civilization in the Great Sea, to find TEN.")
            .say("clown", "Ten wins us this war. Ten gives us the Overworld. With Ten we destroy Spoke and his army.")
            .say("clown", "Glory to the Nether. The age of the Overworld is almost over.")
            .clearWave().gone("clown")
            .say("saps", "...Ten? What is Ten?")
            .say("parrot", "A code name? An item, a group, a weapon? He said it wins him the whole war.")
            .say("saps", "Or it's a trick to pull our army to the sea while he walks into Ntopia.")
            .say("parrot", "Back to Reina and Theo. Now.")
            .go("clowncastle", "spawn", 3, "Back through the portal")
            .gone("saps");
        c.add(new Beta.Chapter("The Emperor's Speech", "0:04-0:10", "Clown's speech: 10,000 players wiped, and 'Ten'", s.l));

        // ---------------------------------------------------------- 3
        s = new S();
        s.title("THE NETHER WAR", "3. Caught")
            .kit(Kits.BOW, "minecraft:arrow 64", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]", "minecraft:potion[potion_contents={potion:\"minecraft:long_invisibility\"}]")
            .tp("highwater", "portal")
            .npc("saps", "saps", "highwater", "portal", 1, 0, 1, 180)
            .say("parrot", "Where is everyone? ...Armor on. ARMOR ON.")
            .npc("theo", "theo", "highwater", "columns", 0, 0, 2, 0)
            .say("theo", "I coughed! I just coughed!")
            .say("reina", "He couldn't stay off his phone for five minutes.")
            .fight("highwater", "columns", 10, "soldier", 8, "Fight your way out of High Water")
            .npc("flame", "flame", "highwater", "columns", 3, 0, 3, 0).npc("skrilly", "skrilly", "highwater", "columns", 4, 0, 2, 0)
            .say("flame", "Boots! I've got boots - catch!")
            .say("parrot", "Flame?! You actually came.")
            .say("parrot", "This is one legion. One. Everyone to me - last invisibility potion, then down the river, head west.")
            .effect("minecraft:invisibility", 120, 0).effect("minecraft:water_breathing", 120, 0)
            .gone("saps", "theo", "flame", "skrilly")
            .go("highwater", "river", 8, "Escape down the river to the west")
            .npc("flame", "flame", "highwater", "river", 2, 0, 0, -90).npc("skrilly", "skrilly", "highwater", "river", 2, 0, 2, -90)
            .npc("saps", "saps", "highwater", "river", -2, 0, 2, 90).npc("reina", "reina", "highwater", "river", 0, 0, 3, 180).npc("theo", "theo", "highwater", "river", -2, 0, 0, 90)
            .say("flame", "Skrilly and I were in the End, checking on the tomb of the mafia. Null everywhere.")
            .say("flame", "We came back to find Clown had taken the whole Overworld in about four hours. Everything but Ntopia.")
            .say("parrot", "That was maybe one percent of his army back there.")
            .say("flame", "So you forgave Saps now?")
            .say("parrot", "I didn't forgive him. Working with him is what's best for the Overworld.")
            .say("saps", "I betrayed the one who was ruining the server. That's all.")
            .say("flame", "Skrilly, meet everyone: Parrot, the smart one. Theo, the bird. Saps - the guy who put us in his prison. And Reina.")
            .say("parrot", "So: Clown is going to the Great Sea for 'Ten'. We have to get there first.")
            .say("parrot", "Theo, Reina, Skrilly, Flame - back to Ntopia. Saps and I go to the Kingdom of the Caves.")
            .gone("flame", "skrilly", "saps", "reina", "theo");
        c.add(new Beta.Chapter("Caught", "0:10-0:20", "Theo coughs; Flame and Skrilly return from the End", s.l));

        // ---------------------------------------------------------- 4
        s = new S();
        s.title("THE NETHER WAR", "4. The Kingdom of the Caves")
            .kit(Kits.BOW, "minecraft:arrow 64", "minecraft:oak_boat")
            .tp("cavekingdom", "spawn")
            .npc("saps", "saps", "cavekingdom", "spawn", 1, 0, 1, 180)
            .say("parrot", "They have ice boat highways all over the server - one goes all the way to the Great Sea.")
            .say("parrot", "Clown has Nether travel. If we want to beat him there, we need their tunnels.")
            .say("saps", "It's under the biggest mountain you'll ever see. Forty thousand blocks past the southern border.")
            .go("cavekingdom", "ambush", 6, "Head for the mountain")
            .npc("torin", "torin", "cavekingdom", "ambush", 0, 0, -8, 0)
            .say("saps", "Parrot - there's a whole army. That's Torin!")
            .spawn("cavekingdom", "ambush", 10, "soldier", 10)
            .wait(4)
            .npc("young", "young", "cavekingdom", "ambush", 0, 0, 6, 180)
            .say("young", "KINGDOM OF THE CAVES - CHARGE!")
            .fight("cavekingdom", "ambush", 6, "soldier", 8, "Fight beside the Kingdom of the Caves")
            .clearWave().gone("torin", "young")
            .go("cavekingdom", "throne", 5, "Follow Young to the throne room")
            .npc("young", "young", "cavekingdom", "throne", 0, 1, -3, 0)
            .say("parrot", "Young? You lead the Kingdom of the Caves now? I thought it was Arachnid.")
            .say("young", "I took him down. I had to prove I was the stronger one.")
            .say("young", "It's dark because Clown hoards everything we used to brew night vision with. Welcome to the kingdom.")
            .say("parrot", "Clown has taken all of Spawn except Ntopia. He's going to the Great Sea. Can we use your ice paths?")
            .say("young", "Use them. But I want no part in this war. I built this for my people - I won't throw it away.")
            .say("young", "Wemmbu? He ran after I beat him with my royal skill. Haven't seen him since.")
            .npc("codm", "codm", "cavekingdom", "throne", 3, 1, 2, 0)
            .say("codm", "Sorry - did you say Flame? FlameFrags? I know him! From High Water - Woo, Jaden... Can I come with you?")
            .say("parrot", "It's dangerous up on the surface, but... sure, come along.")
            .gone("codm", "young")
            .tp("ntopia", "table")
            .npc("saps", "saps", "ntopia", "table", 0, 0, 6, 180).npc("flame", "flame", "ntopia", "table", -3, 0, 6, 180).npc("codm", "codm", "ntopia", "table", 3, 0, 6, 180)
            .narr("At Ntopia, Flame takes one look at CODMaster: an old enemy who wants him dead. He stays with the group anyway.")
            .say("saps", "We split our forces 50/50. Parrot leads the expedition to the Great Sea - pick your own squad if you don't trust me.")
            .say("flame", "Do we really trust Saps after Cinderest? What if he betrays us the moment we leave?")
            .say("parrot", "If he betrays us, he loses too. It's mutually assured destruction.")
            .gone("flame", "codm")
            .narr("Parrot picks his squad: Reina, Flame, Skrilly, LettuceK and the assassin ShoeBilly. Theo stays to guard the city.")
            .go("ntopia", "stage", 4, "Get up on the platform - the army is waiting on the plaza")
            .spawn("ntopia", "plaza", 40, "crowd", 18)
            .say("parrot", "Players of the Overworld. Ntopia is the last safe place in Spawn.")
            .say("parrot", "Five friends, five thousand troops from Cinderest and five thousand from my army go with me into the Great Sea to stop Clown.")
            .say("parrot", "Many of us won't come back. Remember why we go. Glory to the Overworld!")
            .sound("minecraft:event.raid.horn", 1.4f)
            .clearWave()
            .tp("cavekingdom", "tunnel")
            .go("cavekingdom", "tunnel", 4, "Take the ice boat tunnel - a four hour ride to the Great Sea")
            .at("cavekingdom", "tunnel", "execute as @a[tag=usmp_beta_p,distance=..30] at @s run summon minecraft:oak_boat ~ ~0.5 ~ {Tags:[\"usmp_beta\",\"usmp_beta_temp\",\"usmp_iceboat\"]}")
            .cmd("execute as @a[tag=usmp_beta_p] at @s run ride @s mount @e[type=minecraft:oak_boat,tag=usmp_iceboat,limit=1,sort=nearest,distance=..3]")
            .say("young", "Keep your head down in the tunnel. Packed ice the whole way - you'll be at the sea before you know it.")
            .sound("minecraft:entity.boat.paddle_water", 1f)
            .wait(8)
            .narr("Four hours of ice later...")
            .cmd("kill @e[tag=usmp_iceboat]")
            .gone("saps");
        c.add(new Beta.Chapter("The Kingdom of the Caves", "0:20-0:37", "Young's kingdom, the ice boat tunnel, 10,000 troops", s.l));

        // ---------------------------------------------------------- 5
        s = new S();
        s.title("THE NETHER WAR", "5. Guardian City")
            .kit(Kits.BOW, "minecraft:arrow 64", "minecraft:mace[enchantments={density:5,wind_burst:3,unbreaking:3,mending:1}]", "minecraft:wind_charge 16")
            .tp("guardiancity", "spawn")
            .narr("The next civilization is 15,000 blocks out: Guardian City, the biggest in the Great Sea.")
            .say("parrot", "Clown has hundreds of thousands of players, and two elite PvPers: Torin the Titan and Fere.")
            .say("billy", "Don't call Triple T good. He's a mace spammer. Fere was decent, I'll admit.")
            .say("lettuce", "And Ember Rat - the one who built TNT cannons and tore down Law.")
            .npc("prism", "prism", "guardiancity", "mayor", 0, 0, 0, 180).npc("lettuce", "lettuce", "guardiancity", "spawn", 2, 0, 0, 0)
            .go("guardiancity", "mayor", 4, "Find the mayor of Guardian City")
            .say("parrot", "Prism Marina? Clown Pierce has invaded the Overworld. We think your city is next.")
            .say("prism", "The king of the NETHER is coming to invade the Great Sea. Sure he is.")
            .say("parrot", "He's looking for something called Ten. Do you know what that is?")
            .say("prism", "Ten guardians? Ten turtles? We're not moving. Your army can stay the night if it likes.")
            .say("lettuce", "I stomped the Great Sea once, and if I could do it, he can do it easier.")
            .say("prism", "Let me at least show you around: our bridges, the dolphin farm, the elder guardian and turtle farms.")
            .say("reina", "Ten dolphins? Is that it?")
            .narr("The city is open on every side and its walls have holes in them. Parrot changes the plan: get Clown alone, and let ShoeBilly finish him.")
            .say("parrot", "Flame, Lettuce, Skrilly - go find Jaden. A fighter like him would change everything. Be back within three hours.")
            .say("reina", "So what do you actually do, ShoeBilly?")
            .say("billy", "Assassin for hire. Pay me enough and I'd take anyone. You don't get an elytra and fireworks for nothing.")
            .say("billy", "Theo? I picked him off the street like a stray. He was going to be better than me.")
            .gone("prism")
            .go("guardiancity", "beacon", 8, "Scout with Reina - a happy ghast with four Clown soldiers flew east")
            .fight("guardiancity", "beacon", 4, "scout", 4, "Kill all four scouts - if one escapes, it's over")
            .at("guardiancity", "beacon", "setblock ~ ~ ~ minecraft:air")
            .say("reina", "They were signalling the army with that beacon. Destroy any trace we were here.")
            .at("guardiancity", "beacon", "summon minecraft:happy_ghast ~ ~2 ~-6 {PersistenceRequired:1b,equipment:{body:{id:\"minecraft:red_harness\",count:1}},Tags:[\"usmp_beta\",\"usmp_beta_temp\"],CustomName:{text:\"Clown's ghast\",color:\"red\"}}")
            .say("reina", "And they left their ghast behind. Climb on - we fly back to the wall.")
            .cmd("execute as @a[tag=usmp_beta_p] at @s run ride @s mount @e[type=minecraft:happy_ghast,limit=1,sort=nearest,distance=..40]")
            .wait(12)
            .cmd("execute as @a[tag=usmp_beta_p] run ride @s dismount")
            .give("minecraft:wind_charge 16")
            .go("guardiancity", "ships", 12, "Redstone battleships! Get to the wall and see")
            .say("billy", "There are about twenty more ships behind these three. Fifty, sixty players on each.")
            .say("parrot", "Reina and I take the left boat. Flame and Lettuce the middle - Torin's on it. Skrilly and Billy the right.")
            .fight("guardiancity", "ships", 14, "prisoner", 10, "Stop the battleships (their prisoners wear bound armor)")
            .fight("guardiancity", "ships", 1, "elite:torin", 2, "Torin the Titan is on the middle ship")
            .npc("clown", "clown", "guardiancity", "flagship", 0, 0, 0, -90)
            .say("billy", "It's Clown. On the very top of a much bigger ship.")
            .say("parrot", "Hide. When I blow the horn, Billy - you come in and mace him.")
            .go("guardiancity", "wall", 6, "Go talk to Clown")
            .say("parrot", "You're sending my own Overworld players at us as prisoners on your ships?")
            .say("clown", "In this world, Parrot, everyone is a prisoner. All of us are chained to something.")
            .say("parrot", "We killed all your soldiers.")
            .say("clown", "I sent them in to die. Ten? I have no idea what you mean.")
            .sound("minecraft:item.goat_horn.sound.0", 1f)
            .wait(3)
            .say("clown", "Calling for help? Go on, blow it again. Everyone - kill Parrot.")
            .narr("ShoeBilly never comes. Behind the flagship, a whole legion on boats - about 30,000 players.")
            .spawn("guardiancity", "wall", 12, "soldier", 10)
            .say("parrot", "The city's gone. RUN. Don't turn around!")
            .gone("clown", "lettuce")
            .go("guardiancity", "escape", 10, "Escape west by boat")
            .clearWave()
            .narr("The army of the Overworld is gone. What's left: Parrot, Reina, Flame, Lettuce, Skrilly and CODMaster.")
            .npc("billy", "billy", "guardiancity", "escape", 3, 0, 0, 90)
            .say("billy", "I was scouting the flank. I caught a squadron and made them talk: Clown is going to the Amplified to find Ten.")
            .say("flame", "We had Clown stalled for three minutes. He'd be dead.")
            .say("parrot", "We take the Nether roof to the Amplified. Without an army we're fast. It's the only way to beat him there.")
            .say("lettuce", "Seven of us, through Clown's own dimension, with no army? If we die, everything collapses. Let's find more help in the Overworld.")
            .say("parrot", "And if Clown gets Ten first, the whole Overworld falls. Saps made me the leader - I'm putting my foot down.")
            .narr("They vote. Parrot, Lettuce, a vote each - and the last vote decides it: the Nether roof.")
            .gone("billy");
        c.add(new Beta.Chapter("Guardian City", "0:37-1:41", "Battleships, Torin, Clown's flagship - and the fall of the city", s.l));

        // ---------------------------------------------------------- 6
        s = new S();
        s.title("THE NETHER WAR", "6. The Nether Roof")
            .kit("minecraft:mace[enchantments={density:5,wind_burst:3,unbreaking:3,mending:1}]", "minecraft:elytra[unbreakable={}]", "minecraft:firework_rocket 64", "minecraft:wind_charge 32")
            .tp("netherroof", "spawn")
            .narr("About 100,000 blocks of bedrock to the Amplified - eight times shorter than the Overworld.")
            .say("billy", "Behind us - a legion on horses. Five hundred at least, two or three thousand blocks back.")
            .say("parrot", "Eighty thousand blocks to go. Those with elytras and a mace - Flame, Billy - hold them. Thirty kills is something.")
            .fight("netherroof", "spawn", 8, "rider", 10, "The horse legion's vanguard caught up - hold them off")
            .narr("Flame, ShoeBilly and Lettuce turn back to fight. The rest run.")
            .strikes(40)
            .say("parrot", "That sound - the wither... but no death message. SHIELDS!")
            .go("netherroof", "shelter", 4, "Get under the obsidian roof")
            .say("skrilly", "I'm writing down where every strike lands. The coordinates, in a book.")
            .say("parrot", "And I'll time it: the wither sound, then the TNT. The delay tells us how far away the machine is.")
            .wait(45)
            .say("parrot", "Two more hits, from spots far enough apart. Then we can work it out.")
            .wait(45)
            .give("minecraft:writable_book[writable_book_content={pages:[\"C1: (10724, 43500)\\nC2: (12044, 43500)\\nC3: (13078, 43800)\\nC4: (17520, 44120)\\n\\nTime 1: 6.45 seconds\\nTime 2: 5.00 seconds\\nTime 3: 3.75 seconds\\nTime 4: 2.25 seconds\"]}]")
            .narr("Time of flight: the TNT travels at 851.49 blocks a second. Four circles, one point where they cross: about x 15,900, z 45,200.")
            .say("parrot", "There. Go, go - keep eating golden apples!")
            .go("netherroof", "machine", 6, "Find the orbital machine")
            .strikes(0)
            .npc("ember", "ember", "netherroof", "machinetop", 0, 1, 0, 180)
            .say("reina", "Someone's on top - Ember Rat, one of Clown's elite.")
            .wait(2).gone("ember")
            .say("parrot", "They looted the dispensers. Blow it with a TNT minecart and get out.")
            .at("netherroof", "machine", "summon minecraft:tnt_minecart ~ ~ ~-3 {Tags:[\"usmp_beta\",\"usmp_beta_temp\"]}")
            .go("netherroof", "exit", 3, "Portal out - 10,000 blocks east of the city");
        c.add(new Beta.Chapter("The Nether Roof", "1:41-2:03", "The horse legion and the orbital machine (851.49 blocks/s)", s.l));

        // ---------------------------------------------------------- 7
        s = new S();
        s.title("THE NETHER WAR", "7. The Amplified")
            .kit("minecraft:mace[enchantments={density:5,wind_burst:3,unbreaking:3,mending:1}]", "minecraft:elytra[unbreakable={}]", "minecraft:firework_rocket 64", Kits.PICK)
            .tp("amplified", "spawn")
            .go("amplified", "monoliths", 10, "What are those giant stone pillars?")
            .narr("Eight giant stone monoliths round a key carved into the ground, its X's traced in gold. Three of the monoliths carry writing.")
            .say("skrilly", "That's a pigpen cipher - Theo and I solved one once. T... E... N. It says TEN.")
            .say("skrilly", "This one says R-I-A. And this one J-I-N.")
            .say("parrot", "Mine the gold. If Clown finds these, they're a clue for him too.")
            .go("amplified", "edge", 6, "Cross the mountains to the city by the ravine")
            .npc("flame", "flame", "amplified", "edge", 3, 0, 0, 0).npc("lettuce", "lettuce", "amplified", "edge", -3, 0, 0, 0)
            .say("flame", "Took you long enough.")
            .say("parrot", "That ravine goes straight down into the void. There - a flying machine coming over.")
            .tp("amplified", "city")
            .npc("mayor", "mayor", "amplified", "mayor", 0, 0, 0, 180)
            .say("parrot", "Clown is invading the Overworld and we think he's coming here. He's after something called Ten.")
            .say("mayor", "Ten... A player stayed here a little over a month ago. Their name was Ten. T-E-N.")
            .say("mayor", "They didn't say much. When they left, they said they were going to the Mist.")
            .say("mayor", "The Mist is a region of the Amplified. Hard to see, huge, and deadly.")
            .say("reina", "They're here! Across the ravine!")
            .say("parrot", "Six stasis chambers by the edge. CODMaster - if one of us falls into the void, you pull our pearl.")
            .gone("mayor")
            .fight("amplified", "bridgehead", 14, "soldier", 12, "Hold the ravine - stop them bridging across")
            .fight("amplified", "bridgehead", 12, "soldier", 12, "They keep coming - break the bridges")
            .say("parrot", "We held them long enough. Fall back!")
            .go("amplified", "fallback", 8, "Fall back through the city")
            .say("flame", "Parrot - meet me in the Mist.")
            .gone("flame", "lettuce");
        c.add(new Beta.Chapter("The Amplified", "2:04-2:35", "TEN RIA JIN, the ravine and the stasis chambers", s.l));

        // ---------------------------------------------------------- 8
        s = new S();
        s.title("THE NETHER WAR", "8. Treebo and the Mist")
            .kit("minecraft:mace[enchantments={density:5,wind_burst:3,unbreaking:3,mending:1}]", "minecraft:elytra[unbreakable={}]", "minecraft:firework_rocket 64", Kits.BOW, "minecraft:arrow 64")
            .tp("treebo", "spawn")
            .narr("With nowhere to go, Parrot, Reina and ShoeBilly reach Treebo Village - a year after Parrot last saved it.")
            .npc("dtown", "dtown", "treebo", "mayor", 0, 0, 0, 180).npc("sammy", "sammy", "treebo", "mayor", 2, 0, 0, 180)
            .npc("billy", "billy", "treebo", "spawn", 2, 0, -3, 180).npc("reina", "reina", "treebo", "spawn", -2, 0, -3, 180)
            .go("treebo", "mayor", 4, "Find DTown Cat")
            .say("dtown", "King Parrot! And look - we built you and Theo a statue.")
            .say("parrot", "Clown is invading the Overworld and he's out here looking for a player called Ten. Can we stay a few days?")
            .say("dtown", "Stay as long as you like. Our home is your home.")
            .narr("For a few days they mine and work around the village. Treebo throws a festival for their return.")
            .say("reina", "If you're not going to help, can you go somewhere else?")
            .say("billy", "Why? You're doing a perfectly good job without me.")
            .go("treebo", "scout", 10, "Scout the edge of the perimeter")
            .say("billy", "Theo and I met when the invisible mafia tried to take the server. I trained him for two months. His last test: I sent him to the Farlands to kill everyone...")
            .say("billy", "That's all you get for what you paid. Assassins shouldn't care about anybody.")
            .say("parrot", "Believe it or not - you're my friend.")
            .narr("A Clown scouting vine, 10,000 blocks from Treebo. Parrot orders the evacuation in the middle of the festival.")
            .sound("minecraft:entity.generic.explode", 0.6f)
            .narr("Portal bombing: TNT minecarts from Nether portals in the sky. A legion follows its netherrack breadcrumbs west.")
            .gone("dtown", "sammy", "billy", "reina")
            .tp("mist", "spawn")
            .go("mist", "lookout", 8, "Follow them to the floating islands")
            .npc("clown", "clown", "mist", "stage", 0, 0, 0, 0)
            .spawn("mist", "stage", 12, "crowd", 6)
            .say("clown", "I know you're tired. Every death, every battle has brought us closer to Ten.")
            .say("clown", "Once we find Ten in the Mist, he will build us the World Destroyer - and the Overworld falls.")
            .clearWave().gone("clown")
            .say("parrot", "A world destroyer. That's what Ten is for: the one player who can build it.")
            .go("mist", "house", 3, "They went into that house - follow the tunnel")
            .go("mist", "tunnel", 5, "Through the tunnel to the Mist")
            .fog(true)
            .npc("skrilly", "skrilly", "mist", "civ", 0, 0, 4, 180)
            .say("skrilly", "I was trapped in here for years - I know every corner. Follow me to the Mist civilization.")
            .gone("skrilly")
            .say("parrot", "Shh - a whole battleship in the fog. Scouts. Drop the TNT right on them.")
            .fight("mist", "tunnel", 8, "scout", 6, "Ambush the scout battleship in the fog")
            .say("reina", "Netherite, food - take it all and go, before one of them reports back.")
            .npc("skrilly", "skrilly", "mist", "civ", 0, 0, 4, 180)
            .go("mist", "civ", 5, "Follow Skrilly")
            .give("minecraft:written_book[written_book_content={title:\"Ten\",author:\"Ten\",pages:[\"Use your name to decode:\\n\\nG avg phwlenl gqwhbiam\\n\\nG frf udvqamq cpbdanw\"]}]")
            .say("skrilly", "We found a book. Signed by Ten.")
            .say("parrot", "Not a Caesar cipher... a Vigenere cipher - with the key JIN. It says: X 600,000, Z 600,000.")
            .fight("mist", "civ", 14, "soldier", 12, "Clown's army attacks the Mist with happy ghasts")
            .npc("clown", "clown", "mist", "civ", 6, 0, 6, 180)
            .say("clown", "We have your ShoeBilly. Tell me where Ten is - Parrot: Billy, or Ten?")
            .gone("clown")
            .say("parrot", "Ten first. Flame - your wolf cannon. Blast Lettuce and me to 600,000 600,000.")
            .fog(false)
            .go("mist", "ten", 4, "X 600,000 Z 600,000 - climb the hill to the house")
            .npc("ten", "ten", "mist", "ten", 0, 0, -2, 180)
            .say("ten", "I'm not taking visitors.")
            .say("parrot", "Clown wants you to build the World Destroyer. Come with us - somewhere safe.")
            .say("ten", "Two years, and nothing changed. Always 'Ten, do this'. I came all the way out here to be free.")
            .npc("clown", "clown", "mist", "ten", 3, 0, 2, 180)
            .say("clown", "Ten. Come with me. Be a prisoner one last time - and then you're free.")
            .say("lettuce", "He's lying to you!")
            .narr("Ten goes with Clown.")
            .npc("billy", "billy", "mist", "ten", -3, 0, 2, 180)
            .say("billy", "At Capital City, Clown paid me to frame you for killing 43 people. That's where my mace and elytra came from.")
            .say("billy", "I don't have friends, Parrot. I have customers.")
            .say("lettuce", "Go. I'll hold them. You'll be a great king.")
            .gone("ten", "clown", "billy")
            .narr("LettuceK dies holding them off. Parrot escapes.")
            .say("reina", "We're done waiting for Clown to attack. If we want to beat the Nether, we take the fight to them.")
            .title("TO BE CONTINUED", "We're going to the Nether.");
        c.add(new Beta.Chapter("Treebo and the Mist", "2:35-4:00", "Treebo, the World Destroyer, Ten and the betrayal", s.l));
        return c;
    }
}
