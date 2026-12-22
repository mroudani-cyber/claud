package net.cmcpvp.geosender;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.TextDecoration;
import net.kyori.adventure.text.minimessage.MiniMessage;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;

/** The /region chest menu: one item per server in the middle row, "automatic" below. */
final class RegionMenu implements Listener {
    /** One server as the menu shows it. players is -1 when unknown. */
    record Entry(String id, String name, boolean here, boolean open, boolean full, int players, boolean closest, boolean chosen) {}

    private static final class Holder implements InventoryHolder {
        final Map<Integer, String> picks = new HashMap<>();
        Inventory inv;
        @Override public Inventory getInventory() { return inv; }
    }

    private static final MiniMessage MM = MiniMessage.miniMessage();
    private final BiConsumer<Player, String> choose;

    /** choose gets the region id, or "auto". */
    RegionMenu(BiConsumer<Player, String> choose) { this.choose = choose; }

    void open(Player p, List<Entry> all, boolean auto) {
        Holder h = new Holder();
        Inventory inv = h.inv = Bukkit.createInventory(h, 27, MM.deserialize("<#E3172B><bold>REGION</bold>"));
        ItemStack pane = item(Material.BLACK_STAINED_GLASS_PANE, " ", List.of());
        for (int i = 0; i < 27; i++) inv.setItem(i, pane);
        int n = Math.min(all.size(), 9);
        for (int i = 0; i < n; i++) {
            Entry e = all.get(i);
            int slot = slot(n, i);
            List<String> lore = new ArrayList<>();
            if (e.players() >= 0) lore.add("<gray>Players: <white>" + e.players());
            if (e.closest()) lore.add("<gray>Closest to you");
            if (e.chosen()) lore.add("<gray>Your choice");
            lore.add("");
            lore.add(e.here() ? "<green>You are here" : !e.open() ? "<red>Offline" : e.full() ? "<red>Full" : "<#FF3B4E>Click to go");
            Material m = e.here() ? Material.LIME_CONCRETE : !e.open() || e.full() ? Material.GRAY_CONCRETE : Material.RED_CONCRETE;
            inv.setItem(slot, item(m, "<white><bold>" + MM.escapeTags(e.name()) + "</bold>", lore));
            h.picks.put(slot, e.id());
        }
        inv.setItem(22, item(Material.COMPASS, "<white><bold>Automatic</bold>", List.of("<gray>Always join the closest server", "", auto ? "<green>On" : "<#FF3B4E>Click to turn on")));
        h.picks.put(22, "auto");
        p.openInventory(inv);
    }

    /** Centred in the middle row; an even number leaves the middle slot free. */
    private static int slot(int n, int i) {
        if (n >= 8) return 9 + i;
        int first = 13 - n / 2, s = first + i;
        return n % 2 == 0 && s >= 13 ? s + 1 : s;
    }

    private static ItemStack item(Material m, String name, List<String> lore) {
        ItemStack it = new ItemStack(m);
        ItemMeta im = it.getItemMeta();
        im.displayName(plain(name));
        im.lore(lore.stream().map(RegionMenu::plain).toList());
        it.setItemMeta(im);
        return it;
    }

    private static Component plain(String s) { return MM.deserialize(s).decorationIfAbsent(TextDecoration.ITALIC, TextDecoration.State.FALSE); }

    @EventHandler
    public void onClick(InventoryClickEvent e) {
        if (!(e.getView().getTopInventory().getHolder(false) instanceof Holder h)) return;
        e.setCancelled(true);
        String pick = e.getClickedInventory() == h.inv ? h.picks.get(e.getSlot()) : null;
        if (pick == null || !(e.getWhoClicked() instanceof Player p)) return;
        p.getScheduler().run(org.bukkit.plugin.java.JavaPlugin.getPlugin(GeoSender.class), t -> { p.closeInventory(); choose.accept(p, pick); }, null);
    }

    @EventHandler
    public void onDrag(InventoryDragEvent e) {
        if (e.getView().getTopInventory().getHolder(false) instanceof Holder) e.setCancelled(true);
    }
}
