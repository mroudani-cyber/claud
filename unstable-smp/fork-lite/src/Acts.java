package dev.unstablesmp;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * The behaviour catalogue: what a bot can do with its body and its mouth, when it fits, and how much
 * a given personality wants to. One line per behaviour:
 *
 *   id | priority | cooldown seconds | conditions | desire | steps
 *
 * Conditions are words that must all hold ("!" negates): player, near, close, friend, night, hurt...
 * Desire is a sum: a number plus trait*weight terms (brave social greed aggro curious loyal humor
 * chatty lazy schemer, energy food company fun safety mood, and tired hunger lonely bored fear pain aff).
 * Steps are run in order by Body: look:pl, nod, crouch:3, jump:2, swing:2, say:greet, walk:pl:3,
 * follow:200, wait:20, eat, give:minecraft:bread 2, mine, pillar:3, attack:tg, fx:heart ... and b2...
 * steps make the other bot answer back. "react" behaviours only start from events (hits, deaths,
 * explosions, chat) and are never chosen on their own.
 */
final class Acts {
    static final class Act {
        String id;
        int prio;
        int cool;
        String[] conds;
        double base;
        String[] terms;
        List<String> steps;
        boolean moves;
        boolean social;
        boolean react;
        double fun;

        boolean ok(Mind.Ctx c) {
            for (String k : conds) {
                if (!Acts.cond(k, c)) return false;
            }
            return true;
        }
    }

    private static final List<Act> ALL = new ArrayList<>();
    private static final Map<String, Act> BY = new HashMap<>();

    static Act byId(String id) {
        return BY.get(id);
    }

    static int count() {
        return ALL.size();
    }

    static List<Act> all() {
        return ALL;
    }

    /** Duty bots (fighting, following orders) only get the behaviours that don't move them. */
    static boolean allowed(Act a, Mind.Ctx c) {
        return !c.duty || !a.moves;
    }

    /** Best fit for this moment, with some noise so the same bot isn't predictable. */
    static Act pick(Mind.Ctx c, Mind.M m) {
        List<Act> top = new ArrayList<>();
        List<Double> sc = new ArrayList<>();
        Map<String, Long> cool = m.cool();
        for (Act a : ALL) {
            if (a.react) continue;
            Long until = cool.get(a.id);
            if (until != null && until > Mind.ticks) continue;
            if (!allowed(a, c) || !a.ok(c)) continue;
            double s = score(a, c, m) + FfaLife.R.nextDouble() * 0.3;
            if (s < 0.45) continue;
            top.add(a);
            sc.add(s);
        }
        if (top.isEmpty()) return null;
        // pick among the three best, weighted
        Act best = null;
        double total = 0;
        List<Integer> order = new ArrayList<>();
        for (int i = 0; i < top.size(); i++) order.add(i);
        order.sort((x, y) -> Double.compare(sc.get(y), sc.get(x)));
        int n = Math.min(3, order.size());
        for (int i = 0; i < n; i++) total += sc.get(order.get(i));
        double r = FfaLife.R.nextDouble() * total;
        for (int i = 0; i < n; i++) {
            r -= sc.get(order.get(i));
            if (r <= 0) {
                best = top.get(order.get(i));
                break;
            }
        }
        return best == null ? top.get(order.get(0)) : best;
    }

    /** Candidates for the AI model to choose from. */
    static List<Act> options(Mind.Ctx c, Mind.M m, int max) {
        List<Act> out = new ArrayList<>();
        for (Act a : ALL) {
            if (a.react || !allowed(a, c) || !a.ok(c)) continue;
            Long until = m.cool().get(a.id);
            if (until != null && until > Mind.ticks) continue;
            out.add(a);
        }
        out.sort((x, y) -> Double.compare(score(y, c, m), score(x, c, m)));
        return out.size() > max ? new ArrayList<>(out.subList(0, max)) : out;
    }

    static double score(Act a, Mind.Ctx c, Mind.M m) {
        double s = a.base;
        for (String t : a.terms) {
            boolean neg = t.startsWith("-");
            String u = neg ? t.substring(1) : t;
            int star = u.indexOf('*');
            String name = star < 0 ? u : u.substring(0, star);
            double w = star < 0 ? 1 : Double.parseDouble(u.substring(star + 1));
            double v = var(name, c, m);
            s += (neg ? -1 : 1) * v * w;
        }
        return s;
    }

    static double var(String n, Mind.Ctx c, Mind.M m) {
        return switch (n) {
            case "brave" -> m.brave;
            case "social" -> m.social;
            case "greed" -> m.greed;
            case "aggro" -> m.aggro;
            case "curious" -> m.curious;
            case "loyal" -> m.loyal;
            case "humor" -> m.humor;
            case "chatty" -> m.chatty;
            case "lazy" -> m.lazy;
            case "schemer" -> m.schemer;
            case "energy" -> m.energy;
            case "food" -> m.food;
            case "company" -> m.company;
            case "fun" -> m.fun;
            case "safety" -> m.safety;
            case "mood" -> m.mood;
            case "tired" -> 1 - m.energy;
            case "hunger" -> 1 - m.food;
            case "lonely" -> 1 - m.company;
            case "bored" -> 1 - m.fun;
            case "fear" -> 1 - m.safety;
            case "pain" -> 1 - c.me.method_6032() / Math.max(1f, c.me.method_6063());
            case "aff" -> c.aff / 100.0;
            default -> 0;
        };
    }

