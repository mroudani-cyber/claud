// Shared content for every CMCPVP design. Edit here once, all 10 designs follow.
window.CM = {
  ip: "play.cmcpvp.net",            // sample address until the real IP is set
  discord: "https://discord.gg/6UTcmJWDhM",
  kits: [
    { id: "sword", name: "Sword", tag: "Pure aim and spacing" },
    { id: "axe", name: "Axe", tag: "Shield breaks and timing" },
    { id: "mace", name: "Mace", tag: "Wind charges, smash hits" },
    { id: "crystal", name: "Crystal", tag: "Fast, explosive, unforgiving" },
    { id: "uhc", name: "UHC", tag: "Rods, lava, golden apples" },
    { id: "pot", name: "Pot", tag: "Splash heals, long fights" },
    { id: "nethpot", name: "NethPot", tag: "Netherite and potions" },
    { id: "sumo", name: "Sumo", tag: "Knock them off the edge" }
  ],
  tiers: ["HT1", "MT1", "LT1", "HT2", "MT2", "LT2", "HT3", "MT3", "LT3", "HT4", "MT4", "LT4", "HT5", "MT5", "LT5"],
  regions: ["Europe", "North America", "South America", "Asia", "Oceania", "Africa", "Middle East"],
  // Sample players: replaced by real tier results once the site reads the bot's data.
  top: [
    { name: "Vortex", tier: "HT1", kit: "mace", region: "EU" },
    { name: "Matrex", tier: "LT1", kit: "sword", region: "EU" },
    { name: "Kairo_", tier: "HT2", kit: "crystal", region: "NA" },
    { name: "Snowbite", tier: "MT2", kit: "axe", region: "AS" },
    { name: "Lunarix", tier: "HT3", kit: "uhc", region: "SA" },
    { name: "Rift", tier: "MT3", kit: "pot", region: "OC" }
  ],
  item: (id) => "assets/items/" + id + ".png"
};

// Any element with data-copy-ip copies the server address and says so.
document.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-copy-ip]");
  if (!b) return;
  const label = b.querySelector("[data-label]") || b;
  const old = label.textContent;
  try { await navigator.clipboard.writeText(CM.ip); label.textContent = "Copied"; }
  catch { label.textContent = CM.ip; }
  setTimeout(() => (label.textContent = old), 1600);
});
document.querySelectorAll("[data-ip]").forEach((el) => (el.textContent = CM.ip));
document.querySelectorAll("[data-discord]").forEach((el) => (el.href = CM.discord));
