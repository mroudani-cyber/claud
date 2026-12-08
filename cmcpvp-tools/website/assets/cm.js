// Shared content for every CMCPVP design. Edit here once, all 10 designs follow.
window.CM = {
  // The server address players join with. Leave it empty ("") to keep it private: every page then says
  // "Get the IP" and sends people to the Discord instead. Put the address back here to show it again.
  ip: "",
  // Where the live status comes from. "/srv" is forwarded by Netlify (see _redirects) so the address never
  // appears in the site's files. On a host without _redirects, set it to "https://api.mcsrvstat.us/3/" + your address.
  status: "/srv",
  // The CMCPvP plugin's web address, for in-game ranks, e.g. "http://your-server-address:PORT". Leave empty until the port is open.
  api: "",
  discord: "https://discord.gg/6UTcmJWDhM",
  guild: "1574852051366707240",
  versions: "1.8 – 1.21",
  goal: 50,                          // the next Discord member goal shown on the home page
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
  item: (id) => "assets/items/" + id + ".png"
};

// Any element with data-copy-ip copies the server address and says so.
document.addEventListener("click", async (e) => {
  const b = e.target.closest("[data-copy-ip]");
  if (!b) return;
  const label = b.querySelector("[data-label]") || b;
  const old = label.textContent;
  if (!CM.ip) { window.open(CM.discord, "_blank", "noopener"); return; }   // address kept private: send them to the Discord
  try { await navigator.clipboard.writeText(CM.ip); label.textContent = "Copied"; document.dispatchEvent(new CustomEvent("cm:copied", { detail: b })); }
  catch { label.textContent = CM.ip; }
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