    // ------------------------------------------------------------------ conditions

    static boolean cond(String k, Mind.Ctx c) {
        if (k.isEmpty()) return true;
        if (k.startsWith("!")) return !cond(k.substring(1), c);
        int gt = k.indexOf('>');
        int lt = k.indexOf('<');
        if (gt > 0) return var(k.substring(0, gt), c, c.m) > Double.parseDouble(k.substring(gt + 1));
        if (lt > 0) return var(k.substring(0, lt), c, c.m) < Double.parseDouble(k.substring(lt + 1));
        if (k.startsWith("ev:")) {
            String t = k.substring(3);
            for (Mind.Ev e : c.m.events()) {
                if (e.type.equals(t) && Mind.ticks - e.at < 600) return true;
            }
            return false;
        }
        if (k.startsWith("held:")) return c.held.contains(k.substring(5));
        Mind.M m = c.m;
        return switch (k) {
            case "react" -> true;
            case "player" -> c.pl != null;
            case "near" -> c.pl != null && c.plDist < 12;
            case "close" -> c.pl != null && c.plDist < 5;
            case "crowd" -> c.pl != null && c.plDist < 1.6;
            case "far" -> c.pl != null && c.plDist >= 12;
            case "looked" -> c.looked;
            case "stare" -> c.looked && m.lookedSince > 0 && Mind.ticks - m.lookedSince > 50;
            case "crouch" -> c.crouching;
            case "psprint" -> c.plSprint;
            case "pmove" -> c.plSpeed > 0.15;
            case "pstill" -> c.pl != null && c.plSpeed < 0.03;
            case "pjump" -> c.pl != null && c.plAir;
            case "pfall" -> c.pl != null && c.plFall > 3;
            case "phurt" -> c.pl != null && c.plHurt;
            case "weak" -> c.pl != null && c.armor.isEmpty();
            case "holding" -> !c.held.isEmpty();
            case "rich" -> c.armor.contains("netherite") || c.held.contains("netherite") || c.held.contains("mace");
            case "armed" -> c.held.contains("sword") || c.held.contains("axe") || c.held.contains("mace") || c.held.contains("bow");
            case "food_held" -> c.held.contains("bread") || c.held.contains("apple") || c.held.contains("steak") || c.held.contains("beef")
                || c.held.contains("pork") || c.held.contains("carrot") || c.held.contains("potato") || c.held.contains("chicken");
            case "friend" -> c.pl != null && c.aff > 25;
            case "enemy" -> c.pl != null && c.aff < -25;
            case "grudge" -> c.pl != null && c.aff < -10 && c.aff > -45;
            case "stranger" -> c.pl != null && Math.abs(c.aff) < 8;
            case "king" -> c.king;
            case "rivalking" -> c.rivalKing;
            case "titled" -> c.plTitle != null;
            case "greeted" -> c.pl != null && Mind.ticks - m.greeted().getOrDefault(c.pl.method_7334().name(), -100000L) < 6000;
            case "night" -> c.night;
            case "day" -> !c.night;
            case "dawn" -> c.time > 23000 || c.time < 1500;
            case "dusk" -> c.time > 11500 && c.time < 13000;
            case "rain" -> c.rain;
            case "hurt" -> c.hurt;
            case "low" -> c.low;
            case "hungry" -> m.food < 0.35;
            case "tired" -> m.energy < 0.3;
            case "lonely" -> m.company < 0.3;
            case "bored" -> m.fun < 0.3;
            case "scared" -> m.safety < 0.45;
            case "happy" -> m.mood > 0.3;
            case "sad" -> m.mood < -0.3;
            case "mob" -> c.mob != null;
            case "mobclose" -> c.mob != null && c.mob.method_5858(c.me) < 16;
            case "item" -> c.item != null;
            case "bot2" -> c.bot2 != null;
            case "bot2close" -> c.bot2 != null && c.bot2Dist < 5;
            case "alone" -> c.pl == null && c.bot2 == null;
            case "group" -> c.players + c.bots >= 3;
            case "water" -> c.water;
            case "fire" -> c.fire;
            case "duty" -> c.duty;
            case "cave" -> c.cave;
            case "ground" -> c.me.method_24828();
            case "tg" -> m.target != null && c.s.method_3760().method_14566(m.target) != null;
            case "spot" -> m.spot != null;
            case "goal" -> !m.goal.isEmpty();
            default -> false;
        };
    }

    // ------------------------------------------------------------------ the catalogue

