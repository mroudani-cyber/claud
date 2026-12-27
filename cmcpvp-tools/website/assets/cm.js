// Shared content for every CMCPVP design. Edit here once, all 10 designs follow.
window.CM = {
  // The server address players join with. Leave it empty ("") to keep it private: every page then says
  // "Get the IP" and sends people to the Discord instead. Put the address back here to show it again.
  ip: "",
  // Where the live status comes from. "/srv" is forwarded by Netlify (see _redirects) so the address never
  // appears in the site's files. On a host without _redirects, set it to "https://api.mcsrvstat.us/3/" + your address.
  status: "/srv",
  // The game server's data: ranks, leaderboards, team and the staff form. This site's own address, because Netlify
  // forwards /api/... to the server (see _redirects). "" turns those pages off.
  api: location.protocol.startsWith("http") ? location.origin : "",
  discord: "https://discord.gg/6UTcmJWDhM",
  guild: "1574852051366707240",
  versions: "1.8 – 1.21",
  goal: 100,                         // Discord members needed for the tier tests, shown on the home page
  // Discord login: the bot's application id. Add this site's address under
  // Developer Portal > your app > OAuth2 > Redirects, or login will be refused.
  oauthClient: "1574850462199316480",
  // The network. Players get the ping of the closest one. open: true once people can join it.
  open: false,
  servers: [
    { id: "eu", name: "Europe", place: "Europe", lat: 55.9, lon: 10.2 },
    { id: "na", name: "North America", place: "Dallas", lat: 32.78, lon: -96.8 }
  ],
  // Where the first server is hosted: the country its IP address is registered in (DB-IP). The city isn't known.
  location: { city: "", country: "Denmark", lat: 55.9, lon: 10.2, tz: "Europe/Copenhagen", sample: false },
  // Matrex Client collab. Put the real download link here.
  client: {
    name: "Matrex Client", by: "matrex20",
    download: "https://website-creation-sigma-smoky.vercel.app/download",
    site: "https://website-creation-sigma-smoky.vercel.app",
    discord: "https://discord.gg/v2uEHUZBUw",
    video: "jib9OKQV1I8",            // YouTube showcase
    sample: false
  },
  kits: [
    { id: "sword", name: "Sword", tag: "Pure aim and spacing" },
    { id: "axe", name: "Axe", tag: "Shield breaks and timing" },
    { id: "mace", name: "Mace", tag: "Wind charges, smash hits" },
    { id: "crystal", name: "Crystal", tag: "End crystals and obsidian", icon: "end_crystal" },
    { id: "uhc", name: "UHC", tag: "Rod, bow, lava and golden apples" },
    { id: "pot", name: "Pot", tag: "Diamond armor and healing potions" },
    { id: "nethpot", name: "NethPot", tag: "Netherite armor and healing potions" },
    { id: "sumo", name: "Sumo", tag: "Knock the other player off" }
  ],
  tiers: ["HT1", "MT1", "LT1", "HT2", "MT2", "LT2", "HT3", "MT3", "LT3", "HT4", "MT4", "LT4", "HT5", "MT5", "LT5", "LT6"],
  regions: ["Europe", "North America", "South America", "Asia", "Oceania", "Africa", "Middle East"],
  item: (id) => { const k = CM.kits.find((x) => x.id === id && x.icon); return k ? CM.texture(k.icon) : "assets/items/" + id + ".png"; },
  // a Minecraft item picture for the kits the server sends
  texture: (icon) => { const odd = { creeper_head: "item/creeper_spawn_egg", tnt: "block/tnt_side", crossbow: "item/crossbow_standby", enchanted_golden_apple: "item/golden_apple", grass_block: "block/grass_block_side", anvil: "block/anvil_top", crafting_table: "block/crafting_table_front", respawn_anchor: "block/respawn_anchor_top", obsidian: "block/obsidian" }; return "https://assets.mcasset.cloud/1.21.11/assets/minecraft/textures/" + (odd[icon] || "item/" + icon) + ".png"; }
};
CM.hideNews = [/launching back today/i, /asia node/i];   // old posts that are no longer true
CM.roleKits = CM.kits;   // the kits that are roles in the Discord; CM.kits can be replaced by the server's own below
CM.kits = [
  ...CM.roleKits,
  { id: "spear_mace", name: "Spear Mace", tag: "Spear and mace", icon: "netherite_spear" }, { id: "diasmp", name: "Diamond SMP", tag: "Diamond armor, pearls and golden apples" },
  { id: "smp", name: "SMP", tag: "Netherite armor, totems and pearls", icon: "ender_pearl" }, { id: "cart", name: "Cart", tag: "Minecarts full of TNT", icon: "tnt_minecart" },
  { id: "creeper", name: "Creeper", tag: "Creeper eggs", icon: "creeper_head" }, { id: "bow", name: "Bow", tag: "Arrows only", icon: "bow" },
  { id: "trident", name: "Trident", tag: "Riptide and loyalty tridents", icon: "trident" }, { id: "nodebuff", name: "NoDebuff", tag: "Pearls and healing pots", icon: "blaze_powder" },
  { id: "boxing", name: "Boxing", tag: "First to 100 hits wins", icon: "leather_chestplate" }, { id: "builduhc", name: "Build UHC", tag: "Blocks, lava, rods", icon: "lava_bucket" },
  { id: "combo", name: "Combo", tag: "No hit delay", icon: "pufferfish" }, { id: "gapple", name: "Gapple", tag: "Enchanted golden apples", icon: "enchanted_golden_apple" }
];   // the ranked kits
CM.casual = [{ id: "customsmp", name: "Custom SMP", tag: "Bring your own kit" }, { id: "shield", name: "Shield", tag: "Shield, sword and axe" }];   // casual only

