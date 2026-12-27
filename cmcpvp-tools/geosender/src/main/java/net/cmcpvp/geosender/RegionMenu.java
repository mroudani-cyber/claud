package net.cmcpvp.geosender;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.TextDecoration;
import net.kyori.adventure.text.minimessage.MiniMessage;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.Sound;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Supplier;

/** The /region chest menu: one item per server in the middle row, "automatic" below; it stays up to date while it is open. */
final class RegionMenu implements Listener {
    /** One server as the menu shows it. soon = it has no address yet; players and ping are -1 when unknown. */
    record Entry(String id, String name, boolean here, boolean soon, boolean open, boolean full, int players, int ping, boolean closest, boolean chosen) {}

    private static final class Holder implements InventoryHolder {
        final Map<Integer, String> picks = new HashMap<>();
        Inventory inv;
        @Override public Inventory getInventory() { return inv; }
    }

    private static final MiniMessage MM = MiniMessage.miniMessage();
    private final BiConsumer<Player, String> choose;

    /** choose gets the region id, or "auto". */
    RegionMenu(BiConsumer<Player, String> choose) { this.choose = choose; }

    /** What the menu shows right now; asked again every second while it is open. */
    record Page(List<Entry> all, boolean auto) {}

    void open(Player p, Supplier<Page> now) {
        Holder h = new Holder();
        h.inv = Bukkit.createInventory(h, 27, MM.deserialize("<#E3172B><bold>Choose your region</bold>"));
        fill(h, now.get());
        p.openInventory(h.inv);
        p.playSound(p, Sound.UI_LOOM_SELECT_PATTERN, 0.6f, 1.2f);
        p.getScheduler().runAtFixedRate(JavaPlugin.getPlugin(GeoSender.class), t -> {
            if (p.getOpenInventory().getTopInventory().getHolder(false) != h) t.cancel();
            else fill(h, now.get());
        }, null, 20, 20);
    }

    /** Only the servers and the automatic choice: no filler around them. */
    private static void fill(Holder h, Page page) {
        h.picks.clear();
        int n = Math.min(page.all().size(), 9);
        ItemStack[] items = new ItemStack[27];
        for (int i = 0; i < n; i++) {
            Entry e = page.all().get(i);
            List<String> lore = new ArrayList<>();
            lore.add(e.here() ? "<#C9C9C9>You are here" : e.soon() ? "<#C9C9C9>Opening soon" : !e.open() ? "<#6B6B6B>Offline right now" : e.full() ? "<#6B6B6B>Full right now" : "<#C9C9C9>Online");
            if (e.players() >= 0 && !e.soon()) lore.add("<white>" + e.players() + "</white> <#C9C9C9>" + (e.players() == 1 ? "player" : "players"));
            if (e.ping() >= 0) lore.add("<white>" + e.ping() + " ms</white> <#C9C9C9>" + (e.here() ? "ping" : "last time you played here"));
            if (e.closest()) lore.add("<#FF6B78>Best for you");
            if (e.chosen()) lore.add("<#FF6B78>Always joined first");
            boolean go = !e.here() && e.open() && !e.full();
            if (go) { lore.add(""); lore.add("<white>Click to play here"); }
            int slot = slot(n, i);
            items[slot] = item(e.here() ? Material.ENDER_EYE : go ? Material.ENDER_PEARL : Material.FIREWORK_STAR,
                    (go || e.here() ? "<#E3172B>" : "<#6B6B6B>") + "<bold>" + MM.escapeTags(e.name()) + "</bold>", lore, e.here());
            h.picks.put(slot, e.id());
        }
        items[22] = item(Material.COMPASS, "<#E3172B><bold>Automatic</bold>",
                page.auto() ? List.of("<#C9C9C9>You always join the best region for you", "", "<white>Turned on")
                        : List.of("<#C9C9C9>Always join the best region for you", "", "<white>Click to turn on"), page.auto());
        h.picks.put(22, "auto");
        for (int i = 0; i < 27; i++) if (!java.util.Objects.equals(items[i], h.inv.getItem(i))) h.inv.setItem(i, items[i]);
    }

    /** Centred in the middle row; an even number leaves the middle slot free. */
    private static int slot(int n, int i) {
        if (n >= 8) return 9 + i;
        int first = 13 - n / 2, s = first + i;
        return n % 2 == 0 && s >= 13 ? s + 1 : s;
    }

    private static ItemStack item(Material m, String name, List<String> lore, boolean shine) {
        ItemStack it = new ItemStack(m);
        ItemMeta im = it.getItemMeta();
        im.displayName(plain(name));
        im.lore(lore.stream().map(RegionMenu::plain).toList());
        im.setEnchantmentGlintOverride(shine);
        im.addItemFlags(ItemFlag.values());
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
        p.playSound(p, Sound.UI_BUTTON_CLICK, 0.5f, 1.1f);
        p.getScheduler().run(JavaPlugin.getPlugin(GeoSender.class), t -> { p.closeInventory(); choose.accept(p, pick); }, null);
    }

    @EventHandler
    public void onDrag(InventoryDragEvent e) {
        if (e.getView().getTopInventory().getHolder(false) instanceof Holder) e.setCancelled(true);
    }
}