    private static final String[] MACROS = {
        "nod=pitch:25,wait:4,pitch:-5,wait:4,pitch:25,wait:4,pitch:0",
        "shake=yaw:-25,wait:4,yaw:50,wait:4,yaw:-50,wait:4,yaw:25",
        "spin=yaw:90,wait:3,yaw:90,wait:3,yaw:90,wait:3,yaw:90",
        "laugh=crouch:2,say:laugh",
        "think=pitch:-25,wait:25,pitch:0",
        "shrug=pitch:-10,wait:4,pitch:10,wait:4,pitch:0",
        "lookdown=pitch:60",
        "bowdown=pitch:50,crouch:1,wait:25,pitch:0",
        "scan=look:rand,wait:15,look:rand,wait:15,look:rand,wait:15",
    };

    private static final String CATALOGUE = """
        # ---------------------------------------------------------------- alone / idle
        look_around|1|20||0.35 curious*0.3|scan
        stretch|1|90||0.2 bored*0.3 tired*0.2|jump:1,wait:8,pitch:-50,wait:25,pitch:0
        fidget_crouch|1|45||0.2 bored*0.25|crouch:2,wait:20,crouch:1
        wander|1|25|!player|0.35 curious*0.3 -lazy*0.2|walk:rand:8,scan
        wander_far|1|90||0.2 curious*0.4 bored*0.3 -lazy*0.3|walk:rand:24,look:rand,wait:30
        go_home|1|150||0.15 tired*0.3 loyal*0.2|walk:home,scan
        stargaze|1|150|night|0.25 curious*0.25 lazy*0.2|look:sky,wait:90,look:clear
        rain_look_up|1|150|rain|0.3 curious*0.2|look:sky,wait:40,say:rain,look:clear
        rain_shelter|1|240|rain|0.2 lazy*0.3 -brave*0.1|walk:rand:10,crouch:1,wait:60
        dawn_stretch|1|900|dawn|0.45|look:sky,jump:2,say:morning
        dusk_watch|1|900|dusk|0.35 curious*0.2|look:sky,wait:40,say:night
        night_torch|1|300|night !cave|0.3 fear*0.3 -brave*0.2|lookdown,swing:1,place:torch,pitch:0,say:night
        cave_torch|1|120|cave|0.4 fear*0.3|lookdown,swing:1,place:torch,pitch:0
        cave_nerves|1|200|cave|0.3 fear*0.4|scan,say:dread
        dig_a_bit|1|90|!player|0.25 greed*0.3 bored*0.2|mine,mine,say:dig
        work_mine|1|150||0.2 -lazy*0.3 greed*0.25|walk:rand:6,mine,wait:10,mine,mine,say:work
        lookout_pillar|1|420||0.12 curious*0.3 fear*0.2|pillar:3,scan,scan,pdown
        high_ground|1|300||0.15 curious*0.2 fear*0.2|walk:high,scan,wait:30
        hum_bored|1|90|bored|0.3 humor*0.2|fx:note,say:bored,look:rand
        sit_rest|1|180|tired|0.3 tired*0.6|crouch:1,sneak:120,energy:+0.3,say:sleepy
        nap_night|1|600|tired night|0.45 tired*0.5|walk:home,sneak:220,energy:+0.6
        snack|2|120|hungry|0.45 hunger*0.8|say:hungry,eat
        patch_up|2|60|hurt !mobclose|0.35 pain*0.9|eat,say:relief
        seek_company|1|120|lonely bot2 !bot2close|0.35 lonely*0.5 social*0.2|walk:bot2:3,look:bot2,say:lonely
        dance_alone|1|200|happy|0.2 humor*0.3 mood*0.2|spin,jump:2,crouch:3,fx:note
        spin_bored|1|150|bored|0.15 humor*0.35|spin,spin
        kick_dirt|1|60||0.15 bored*0.25|lookdown,swing:2,wait:10,pitch:0
        check_inventory|1|90||0.15 greed*0.25|lookdown,sneak:25,pitch:0
        pace|1|120||0.12 fear*0.3 bored*0.15|walk:rand:4,walk:rand:4,walk:rand:4
        sprint_burst|1|200||0.12 bored*0.25 -lazy*0.2|sprint:on,walk:rand:16,sprint:off
        swim_up|3|5|water|0.9|jump:3,say:water,walk:rand:8
        on_fire|5|8|fire|1.2|say:lava,sprint:on,walk:rand:10,jump:2,sprint:off
        eye_item|1|40|item|0.3 curious*0.3 greed*0.2|look:item,wait:20,say:curious_item
        grab_item|1|60|item|0.35 greed*0.45|walk:item,crouch:1,scan
        watch_mob|2|30|mob !mobclose|0.4 fear*0.3|look:mob,wait:20,say:mob
        fight_mob|3|25|mob mobclose|0.4 brave*0.4 aggro*0.3|look:mob,hitmob,wait:10,hitmob,wait:10,hitmob,say:mob
        flee_mob|3|30|mob mobclose|0.3 fear*0.5 -brave*0.4|say:scared,sprint:on,walk:away:mob:10,sprint:off
        hunt_mob|2|90|mob night|0.2 brave*0.4 aggro*0.2|walk:mob:2,hitmob,wait:10,hitmob,wait:10,hitmob
        night_dread|1|300|night|0.2 fear*0.3 -brave*0.2|scan,say:dread
        whistle_wait|1|120|alone|0.2 lazy*0.2|fx:note,wait:40,look:rand
        mutter_lore|1|240|alone|0.12 chatty*0.25|say:lore
        practice_swings|1|150|!player|0.2 brave*0.2 aggro*0.25|swing:6,jump:1,swing:4
        guard_post|1|200||0.2 loyal*0.4|walk:home,look:rand,wait:40,look:rand,wait:40,say:guard
        patrol_home|1|240||0.15 loyal*0.3 brave*0.1|walk:rand:12,scan,walk:home,scan
        corner_peek|1|120|scared|0.25 fear*0.4|sneak:30,look:rand,wait:20,look:rand
        cheer_self|1|200|happy|0.2 mood*0.3|jump:2,fx:happy,say:cheer
        slump|1|200|sad|0.3 mood*-0.3|lookdown,sneak:80,pitch:0
        rage_punch|1|240|sad aggro>0.55|0.25|lookdown,swing:5,say:rage,pitch:0
        scout|1|400||0.12 curious*0.4 brave*0.2|sprint:on,walk:rand:30,sprint:off,pillar:2,scan,pdown,walk:home
        lookout_night|1|400|night brave>0.6|0.2|walk:high,scan,scan,say:guard
        stash_check|1|300||0.12 greed*0.3|walk:home,crouch:1,lookdown,wait:30,pitch:0
        rest_home|1|400|tired|0.25 tired*0.4|walk:home,sneak:140,energy:+0.4
        shadow_box|1|300|!player|0.1 aggro*0.4|look:rand,swing:3,jump:1,swing:3,yaw:180,swing:2
        sky_point|1|400|day|0.1 curious*0.3|look:sky,wait:20,look:rand,wait:20,look:clear
        sneak_walk|1|200||0.1 schemer*0.4|sneak:on,walk:rand:8,sneak:off
        goal_work|1|120|goal|0.3 -lazy*0.2|walk:rand:10,mine,scan,say:work
        # ---------------------------------------------------------------- with a player
        wave_hi|2|60|near !greeted|0.6 social*0.4|look:pl,swing:2,say:greet,greet
        crouch_back|2|12|near crouch|0.9 social*0.2|look:pl,crouch:3
        jump_back|2|20|near pjump|0.5 humor*0.3 social*0.2|look:pl,jump:1
        stare_back|2|25|stare|0.9|look:pl,wait:20,say:stared_at
        stare_nod|2|30|looked close !stare|0.6|look:pl,nod
        nod_friend|1|40|friend near|0.4|look:pl,nod
        greet_friend|2|300|friend near !greeted|0.85|look:pl,jump:1,say:greet_friend,greet,fx:heart
        greet_enemy|2|300|enemy near !greeted|0.75|look:pl,sneak:12,say:greet_enemy,greet
        bow_king|3|300|king near !greeted|1.1|look:pl,bowdown,say:greet_king,greet
        glare_rival_king|3|300|rivalking near !greeted|1.0|look:pl,say:greet_rival_king,greet,sneak:20
        introduce|2|600|stranger near !greeted|0.5 social*0.3 chatty*0.2|look:pl,swing:1,say:name,greet
        approach|1|120|player !near|0.3 social*0.4 lonely*0.3|walk:pl:3,look:pl
        approach_friend|1|90|friend !near|0.5|walk:pl:3,look:pl,say:greet_friend
        keep_distance|1|60|enemy close|0.4 -brave*0.3|walk:away:pl:6,look:pl,say:suspicious
        personal_space|1|40|crowd|0.65|look:pl,walk:away:pl:3,shrug
        tag_along|1|200|player pmove|0.2 curious*0.3 lonely*0.3|follow:200
        walk_with_friend|1|300|friend pmove|0.35 loyal*0.3|follow:300,say:bot_chat
        run_with|1|200|psprint near|0.25 humor*0.2 loyal*0.2|sprint:on,follow:120,sprint:off
        ask_food|1|300|near hungry|0.4 hunger*0.5|look:pl,say:ask_food
        offer_food|1|400|near !enemy|0.12 social*0.3 loyal*0.2 -greed*0.3|look:pl,say:offer_food,give:minecraft:bread 2,aff:+3
        gift_friend|1|600|friend close|0.2 social*0.3|look:pl,say:gift_give,give:minecraft:apple 1,fx:heart,aff:+3
        feed_hurt_player|2|300|phurt close !enemy|0.35 social*0.3 loyal*0.2|look:pl,say:help_yes,give:minecraft:cooked_beef 2,aff:+4
        gossip|1|200|near|0.25 chatty*0.4 schemer*0.2|look:pl,say:gossip
        tell_lore|1|300|near|0.15 chatty*0.3|look:pl,say:lore
        joke|1|200|near|0.15 humor*0.5|look:pl,say:joke,wait:40,crouch:2
        recruit|1|600|near stranger|0.15 loyal*0.3 social*0.2|look:pl,say:recruit
        challenge|1|600|near|0.08 aggro*0.4 brave*0.3|look:pl,say:challenge,swing:2
        mock_gear|1|600|near weak|0.12 humor*0.3 aggro*0.2|look:pl,say:mock_gear,laugh
        awe_gear|1|600|near rich|0.3 greed*0.3|look:pl,say:awe_gear,nod
        eye_held|1|300|near holding|0.1 curious*0.3|look:pl,pitch:20,wait:15,pitch:0,say:curious_item
        eye_sword|1|300|near armed|0.15 fear*0.3 curious*0.1|look:pl,pitch:20,wait:15,pitch:0,say:curious_item
        eye_food|1|300|near food_held hungry|0.4|look:pl,say:ask_food
        trade|1|600|near|0.12 greed*0.4|look:pl,say:trade
        whisper_secret|1|900|friend close|0.15 schemer*0.4|look:pl,sneak:25,say:secret
        lie|1|900|near|0.08 schemer*0.4|look:pl,say:lie
        betray_hint|1|1200|near|0.05 schemer*0.45|look:pl,say:betray_hint
        invite|1|600|friend near|0.15 social*0.3|look:pl,say:invite
        directions|1|600|near stranger|0.1 social*0.2|look:pl,say:directions,look:home,wait:20,look:pl
        ask_help|1|600|near scared|0.2 fear*0.3|look:pl,say:ask_help
        warn_night|1|600|near night|0.2 social*0.2|look:pl,say:night
        talk_rain|1|600|near rain|0.2 chatty*0.2|look:pl,say:rain
        greet_morning|1|900|near dawn|0.3|look:pl,say:morning
        complain_bored|1|300|near bored|0.2 chatty*0.3|look:pl,say:bored
        lonely_relief|1|600|near lonely|0.4 lonely*0.5|look:pl,jump:1,say:relief
        yawn_at|1|600|near tired|0.2|look:pl,say:sleepy,sneak:20
        dance_with|1|300|friend near happy|0.2 humor*0.3|look:pl,crouch:4,jump:2,say:dance
        circle|1|300|close|0.08 humor*0.3 curious*0.2|walk:orbit:3,walk:orbit:3,walk:orbit:3,look:pl
        sneak_behind|1|600|near !friend|0.06 schemer*0.4|sneak:on,walk:behind:2,sneak:off,look:pl,say:suspicious
        watch_work|1|200|near ev:break|0.25 curious*0.3|look:pl,wait:40,say:work
        spar_invite|1|900|friend close|0.1 brave*0.3 aggro*0.2|say:challenge,swing:3,jump:1
        point_out|1|500|near|0.08 curious*0.3|look:pl,say:directions,look:rand,wait:20,look:pl
        hug|1|900|friend close|0.12 social*0.3 mood*0.2|walk:pl:1,crouch:2,fx:heart
        warn_mob|2|60|near mob|0.35 social*0.3|look:mob,say:mob,look:pl
        guard_friend_mob|3|60|friend mob|0.3 loyal*0.4 brave*0.2|walk:mob:2,hitmob,wait:10,hitmob,say:guard
        laugh_fall|2|60|pfall near|0.3 humor*0.5|look:pl,say:laugh_fall,laugh
        worry_hurt|2|200|phurt near|0.35 social*0.3|look:pl,say:ask_help
        argue|1|400|enemy near|0.15 aggro*0.4|look:pl,say:argue,swing:1
        make_up|1|900|grudge near|0.1 loyal*0.3 social*0.2|look:pl,say:make_up,aff:+8
        escort_king|2|400|king|0.35 loyal*0.4|say:guard,follow:400
        guard_king|2|300|king near|0.3 loyal*0.4|walk:pl:3,scan,say:guard
        refuse_rival|2|400|rivalking near|0.25 -brave*0.2|look:pl,say:refuse,walk:away:pl:8
        taunt_rival|2|400|rivalking near|0.2 aggro*0.4|look:pl,say:taunt,swing:2
        show_off|1|300|near|0.08 humor*0.2 aggro*0.2|look:pl,jump:1,spin,swing:3,say:taunt
        copy_gaze|1|60|near pstill|0.15 curious*0.35|look:gaze,wait:30,look:pl
        shadow_steps|1|200|near crouch !friend|0.15 humor*0.3|sneak:40,look:pl
        news|1|300|near|0.15 chatty*0.4|look:pl,say:gossip
        cheer_with|1|300|near happy|0.15 social*0.2|look:pl,say:cheer,jump:1
        cold_shoulder|1|300|grudge near|0.25 -social*0.2|yaw:180,wait:40,say:suspicious
        sus_stranger|1|300|stranger close|0.15 fear*0.3 schemer*0.2|look:pl,wait:30,say:suspicious
        bodyguard_friend|1|400|friend phurt|0.3 loyal*0.4|walk:pl:2,scan,say:guard
        compliment|1|600|friend near|0.12 social*0.3|look:pl,say:awe_gear
        idle_chat|1|150|near|0.2 chatty*0.4 lonely*0.2|look:pl,say:generic
        agree_nod|1|120|near ev:chat|0.25|look:pl,nod
        thinking_pose|1|120|near ev:voice|0.25|look:pl,think
        wait_for|1|200|friend !pmove|0.2 loyal*0.2|look:pl,wait:60,look:rand,wait:20,look:pl
        # ---------------------------------------------------------------- with another bot
        chat_bot|1|120|bot2|0.3 social*0.3 chatty*0.2|walk:bot2:3,look:bot2,b2look,say:bot_chat@bot2,wait:40,b2say:bot_reply
        argue_bot|1|300|bot2|0.12 aggro*0.35|look:bot2,b2look,say:argue@bot2,wait:30,b2say:argue,swing:1
        make_up_bot|1|600|bot2 happy|0.1 social*0.3|look:bot2,say:make_up@bot2,b2say:forgive,b2crouch
        spar_bot|1|600|bot2 bot2close|0.1 brave*0.3 aggro*0.2|look:bot2,b2look,swing:3,b2swing,jump:1,laugh
        gossip_bot|1|300|bot2|0.2 chatty*0.3 schemer*0.2|walk:bot2:2,look:bot2,b2look,sneak:20,say:gossip@bot2,b2say:bot_reply
        joke_bot|1|300|bot2|0.15 humor*0.4|look:bot2,b2look,say:joke@bot2,wait:30,b2say:laugh,b2crouch
        follow_bot|1|300|bot2 lonely|0.25 lonely*0.4|follow:bot2:200
        race_bot|1|900|bot2|0.06 humor*0.3 -lazy*0.2|say:challenge@bot2,sprint:on,walk:rand:20,sprint:off,laugh
        huddle|1|300|group bot2|0.2 social*0.3|walk:bot2:2,look:bot2,crouch:2
        greet_bot|1|600|bot2|0.25 social*0.3|look:bot2,swing:1,b2look,say:greet@bot2,b2swing
        nod_bot|1|90|bot2close|0.2|look:bot2,nod,b2look
        trade_bot|1|600|bot2|0.1 greed*0.4|look:bot2,b2look,say:trade@bot2,wait:30,b2say:refuse
        share_food_bot|1|600|bot2close hunger<0.5|0.08 social*0.3 -greed*0.3|look:bot2,say:offer_food@bot2,give:minecraft:bread 1@bot2,b2say:thanks
        guard_with_bot|1|400|bot2|0.15 loyal*0.3|walk:bot2:2,scan,say:guard
        lore_bot|1|400|bot2|0.1 chatty*0.3|look:bot2,b2look,say:lore@bot2,b2say:agree
        complain_bot|1|300|bot2 bored|0.15 chatty*0.3|look:bot2,b2look,say:bored@bot2,b2say:agree
        dread_bot|1|400|bot2 night|0.15 fear*0.3|look:bot2,b2look,say:dread@bot2,b2say:scared
        cheer_bot|1|300|bot2 happy|0.15 social*0.3|look:bot2,b2look,say:cheer@bot2,b2say:laugh,jump:1,b2jump
        mock_bot|1|600|bot2|0.06 aggro*0.3 humor*0.2|look:bot2,b2look,say:taunt@bot2,b2say:insulted
        secret_bot|1|900|bot2close|0.08 schemer*0.4|look:bot2,sneak:20,say:secret@bot2,b2say:suspicious
        scheme_bot|1|1200|bot2close|0.05 schemer*0.45|look:bot2,sneak:20,say:betray_hint@bot2
        watch_bot|1|60|bot2|0.15 curious*0.2|look:bot2,wait:40
        crouch_bot|1|90|bot2close|0.12 humor*0.3|look:bot2,crouch:3,b2look,b2crouch
        dance_bot|1|600|bot2close happy|0.1 humor*0.4|look:bot2,spin,b2jump,jump:2,b2crouch,say:dance@bot2
        ask_bot_help|1|600|bot2 scared|0.15 fear*0.3|look:bot2,say:ask_help@bot2,b2say:help_yes
        recruit_bot|1|900|bot2|0.06 loyal*0.3|look:bot2,say:recruit@bot2,b2say:refuse
        bot_news|1|300|bot2|0.12 chatty*0.3|look:bot2,b2look,say:gossip@bot2,b2say:bot_reply
        bot_lonely|1|400|bot2 lonely|0.3|walk:bot2:2,look:bot2,say:lonely@bot2,b2say:bot_reply
        bot_sleepy|1|600|bot2 tired|0.15|look:bot2,say:sleepy@bot2,b2say:agree,sneak:40
        bot_hungry|1|600|bot2 hungry|0.15|look:bot2,say:hungry@bot2,b2say:offer_food
        bot_rain|1|900|bot2 rain|0.12|look:bot2,say:rain@bot2,b2say:agree
        bot_morning|1|900|bot2 dawn|0.2|look:bot2,say:morning@bot2,b2say:greet
        # ---------------------------------------------------------------- more everyday life
        sunset_sit|1|900|dusk|0.25 lazy*0.3 curious*0.1|look:sky,sneak:80,look:clear
        rain_dance|1|900|rain happy|0.1 humor*0.4|spin,jump:3,fx:note
        nervous_glance|1|60|scared player|0.3 fear*0.4|look:pl,wait:10,look:rand,wait:10,look:pl
        lean_wait|1|150|near pstill|0.15 lazy*0.3|look:pl,sneak:40,look:rand
        hungry_sniff|1|200|hungry item|0.3 hunger*0.4|walk:item,crouch:1,eat
        bored_dig|1|200|bored !player|0.2 bored*0.3|mine,mine,mine,fx:note
        friend_wave_far|1|120|friend far|0.4 social*0.3|look:pl,swing:3,jump:1
        enemy_watch_far|1|120|enemy far|0.35 fear*0.3|look:pl,wait:40,say:suspicious
        king_salute_far|2|300|king far|0.4 loyal*0.3|look:pl,swing:1,bowdown
        idle_hum_player|1|200|near happy|0.15 humor*0.3|look:pl,fx:note,say:dance
        sleepy_yawn|1|300|tired|0.25 tired*0.4|pitch:-30,wait:20,pitch:0,say:sleepy
        brag_kills|1|900|near ev:death|0.15 aggro*0.4|look:pl,say:victory
        storm_dread|1|600|rain night|0.25 fear*0.3|look:sky,say:dread,look:clear
        lost_look|1|300|!player !bot2|0.15 curious*0.2 fear*0.2|scan,walk:high,scan
        guard_door_home|1|400|night loyal>0.6|0.2|walk:home,look:rand,sneak:40,look:rand
        mirror_sprint|1|60|psprint close|0.3 humor*0.3|sprint:on,follow:60,sprint:off
                # ---------------------------------------------------------------- plans and orders (started by Plans / the king)
        plan_go|4|0|react|1|walk:home,scan
        plan_travel|4|0|react|1|sprint:on,walk:home,sprint:off
        plan_mine|3|0|react|1|mine,mine,look:rand,mine,mine,wait:10
        plan_guard|3|0|react|1|scan,wait:30,look:rand,wait:30,say:guard
        plan_serve|4|0|react tg|1|follow:tg:200
        help_king_dig|4|0|react tg|1|walk:tg:3,look:tg,nod,mine,mine,mine,say:work
        join_king_fight|8|0|react tg|1|say:fight_back,attack:tg,wait:160,calm
        bow_order|6|0|react tg|1|look:tg,bowdown,say:greet_king
        jump_order|6|0|react tg|1|look:tg,jump:3
        salute_order|6|0|react tg|1|look:tg,swing:1,pitch:-10,wait:20,pitch:0
        # ---------------------------------------------------------------- reactions (events only)
        warn_hitter|7|0|react tg|1|look:tg,say:warn_hit,swing:1,walk:away:tg:3
        fight_back|8|0|react tg|1|look:tg,say:fight_back,attack:tg,wait:120,calm
        hurt_by_friend|7|0|react tg|1|look:tg,say:hurt,shake
        flee_hurt|9|0|react|1|say:flee,sprint:on,walk:away:tg:16,sprint:off,eat
        last_stand|9|0|react tg|1|say:rage,attack:tg,wait:160,calm
        defend_friend|6|0|react tg|1|look:tg,say:revenge,attack:tg,wait:100,calm
        shout_friend_hit|6|0|react tg|1|look:tg,say:warn_hit
        teabag|6|0|react|1|crouch:6,say:victory,jump:1
        victory_cheer|6|0|react|1|jump:2,say:victory,fx:happy
        grieve|8|0|react spot|1|walk:spot,look:spot,sneak:60,say:mourn_player,lookdown,wait:40,pitch:0
        revenge|8|0|react tg|1|say:revenge,attack:tg,wait:200,calm
        laugh_at_fall|4|0|react spot|1|look:spot,say:laugh_fall,crouch:2
        witness_death|4|0|react spot|1|look:spot,wait:20,say:death_witness
        shrug_explosion|7|0|react spot|1|look:spot,say:explosion,shake
        flinch_explosion|7|0|react spot|1|jump:1,sneak:10,look:spot,say:explosion,walk:away:spot:8
        flee_tnt|9|0|react spot|1|look:spot,say:tnt,sprint:on,walk:away:spot:14,sprint:off,wait:40,look:spot
        awe_orbital|8|0|react spot|1|look:spot,say:orbital,walk:away:spot:10
        confront_griefer|3|0|react tg|1|walk:tg:3,look:tg,say:suspicious,swing:1
        suspicious_watch|3|0|react tg|1|look:tg,wait:60,say:suspicious
        welcome_back|3|0|react tg|1|look:tg,jump:2,say:greet_friend
        cheer_war|3|0|react|1|jump:2,say:cheer
        dread_war|3|0|react|1|look:sky,say:dread,look:clear
        heard_insult|5|0|react tg|1|look:tg,shake,sneak:10
        heard_compliment|5|0|react tg|1|look:tg,nod,fx:heart
        heard_greeting|5|0|react tg|1|look:tg,swing:1
        heard_thanks|5|0|react tg|1|look:tg,nod
        heard_question|5|0|react tg|1|look:tg,think
        heard_sorry|5|0|react tg|1|look:tg,wait:10,nod
        heard_threat|5|0|react tg|1|look:tg,sneak:6,walk:away:tg:3
        heard_joke|5|0|react tg|1|look:tg,crouch:3
        heard_name|5|0|react tg|1|look:tg,pitch:-10,wait:6,pitch:0
        heard_order|5|0|react tg|1|look:tg,nod
        startled|6|0|react tg|1|jump:1,look:tg,wait:10
        gift_thanks|5|0|react tg|1|look:tg,say:thanks_given,fx:heart,aff:+10
        mob_ambush|6|0|react|1|say:mob,look:mob,hitmob,wait:10,hitmob
        low_panic|7|0|react|1|say:low,sprint:on,walk:away:tg:10,sprint:off,eat
        friend_died_far|4|0|react|1|lookdown,wait:30,pitch:0,say:mourn_player
        enemy_died|4|0|react|1|say:cheer,jump:1
        """;

