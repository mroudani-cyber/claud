package dev.unstablesmp;

import dev.unstablefarlands.characters.StoryCharacter;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import net.minecraft.class_124;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * A pro hunting a player, done the way it happens on the real server: somebody has a reason (a bounty, revenge,
 * a war between kingdoms), the hunter sets out from far away with his own people, scouts spot them coming, and
 * only when they actually reach you does the fight start. A king never rides out alone: if a king comes for you
 * it is a royal hunt with his guard, and only when you gave him a reason (you rule a rival kingdom).
 */
final class Hunts {
    static final class H {
        final FfaLife.Enc enc;
        final String hunter;
        final List<String> crew = new ArrayList<>();
        final String target;
        final String say;
        final String why;
        final long born;
        boolean engaged;
        long nextWalk;

        H(FfaLife.Enc enc, String hunter, String target, String say, String why, long born) {
            this.enc = enc;
            this.hunter = hunter;
            this.target = target;
            this.say = say;
            this.why = why;
            this.born = born;
        }
    }

    private static final List<H> LIST = new ArrayList<>();
    private static long ticks;

    private Hunts() {
    }

    static boolean busy(String player) {
        for (H h : LIST) if (h.target.equals(player)) return true;
        return false;
    }

    /** The ruler a pro leads, or null when he is not a king. */
    static String realm(String ign) {
        for (String[] r : FfaLife.RULERS) if (r[1].equalsIgnoreCase(ign)) return r[0];
        return null;
    }

    static String key(String realm) {
        for (String[] k : FfaLife.KINGDOMS) if (k[0].equals(realm)) return k[1];
        return "";
    }

    /** Starts a hunt on p. Returns false when nobody has a reason or no place out of sight was found. */
    static boolean begin(MinecraftServer s, class_3218 w, class_3222 p, FfaLife.Enc enc, List<StoryCharacter> pros) {
        String target = p.method_7334().name();
        if (busy(target)) return false;
        String myKingdom = Roles.kingdom(p);
        String myTitle = Roles.title(p);
        StoryCharacter pick = null;
        String royal = null;
        // nobody hunts his own side: your kingdom, or the side of the character you play
        String mySide = myKingdom != null ? myKingdom : "";
        try {
            StoryCharacter mine = Kits.plays(p.method_5667());
            if (mySide.isEmpty() && mine != null) mySide = FfaLife.proSide(mine.ign);
        } catch (Throwable ignored) {
        }
        for (StoryCharacter c : pros) {
            if (!mySide.isEmpty() && !FfaLife.enemies(FfaLife.proSide(c.ign), mySide)) continue;
            String realm = realm(c.ign);
            if (realm == null) {
                if (pick == null) pick = c;
                continue;
            }
            // a king only hunts a rival ruler personally
            if (myKingdom != null && myTitle != null) {
                for (String rv : Roles.RIVALS.getOrDefault(myKingdom, new String[0])) {
                    if (rv.equals(realm)) {
                        pick = c;
                        royal = realm;
                    }
                }
            }
            if (royal != null) break;
        }
        if (pick == null) return false;
        class_243 from = far(s, w, p);
        if (from == null) return false;

        String say;
        String why;
        if (royal != null) {
            say = "you call yourself " + myTitle.toLowerCase(Locale.ROOT) + "? " + royal.toLowerCase(Locale.ROOT) + " says otherwise.";
            why = pick.displayName + " rides for your crown - " + royal + " is at war with " + myKingdom + ".";
        } else {
            String[] c = Roles.contract(s, p);
            say = c[0];
            why = c[1];
        }

        String hunterName = pick.ign.length() > 16 ? pick.ign.substring(0, 16) : pick.ign;
        FfaLife.pro(s, w, enc, enc.a, pick, from);
        if (enc.a.isEmpty()) return false;
        H h = new H(enc, hunterName, target, say, why, ticks);
        // his people: a king brings his guard, anybody else brings a couple of hired blades
        int n = royal != null ? 6 : 2;
        String k = royal != null ? key(royal) : "PIR";
        String label = royal != null ? "Guard" : "Blade";
        double ang = Math.atan2(p.method_23321() - from.field_1350, p.method_23317() - from.field_1352);
        for (int i = 0; i < n; i++) {
            double back = 2.5 + i / 2 * 2.2, side = (i % 2 == 0 ? -1.6 : 1.6);
            class_243 at = FfaLife.ground(w, from.field_1352 - Math.cos(ang) * back - Math.sin(ang) * side,
                from.field_1350 - Math.sin(ang) * back + Math.cos(ang) * side);
            if (at == null) continue;
            String nm = FfaLife.name(label + "_" + k);
            if (FfaLife.spawn(s, w, nm, at, FfaLife.real(s, FfaLife.troop(k), FfaLife.soldier(royal != null ? "diamond" : "iron")))) {
                enc.a.add(nm);
                h.crew.add(nm);
            }
        }
        enc.target = target;
        for (String b : enc.a) Director.hold(b);
        LIST.add(h);

        String dir = Director.facing(new double[]{from.field_1352 - p.method_23317(), from.field_1350 - p.method_23321()});
        int dist = (int) Math.hypot(from.field_1352 - p.method_23317(), from.field_1350 - p.method_23321());
        Txt.tell(p, "⚑ Scouts: " + pick.displayName + (h.crew.isEmpty() ? "" : " and " + h.crew.size() + (royal != null ? " royal guards" : " hired blades"))
            + " were seen about " + dist + " blocks " + dir + " of you, heading your way.", class_124.field_1065);
        Txt.tell(p, "  Word is: " + why, class_124.field_1080);
        UnstableSmp.LOG.info("[FFA] hunt: {} (+{}) after {} from {} blocks {} - {}", hunterName, h.crew.size(), target, dist, dir, why);
        return true;
    }

