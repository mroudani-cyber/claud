package net.cmcpvp.geosender.net;

import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Collection;
import java.util.EnumSet;
import java.util.List;
import java.util.UUID;
import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;

/**
 * Tab-list entries for players who are on another server (the way network tab plugins do it): the client gets
 * player-info packets for profiles that do not exist on this server. Built by reflection against the running
 * Paper server (Mojang names); if anything does not match, it switches itself off and chat keeps working.
 */
final class TabPackets {
    private final Class<?> actionClass;
    private final Constructor<?> entryCtor, updateCtor, removeCtor, profileCtor;
    private final Method asVanilla, getHandle, send;
    private final Field connection;
    private final Object gameMode;

    record Fake(UUID id, String name, Component display, int ping) {}

    TabPackets() throws ReflectiveOperationException {
        ClassLoader cl = Bukkit.getServer().getClass().getClassLoader();
        String pkg = "net.minecraft.network.protocol.game.";
        Class<?> update = Class.forName(pkg + "ClientboundPlayerInfoUpdatePacket", true, cl);
        actionClass = Class.forName(pkg + "ClientboundPlayerInfoUpdatePacket$Action", true, cl);
        Class<?> entry = Class.forName(pkg + "ClientboundPlayerInfoUpdatePacket$Entry", true, cl);
        Class<?> profile = Class.forName("com.mojang.authlib.GameProfile", true, cl);
        Class<?> gameType = Class.forName("net.minecraft.world.level.GameType", true, cl);
        Class<?> vanillaComponent = Class.forName("net.minecraft.network.chat.Component", true, cl);
        Class<?> chatData = Class.forName("net.minecraft.network.chat.RemoteChatSession$Data", true, cl);
        entryCtor = entry.getConstructor(UUID.class, profile, boolean.class, int.class, gameType, vanillaComponent, boolean.class, int.class, chatData);
        updateCtor = update.getConstructor(EnumSet.class, List.class);
        removeCtor = Class.forName(pkg + "ClientboundPlayerInfoRemovePacket", true, cl).getConstructor(List.class);
        profileCtor = profile.getConstructor(UUID.class, String.class);
        asVanilla = Class.forName("io.papermc.paper.adventure.PaperAdventure", true, cl).getMethod("asVanilla", Component.class);
        getHandle = Class.forName(Bukkit.getServer().getClass().getPackageName() + ".entity.CraftPlayer", true, cl).getMethod("getHandle");
        Class<?> serverPlayer = Class.forName("net.minecraft.server.level.ServerPlayer", true, cl);
        connection = serverPlayer.getField("connection");
        send = Class.forName("net.minecraft.server.network.ServerCommonPacketListenerImpl", true, cl)
                .getMethod("send", Class.forName("net.minecraft.network.protocol.Packet", true, cl));
        @SuppressWarnings({"unchecked", "rawtypes"})
        Object survival = Enum.valueOf((Class) gameType, "SURVIVAL");
        gameMode = survival;
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    Object addPacket(Collection<Fake> fakes) throws ReflectiveOperationException {
        EnumSet set = EnumSet.noneOf((Class) actionClass);
        for (String a : new String[]{"ADD_PLAYER", "UPDATE_GAME_MODE", "UPDATE_LISTED", "UPDATE_LATENCY", "UPDATE_DISPLAY_NAME"})
            set.add(Enum.valueOf((Class) actionClass, a));
        List<Object> entries = new ArrayList<>();
        for (Fake f : fakes) {
            Object prof = profileCtor.newInstance(f.id(), f.name());
            entries.add(entryCtor.newInstance(f.id(), prof, true, f.ping(), gameMode, asVanilla.invoke(null, f.display()), true, 0, null));
        }
        return updateCtor.newInstance(set, entries);
    }

    Object removePacket(List<UUID> ids) throws ReflectiveOperationException {
        return removeCtor.newInstance(ids);
    }

    void send(Player p, Object packet) throws ReflectiveOperationException {
        send.invoke(connection.get(getHandle.invoke(p)), packet);
    }
}