    static {
        Map<String, String> macros = new HashMap<>();
        for (String m : MACROS) {
            int e = m.indexOf('=');
            macros.put(m.substring(0, e), m.substring(e + 1));
        }
        for (String raw : CATALOGUE.split("\n")) {
            String line = raw.trim();
            if (line.isEmpty() || line.startsWith("#")) continue;
            String[] f = line.split("\\|", -1);
            if (f.length < 6) continue;
            Act a = new Act();
            a.id = f[0].trim();
            a.prio = Integer.parseInt(f[1].trim());
            a.cool = Integer.parseInt(f[2].trim());
            a.conds = f[3].trim().isEmpty() ? new String[0] : f[3].trim().split("\\s+");
            String[] sc = f[4].trim().split("\\s+");
            a.base = Double.parseDouble(sc[0]);
            List<String> terms = new ArrayList<>();
            for (int i = 1; i < sc.length; i++) {
                // "mood*-0.3" style
                String t = sc[i];
                if (t.contains("*-")) t = "-" + t.replace("*-", "*");
                terms.add(t);
            }
            a.terms = terms.toArray(new String[0]);
            List<String> steps = new ArrayList<>();
            for (String s : f[5].trim().split(",")) expand(s.trim(), macros, steps);
            a.steps = steps;
            for (String k : a.conds) {
                if (k.equals("react")) a.react = true;
            }
            for (String s : steps) {
                if (s.startsWith("walk") || s.startsWith("follow") || s.startsWith("attack") || s.startsWith("pillar") || s.startsWith("pup")
                    || s.startsWith("mine") || s.startsWith("sprint:on") || s.startsWith("hitmob")) {
                    a.moves = true;
                }
                if (s.startsWith("say") || s.startsWith("b2say")) a.social = true;
            }
            a.fun = a.social ? 0.08 : 0.04;
            if (a.react) a.moves = a.moves && !a.id.startsWith("heard_");
            ALL.add(a);
            BY.put(a.id, a);
        }
    }