    /** A spot 70-130 blocks away that no real player can see. */
    private static class_243 far(MinecraftServer s, class_3218 w, class_3222 p) {
        for (int d = 130; d >= 70; d -= 15) {
            for (int t = 0; t < 10; t++) {
                double a = FfaLife.R.nextDouble() * Math.PI * 2;
                double x = p.method_23317() + Math.cos(a) * d, z = p.method_23321() + Math.sin(a) * d;
                if (!w.method_8393((int) Math.floor(x) >> 4, (int) Math.floor(z) >> 4)) continue;
                boolean seen = false;
                for (class_3222 o : FfaLife.reals(s)) {
                    if (o.method_51469() == w && o.method_73189().method_1025(new class_243(x, o.method_23318(), z)) < 55 * 55) seen = true;
                }
                if (seen) continue;
                class_243 g = FfaLife.ground(w, x, z);
                if (g != null && Math.abs(g.field_1351 - p.method_23318()) < 40) return g;
            }
        }
        return null;
    }

    static void tick(MinecraftServer s) {
        ticks++;
        if (LIST.isEmpty() || ticks % 20 != 0) return;
        Iterator<H> it = LIST.iterator();
        while (it.hasNext()) {
            H h = it.next();
            class_3222 t = s.method_3760().method_14566(h.target);
            class_3222 me = s.method_3760().method_14566(h.hunter);
            if (t == null || me == null || !me.method_5805() || h.enc.over || !FfaLife.ENCS_VIEW().contains(h.enc)) {
                it.remove();
                continue;
            }
            if (h.engaged) {
                if (ticks - h.born > 20 * 60 * 6) it.remove();
                continue;
            }
            if (me.method_51469() != t.method_51469()) continue;
            double d = Math.sqrt(me.method_5858(t));
            if (d > 30) {
                if (ticks >= h.nextWalk) {
                    h.nextWalk = ticks + 100;
                    class_243 goal = Director.pos(t);
                    FfaLife.walk(s, h.hunter, goal);
                    int i = 0;
                    for (String c : h.crew) {
                        double off = (i++ % 2 == 0 ? -1 : 1) * (1.5 + i * 0.7);
                        FfaLife.walk(s, c, goal.method_1031(off, 0, -off));
                    }
                }
                continue;
            }
            // they found you
            h.engaged = true;
            FfaLife.cmd(s, "title " + h.target + " times 5 50 15");
            FfaLife.cmd(s, "title " + h.target + " subtitle {\"text\":\"found you\",\"color\":\"gray\"}");
            FfaLife.cmd(s, "title " + h.target + " title {\"text\":\"" + h.hunter + "\",\"color\":\"red\",\"bold\":true}");
            Director.look(h.hunter, h.target);
            Director.speak(s, h.hunter, h.say);
            FfaLife.later(s, 40, () -> {
                Bots.attack(h.hunter, h.target);
                for (String c : h.crew) Bots.attack(c, h.target);
            });
        }
    }
}
