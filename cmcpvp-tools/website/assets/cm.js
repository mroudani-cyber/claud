// Shared content for every CMCPVP design. Edit here once, all 10 designs follow.
window.CM = {
  ip: "nl-01.freezehost.pro:8618",  // the live server (FreezeHost, Netherlands); players join with this address
  // The CMCPvP plugin's web address, for in-game ranks, e.g. "http://nl-01.freezehost.pro:PORT". Leave empty until the port is open.
  api: "",
  discord: "https://discord.gg/6UTcmJWDhM",
  guild: "1574852051366707240",
  versions: "1.8 – 1.21",
  goal: 50,                          // the server opens at this many Discord members
  // Discord login: the bot's application id. Add this site's address under
  // Developer Portal > your app > OAuth2 > Redirects, or login will be refused.
  oauthClient: "1574850462199316480",
  // Where the server is hosted (sample until you set it).
  // FreezeHost node nl-01 is in the Netherlands; the city is not published, so only the country is shown
  // (the map pin sits in the middle of the Netherlands).
  location: { city: "", country: "Netherlands", lat: 52.2, lon: 5.3, tz: "Europe/Amsterdam", sample: false },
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
    { id: "crystal", name: "Crystal", tag: "Fast, explosive, unforgiving" },
    { id: "uhc", name: "UHC", tag: "Rods, lava, golden apples" },
    { id: "pot", name: "Pot", tag: "Splash heals, long fights" },
    { id: "nethpot", name: "NethPot", tag: "Netherite and potions" },
    { id: "sumo", name: "Sumo", tag: "Knock them off the edge" }
  ],
  tiers: ["HT1", "MT1", "LT1", "HT2", "MT2", "LT2", "HT3", "MT3", "LT3", "HT4", "MT4", "LT4", "HT5", "MT5", "LT5", "LT6"],
  regions: ["Europe", "North America", "South America", "Asia", "Oceania", "Africa", "Middle East"],
  // Sample players, shown only until the first official tier tests are posted.
  sample: [
    { name: "Kairo_", tier: "HT1", kits: ["crystal", "mace"], region: "Europe" },
    { name: "Snowbite", tier: "MT1", kits: ["sword", "axe"], region: "North America" },
    { name: "Lunarix", tier: "LT1", kits: ["uhc", "pot"], region: "Middle East" },
    { name: "Rift", tier: "HT2", kits: ["pot", "nethpot"], region: "Europe" },
    { name: "Emberline", tier: "MT2", kits: ["mace"], region: "Africa" },
    { name: "Nox_", tier: "LT2", kits: ["sumo", "sword"], region: "Asia" },
    { name: "Paleblade", tier: "HT3", kits: ["sword"], region: "South America" },
    { name: "Quillo", tier: "MT3", kits: ["crystal"], region: "Europe" },
    { name: "Stormbit", tier: "LT3", kits: ["axe", "uhc"], region: "Oceania" },
    { name: "Vexa", tier: "HT4", kits: ["nethpot"], region: "Africa" },
    { name: "Juno", tier: "MT4", kits: ["sumo"], region: "North America" },
    { name: "Pebble", tier: "LT5", kits: ["sword", "pot"], region: "Middle East" }
  ],
  item: (id) => "assets/items/" + id + ".png"
};

// Any element with data-copy-ip copies the server address and says so.
document.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-copy-ip]");
  if (!b) return;
  const label = b.querySelector("[data-label]") || b;
  const old = label.textContent;
  try { await navigator.clipboard.writeText(CM.ip); label.textContent = "Copied"; document.dispatchEvent(new CustomEvent("cm:copied", { detail: b })); }
  catch { label.textContent = CM.ip; }
  setTimeout(() => (label.textContent = old), 1600);
});
document.querySelectorAll("[data-ip]").forEach((el) => (el.textContent = CM.ip));
document.querySelectorAll("[data-discord]").forEach((el) => (el.href = CM.discord));