    private static void expand(String s, Map<String, String> macros, List<String> out) {
        if (s.isEmpty()) return;
        String mac = macros.get(s);
        if (mac != null) {
            for (String t : mac.split(",")) expand(t.trim(), macros, out);
            return;
        }
        int colon = s.indexOf(':');
        String head = colon < 0 ? s : s.substring(0, colon);
        String arg = colon < 0 ? "" : s.substring(colon + 1);
        switch (head) {
            case "jump" -> {
                int n = Integer.parseInt(arg);
                for (int i = 0; i < n; i++) {
                    out.add("jump");
                    out.add("wait:9");
                }
            }
            case "swing" -> {
                int n = Integer.parseInt(arg);
                for (int i = 0; i < n; i++) {
                    out.add("swing");
                    out.add("wait:5");
                }
            }
            case "crouch" -> {
                int n = Integer.parseInt(arg);
                for (int i = 0; i < n; i++) {
                    out.add("sneak:on");
                    out.add("wait:3");
                    out.add("sneak:off");
                    out.add("wait:3");
                }
            }
            case "sneak" -> {
                if (arg.equals("on") || arg.equals("off")) {
                    out.add(s);
                } else {
                    out.add("sneak:on");
                    out.add("wait:" + arg);
                    out.add("sneak:off");
                }
            }
            case "pillar" -> {
                int n = Integer.parseInt(arg);
                for (int i = 0; i < n; i++) {
                    out.add("pup");
                    out.add("wait:6");
                    out.add("pset");
                    out.add("wait:4");
                }
            }
            default -> out.add(s);
        }
    }

    static String describe(Act a) {
        return a.id.replace('_', ' ').toLowerCase(Locale.ROOT);
    }
}
