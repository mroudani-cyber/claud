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
        Updater.checkAsync(); // servers and players' games

        // Before the worlds load: make sure every VexBot kit the stories use is there.
        ServerLifecycleEvents.SERVER_STARTING.register(server -> KitRepair.run());

        ServerLifecycleEvents.SERVER_STARTED.register(server -> {
            Shared.open(server);
            Updater.markServer();
            Extras.backup(server, "start");
            Disguise.start(server);
            if (!Journey.kingdomsWorld()) Army.apply();
            if (!Journey.kingdomsWorld()) {
                PartySaver.start(server);
                CharacterMenu.start(server);
                Watch.start(server);
            }
            LOG.info("Unstable SMP ready - this server runs {}", Journey.kingdomsWorld() ? "UNSTABLE KINGDOMS" : "UNSTABLE STORY");
            Extras.discord("\ud83d\udfe2 " + (Journey.kingdomsWorld() ? "Unstable Kingdoms" : "Unstable Story") + " server is up (Unstable SMP " + Updater.VERSION + ")");
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(server -> {
            Extras.discord("\ud83d\udd34 " + (Journey.kingdomsWorld() ? "Unstable Kingdoms" : "Unstable Story") + " server is stopping");
        });

        ServerTickEvents.END_SERVER_TICK.register(UnstableSmp::tick);

        ServerLivingEntityEvents.ALLOW_DAMAGE.register(Allies::allowDamage);
        ServerLivingEntityEvents.AFTER_DEATH.register(Missions::afterDeath);

        CommandRegistrationCallback.EVENT.register((d, access, env) -> {
            Allies.register(d);
            Restart.register(d);
            SquadMenu.register(d);
            Ready.register(d);
            Sidebar.register(d);
            Finder.register(d);
            Builder.register(d);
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
        try {
            Journey.tick(server);
            Disguise.tick(server);
            Sidebar.tick(server);
            Ready.tick(server);
            Missions.tick(server);
            Army.tick(server);
            Restart.tick(server);
            Builder.tick(server);
            Guide.tick(server);
            Extras.tick(server);
            if (ticks % 100 == 0) Shared.reload(false);
            if (ticks % (20L * 60 * 60 * 6) == 0) Updater.checkAsync();
            if (ticks % 20 == 0) Allies.tick(server);
            if (!Journey.kingdomsWorld()) {
                if (ticks % 20 == 0) PartySaver.tick(server);
                if (ticks % 10 == 0) BossScaling.tick(server);
                CharacterMenu.tick(server);
                StoryMenu.tick(server);
                Watch.tick(server);
            }
        } catch (Throwable t) {
            if (LOGGED.add(t.toString())) LOG.warn("Unstable SMP tick error (logged once)", t);
        }
    }
}
