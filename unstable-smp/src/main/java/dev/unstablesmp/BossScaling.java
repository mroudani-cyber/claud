package dev.unstablesmp;

import dev.unstablefarlands.integration.VexBotBridge;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryDirector;
import dev.unstablefarlands.story.StoryManager;
import dev.unstablefarlands.story.script.ChapterScripts;
import dev.unstablefarlands.story.script.Script;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Story boss fights are won by burning through the boss's totems. A party of
 * four would melt a boss tuned for one player, so when a party fights a boss,
 * the boss gets extra totems for each extra real player near the fight.
 * The story's own fight phases are untouched - they just take a bit longer.
 */
final class BossScaling {
    /** Fights already scaled: runKey|chapter|step|boss. */
    private static final Set<String> DONE = new HashSet<>();

    private BossScaling() {}

    static void tick(MinecraftServer server) {
        SmpConfig cfg = SmpConfig.get();
        if (cfg.bossExtraTotemsPerPlayer <= 0) return;
        Set<String> active = new HashSet<>();
        for (class_3222 pl : server.method_3760().method_14571()) {
            if (!Allies.real(server, pl) || !Party.inParty(pl)) continue;
            PlayerProgress pr = StoryManager.progress(pl);
            if (pr == null || !pr.started || pr.finished || pr.chapter == null || StoryManager.paused(pr)) continue;
            List<Script.Step> steps = ChapterScripts.steps(pr.chapter);
            if (pr.step < 0 || pr.step >= steps.size()) continue;
            if (!(steps.get(pr.step).goal() instanceof Script.TotemsGone tg)) continue;
            if (StoryManager.swapped(pr) == tg.who()) continue; // a player IS the boss

            String key = StoryDirector.runKey(pl) + "|" + pr.chapter.name() + "|" + pr.step + "|" + tg.who().ign;
            active.add(key);
            if (DONE.contains(key)) continue;

            class_3222 boss = VexBotBridge.bot(server, tg.who().ign);
            if (boss == null || !boss.method_5805()) continue;

            int fighters = 0;
            for (class_3222 m : Party.online(pl)) {
                if (Allies.real(server, m) && m.method_51469() == boss.method_51469() && m.method_5739(boss) < 96.0F) fighters++;
            }
            if (fighters < 2) continue; // wait until the party is actually there

            int extra = Math.min(cfg.bossExtraTotemsMax, (fighters - 1) * cfg.bossExtraTotemsPerPlayer);
            DONE.add(key);
            if (extra <= 0) continue;
            for (int i = 0; i < extra; i++) boss.method_31548().method_7394(new class_1799(class_1802.field_8288));
            for (class_3222 m : Party.online(pl)) {
                if (Allies.real(server, m)) {
                    Txt.tell(m, tg.who().ign + " is ready for a party: +" + extra + " totem" + (extra == 1 ? "" : "s") + ".", class_124.field_1054);
                }
            }
            UnstableSmp.LOG.info("Boss {} scaled for {} players: +{} totems", tg.who().ign, fighters, extra);
        }
        DONE.retainAll(active);
    }
}
