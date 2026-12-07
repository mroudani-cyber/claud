package dev.unstablesmp;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_124;
import net.minecraft.class_2170;
import net.minecraft.server.MinecraftServer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Unstable SMP - the multiplayer layer over UnstableStory + UnstableKingdoms.
 * Both original mods ship inside this jar unchanged.
 */
public final class UnstableSmp implements ModInitializer {
    public static final Logger LOG = LoggerFactory.getLogger("UnstableSMP");
    private static long ticks;
    private static final java.util.Set<String> LOGGED = new java.util.HashSet<>();

    @Override
    public void onInitialize() {
        SmpConfig.load();
        Mode.early(); // before any world loads: which world, which mode, map reset
        Updater.checkAsync(); // servers and players' games

        // Before the worlds load: make sure every VexBot kit the stories use is there.
        ServerLifecycleEvents.SERVER_STARTING.register(server -> safe("kit repair", KitRepair::run));
        // after Unstable Kingdoms decides about the world (it resets the switch the story listens to)
        net.minecraft.class_2960 late = net.minecraft.class_2960.method_60655("unstablesmp", "after_kingdoms");
        ServerLifecycleEvents.SERVER_STARTING.addPhaseOrdering(net.fabricmc.fabric.api.event.Event.DEFAULT_PHASE, late);
        ServerLifecycleEvents.SERVER_STARTING.register(late, server -> safe("mode", Mode::keepStoryOut));

        ServerLifecycleEvents.SERVER_STARTED.register(server -> {
            safe("shared data", () -> Shared.open(server));
            safe("updater", Updater::markServer);
            safe("backup", () -> Extras.backup(server, "start"));
            safe("disguise", () -> Disguise.start(server));
            safe("prefs", () -> Prefs.start(server));
            safe("homes", () -> Essentials.start(server));
            safe("protection", Protect::register);
            safe("cannons", Weapons::register);
            if (Mode.story()) {
                safe("army", Army::apply);
                safe("party saver", () -> PartySaver.start(server));
                safe("characters", () -> CharacterMenu.start(server));
                safe("watch", () -> Watch.start(server));
            }
            LOG.info("Unstable SMP ready - this server runs {}", Journey.kingdomsWorld() ? "UNSTABLE KINGDOMS" : "UNSTABLE STORY");
            safe("discord", () -> Extras.discord("\ud83d\udfe2 " + (Journey.kingdomsWorld() ? "Unstable Kingdoms" : "Unstable Story") + " server is up (Unstable SMP " + Updater.VERSION + ")"));
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(server -> {
            safe("builder", Builder::shutdown);
            safe("cannons", () -> Weapons.clear(server));
            safe("beta", () -> Beta.stop("The server is stopping."));
            safe("discord", () -> Extras.discord("\ud83d\udd34 " + (Journey.kingdomsWorld() ? "Unstable Kingdoms" : "Unstable Story") + " server is stopping"));
        });

        ServerTickEvents.END_SERVER_TICK.register(UnstableSmp::tick);

        ServerLivingEntityEvents.ALLOW_DAMAGE.register((v, src, amt) -> {
            try {
                boolean ok = Allies.allowDamage(v, src, amt) && Weapons.allowDamage(v, src);
                if (ok && v instanceof net.minecraft.class_3222 vp && src.method_5529() instanceof net.minecraft.class_3222 ap && vp != ap
                    && Allies.real(vp.method_51469().method_8503(), vp) && Allies.real(vp.method_51469().method_8503(), ap)) Essentials.tag(ap, vp);
                return ok;
            } catch (Throwable t) {
                if (LOGGED.add("damage" + t)) LOG.warn("Unstable SMP damage hook error (logged once)", t);
                return true;
            }
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e, src) -> {
            safe("death", () -> Missions.afterDeath(e, src));
            if (e instanceof net.minecraft.class_3222 p) safe("back", () -> Essentials.died(p));
        });
        // before the story's own death hook, so an arena knock-out never reaches it
        net.minecraft.class_2960 first = net.minecraft.class_2960.method_60655("unstablesmp", "arena_first");
        ServerLivingEntityEvents.ALLOW_DEATH.addPhaseOrdering(first, net.fabricmc.fabric.api.event.Event.DEFAULT_PHASE);
        ServerLivingEntityEvents.ALLOW_DEATH.register(first, (e, src, amt) -> {
            try {
                return Beta.allowDeath(e, src, amt) && Builder.allowDeath(e, src, amt);
            } catch (Throwable t) {
                if (LOGGED.add("arena death" + t)) LOG.warn("Unstable SMP arena hook error (logged once)", t);
                return true;
            }
        });

        CommandRegistrationCallback.EVENT.register((d, access, env) -> {
            Allies.register(d);
            Restart.register(d);
            SquadMenu.register(d);
            Ready.register(d);
            Sidebar.register(d);
            Finder.register(d);
            Essentials.register(d);
            Settings.register(d);
            Builder.register(d);
            Kits.register(d);
            Beta.register(d);
            Journey.register(d);
            CharacterMenu.register(d);
            Menus.register(d);
            StoryMenu.register(d);
            Watch.register(d);
            Extras.register(d);
            d.register(class_2170.method_9247("smp").executes(c -> {
                var p = c.getSource().method_9207();
                boolean k = Journey.kingdomsWorld();
                Txt.tell(p, "Unstable SMP " + Updater.VERSION + (Updater.ready() != null ? " (update " + Updater.ready() + " installed - applies on restart)" : "") + " - you're in " + (k ? "Unstable Kingdoms" : "Unstable Story") + ".", class_124.field_1065);
                if (!k) {
                    Txt.tell(p, "Story co-op: /flstory party invite <player>, /flstory party join <player>. Party progress is shared and saved. Not in a party? Your story is your own.", class_124.field_1080);
                    Txt.tell(p, "Story (start, chapters): /storymenu  -  who you play: /characters", class_124.field_1080);
                    Txt.tell(p, "Done with the story? /kingdoms", class_124.field_1080);
                } else {
                    Txt.tell(p, "Back to the story: /story", class_124.field_1080);
                }
                Txt.tell(p, "Menus: /menu  -  story party: /storyparty  -  allies (no friendly fire, both worlds): /allies", class_124.field_1080);
                return 1;
            }));
        });
    }

    private static void tick(MinecraftServer server) {
        ticks++;
        // each part on its own: one failing never stops the others
        safe("mode", () -> Mode.tick(server, ticks));
        safe("journey", () -> Journey.tick(server));
        safe("disguise", () -> Disguise.tick(server));
        safe("sidebar", () -> Sidebar.tick(server));
        safe("ready", () -> Ready.tick(server));
        safe("missions", () -> Missions.tick(server));
        safe("army", () -> Army.tick(server));
        safe("restart", () -> Restart.tick(server));
        safe("builder", () -> Builder.tick(server));
        safe("guide", () -> Guide.tick(server));
        safe("essentials", () -> Essentials.tick(server));
        safe("cannons", () -> Weapons.tick(server));
        safe("beta", () -> Beta.tick(server));
        safe("protect", Protect::tick);
        if (ticks % 20 == 0) safe("prefs", Prefs::tick);
        safe("extras", () -> Extras.tick(server));
        if (ticks % 100 == 0) safe("shared", () -> Shared.reload(false));
        if (ticks % (20L * 60 * 60 * 6) == 0) safe("updater", Updater::checkAsync);
        if (ticks % 20 == 0) safe("allies", () -> Allies.tick(server));
        safe("always-on bot", () -> KeepAlive.tick(server));
        if (Mode.story()) {
            if (ticks % 20 == 0) safe("partysaver", () -> PartySaver.tick(server));
            if (ticks % 10 == 0) safe("bossscaling", () -> BossScaling.tick(server));
            safe("characters", () -> CharacterMenu.tick(server));
            safe("character guard", () -> CharacterGuard.tick(server));
            safe("storymenu", () -> StoryMenu.tick(server));
            safe("watch", () -> Watch.tick(server));
        }
    }

    private static void safe(String what, Runnable r) {
        try {
            r.run();
        } catch (Throwable t) {
            if (LOGGED.add(what + t)) LOG.warn("Unstable SMP {} error (logged once, the rest keeps running)", what, t);
        }
    }
}