// The game server hosts this site: take what it is really running with.
if (window.CM_LIVE) {
  const L = window.CM_LIVE;
  CM.api = location.origin; CM.live = true;
  if (L.ip) CM.ip = L.ip;
  if (L.discord) CM.discord = L.discord;
  CM.region = L.region; CM.tagline = L.tagline;
  const kits = (L.kits || []).filter((k) => k.ranked).map((k) => { const own = CM.roleKits.find((r) => r.id === k.id); return { id: k.id, name: k.name, tag: k.tag || (own ? own.tag : ""), icon: own ? "" : k.icon }; });
  if (kits.length) CM.kits = kits;
  CM.news = (L.news || []).map((n) => ({ date: n.date, type: "Update", title: n.title, body: n.text }));
  CM.rules = L.rules || []; CM.links = L.links || [];
}
CM.words = (n) => ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"][n] || String(n);

// Any element with data-copy-ip copies the server address and says so.
document.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-copy-ip]");
  if (!b) return;
  const label = b.querySelector("[data-label]") || b;
  const old = label.textContent, ip = b.dataset.copyIp || CM.ip;
  if (!ip) { window.open(CM.discord, "_blank", "noopener"); return; }   // address kept private: send them to the Discord
  try { await navigator.clipboard.writeText(ip); label.textContent = "Copied"; document.dispatchEvent(new CustomEvent("cm:copied", { detail: b })); }
  catch { label.textContent = ip; }
  setTimeout(() => (label.textContent = old), 1600);
});
document.querySelectorAll("[data-ip]").forEach((el) => (el.textContent = CM.ip || "Get it in our Discord"));
// with the address private, every "Copy IP" button reads "Get the IP"
if (!CM.ip) {
  document.documentElement.classList.add("noip");
  const relabel = () => document.querySelectorAll("[data-copy-ip]").forEach((b) => { const l = b.querySelector("[data-label]") || b; if (/copy ip/i.test(l.textContent)) l.textContent = "Get the IP"; b.setAttribute("data-tip", "The address is shared in our Discord"); });
  relabel(); new MutationObserver(relabel).observe(document.body, { childList: true, subtree: true });
}
document.querySelectorAll("[data-discord]").forEach((el) => (el.href = CM.discord));
// The hosted site has its own staff form at /apply/ (it works without the game server). The copy the plugin serves keeps #apply.
if (!window.CM_LIVE) {
  const own = () => { if (location.hash.split("?")[0] === "#apply") location.replace("/apply/"); };
  own(); addEventListener("hashchange", own);
}
