package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import java.nio.file.Files;
import java.nio.file.Path;

public final class SmpConfig {
   public String kingdomsHost = "";
   public int kingdomsPort = 25566;
   public String storyHost = "";
   public int storyPort = 25565;
   public String sharedDataDir = "";
   public boolean requireStoryForKingdoms = false;
   public boolean protectPartyAndAllies = true;
   public boolean partyFriendlyFire = true;
   public boolean characterLook = true;
   public boolean sidebar = true;
   public boolean missionTitles = true;
   public boolean readyCheck = true;
   public boolean objectiveBar = true;
   public boolean campaign = false;
   public boolean campaignOffV2 = false;
   public int campaignActPauseSeconds = 240;
   public boolean botsAnswer = true;
   public boolean voice = true;
   public boolean voiceListen = true;
   public int voiceRange = 32;
   public int voiceListenRange = 24;
   public String voiceTtsUrl = "";
   public String voiceTtsKey = "";
   public String voiceTtsModel = "tts-1";
   public boolean voicePiper = true;
   public String voicePiperUrl = "";
   public String voicePiperVoice = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/libritts_r/medium/en_US-libritts_r-medium.onnx";
   public String voiceSttUrl = "";
   public String voiceSttKey = "";
   public String voiceSttModel = "whisper-1";
   public String localModelUrl = "auto";
   public String localModelName = "";
   public String localModelKey = "";
   public boolean localModelChat = true;
   public boolean localModelDirector = true;
   public int armyPerExtraPlayer = 5;
   public int armyPercent = 75;
   public int soldiersPerSide = 12;
   public int activeSoldiers = 16;
   public boolean allowArenaDuels = true;
   public boolean saveParties = true;
   public boolean resourcePack = true;
   public boolean resourcePackRequired = true;
   public String resourcePackHost = "";
   public int resourcePackPort = 25599;
   public String resourcePackUrl = "";
   public int playerSlots = 0;
   public int blastRegenSeconds = 300;
   public int directorMcpPort = 25590;
   public String directorMcpToken = "";
   public boolean directorMcpTunnel = true;
   public String directorBrainKey = "";
   public String directorBrainModel = "claude-opus-5-5";
   public int directorBrainSeconds = 30;
   public String directorBrainEffort = "medium";
   public boolean directorAllowCommands = true;
   public int bossExtraTotemsPerPlayer = 1;
   public int bossExtraTotemsMax = 6;
   public boolean autoUpdate = true;
   public String updateRepo = "Rayanboonty/3Dmodel";
   public boolean updatePrereleases = false;
   public String updateToken = "";
   public String discordWebhook = "";
   public int backupsToKeep = 20;
   public boolean essentials = true;
   public int maxHomes = 3;
   public int teleportDelay = 3;
   public int teleportCooldown = 5;
   public int combatTagSeconds = 10;
   public int tpaTimeout = 60;
   public int afkMinutes = 5;
   public boolean protectBuilds = true;
   public int menuClickCooldownMs = 250;
   public String mapResetWorld = "world";
   public int mapResetDays = 0;
   public int kitCooldownMinutes = 3;
   public int weaponCooldownSeconds = 20;
   public int orbitalPower = 6;
   public boolean smpCannonsBreakBlocks = false;
   public int warArmySize = 5;
   public int warMinutes = 10;
   public int citizenBots = 2;
   public int roamerBots = 1;
   public boolean alwaysOnBot = true;
   public String alwaysOnBotName = "AlwaysOn";
   public boolean memoryWatchdog = true;
   public boolean roleEvents = true;
   public boolean localModelBundled = true;
   public String localModelBundledUrl = "https://huggingface.co/bartowski/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf";
   public int localModelBundledPort = 25591;
   public int localModelThreads = 2;
   public boolean pregen = true;
   public boolean pregenAlways = false;
   /** true: anyone may join while the world is still generating/pasting builds (ops always can). */
   public boolean joinDuringBuild = false;
   public int pregenSpawnRadius = 384;
   public boolean realBuilds = true;
   public boolean nullCaptures = true;
   public boolean warMarch = true;
   public int warMarchDistance = 140;
   public double nullCapturesPerHour = 0.5;
   public int nullCaptureCooldownMinutes = 90;
   public int nullCaptureTalkSeconds = 150;
   public boolean nullCaptureTakesPearls = true;
   public String realBuildsFile = "config/unstablesmp/UnstableSMP-builds.zip";
   public String realBuildsSkip = "";
   public boolean realBuildsBlendKingdoms = true;
   public int realBuildsBlend = 24;
   public int realBuildsMsPerTick = 35;
   /** Most bots the FFA events may have alive at once (wars need 12+, the big 1000-vs-1000 wars 20+ on the field). */
   public int ffaMaxBots = 40;
   /** Turns on allow-flight: bots riding moved mounts (horses, ghasts) are otherwise kicked as "flying". */
   public boolean allowFlightForBots = true;
   public boolean botLootDrops = true;
   public boolean twinGuard = true;
   public int botBasesMax = 8;
   public java.util.List<String> removedCommands = new java.util.ArrayList<>(java.util.List.of("story", "flstory", "storymenu", "storyparty", "storytest", "storybeta", "beta", "chapter", "chapters", "campaign", "quest", "farlands", "replay", "retry", "skip", "pov", "laststand", "wave"));
   public boolean kingdomsMissionsOffV1 = false;
   public boolean minds = true;
   public int mindMaxBots = 30;
   public int mindThinkers = 4;
   public int mindThinkSeconds = 30;
   public int roleEventMinutes = 8;
   public int memoryWatchdogPercent = 90;
   public boolean roamersAttack = true;
   private static SmpConfig INSTANCE = new SmpConfig();
   private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();

   public static SmpConfig get() {
      return INSTANCE;
   }

   public static void load() {
      Path var0 = Path.of("config", "unstablesmp.json");

      try {
         if (Files.exists(var0)) {
            SmpConfig var1 = (SmpConfig)GSON.fromJson(Files.readString(var0), SmpConfig.class);
            if (var1 != null) {
               INSTANCE = var1;
            }
         }

         INSTANCE.clamp();
         Files.createDirectories(var0.getParent());
         Files.writeString(var0, GSON.toJson(INSTANCE));
      } catch (Exception var2) {
         UnstableSmp.LOG.warn("Could not read {}: {} - fix the file and /smpadmin reload. Using the previous settings.", var0, var2.toString());
      }
   }

   public static void save() {
      Path var0 = Path.of("config", "unstablesmp.json");

      try {
         INSTANCE.clamp();
         Files.createDirectories(var0.getParent());
         Files.writeString(var0, GSON.toJson(INSTANCE));
      } catch (Exception var2) {
         UnstableSmp.LOG.warn("Could not save {}: {}", var0, var2.toString());
      }
   }

   void clamp() {
      this.armyPercent = Math.max(25, Math.min(100, this.armyPercent));
      this.soldiersPerSide = Math.max(4, Math.min(20, this.soldiersPerSide));
      this.activeSoldiers = Math.max(4, Math.min(24, this.activeSoldiers));
      this.armyPerExtraPlayer = Math.max(0, Math.min(25, this.armyPerExtraPlayer));
      this.bossExtraTotemsPerPlayer = Math.max(0, Math.min(5, this.bossExtraTotemsPerPlayer));
      this.bossExtraTotemsMax = Math.max(0, Math.min(20, this.bossExtraTotemsMax));
      this.backupsToKeep = Math.max(1, Math.min(200, this.backupsToKeep));
      this.maxHomes = Math.max(0, Math.min(50, this.maxHomes));
      this.teleportDelay = Math.max(0, Math.min(30, this.teleportDelay));
      this.teleportCooldown = Math.max(0, Math.min(600, this.teleportCooldown));
      this.combatTagSeconds = Math.max(0, Math.min(120, this.combatTagSeconds));
      this.tpaTimeout = Math.max(10, Math.min(600, this.tpaTimeout));
      this.afkMinutes = Math.max(0, Math.min(120, this.afkMinutes));
      this.menuClickCooldownMs = Math.max(0, Math.min(2000, this.menuClickCooldownMs));
      this.mapResetDays = Math.max(0, Math.min(365, this.mapResetDays));
      this.kitCooldownMinutes = Math.max(0, Math.min(1440, this.kitCooldownMinutes));
      this.weaponCooldownSeconds = Math.max(1, Math.min(600, this.weaponCooldownSeconds));
      this.orbitalPower = Math.max(1, Math.min(12, this.orbitalPower));
      this.warArmySize = Math.max(0, Math.min(10, this.warArmySize));
      this.warMinutes = Math.max(1, Math.min(60, this.warMinutes));
      this.citizenBots = Math.max(0, Math.min(5, this.citizenBots));
      this.roamerBots = Math.max(0, Math.min(2, this.roamerBots));
      if (this.alwaysOnBotName == null || this.alwaysOnBotName.isBlank()) {
         this.alwaysOnBotName = "AlwaysOn";
      }

      if (this.voicePiperVoice == null || this.voicePiperVoice.isBlank() || this.voicePiperVoice.endsWith("en_US-ryan-medium.onnx")) {
         this.voicePiperVoice = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/libritts_r/medium/en_US-libritts_r-medium.onnx";
      }

      if (!this.campaignOffV2) {
         this.campaignOffV2 = true;
         this.campaign = false;
      }

      // with Groq set up, voice recognition uses Groq's Whisper too: much faster and far more accurate than Vosk
      if (this.localModelUrl != null && this.localModelUrl.toLowerCase(java.util.Locale.ROOT).contains("groq") && (this.voiceSttUrl == null || this.voiceSttUrl.isBlank())) {
         this.voiceSttUrl = "https://api.groq.com/openai/v1/audio/transcriptions";
         this.voiceSttModel = "whisper-large-v3-turbo";
         if (this.voiceSttKey == null || this.voiceSttKey.isBlank()) this.voiceSttKey = this.localModelKey;
      }
      if (this.localModelUrl != null && this.localModelUrl.toLowerCase(java.util.Locale.ROOT).contains("groq") && this.directorBrainSeconds < 120) {
         this.directorBrainSeconds = 120; // free hosted tiers have rate limits
      }

      if (this.localModelBundledUrl == null || this.localModelBundledUrl.isBlank()) {
         this.localModelBundledUrl = "https://huggingface.co/bartowski/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf";
      }

      this.localModelBundledPort = Math.max(1024, Math.min(65535, this.localModelBundledPort));
      this.mindMaxBots = Math.max(0, Math.min(80, this.mindMaxBots));
      this.mindThinkers = Math.max(0, Math.min(12, this.mindThinkers));
      this.mindThinkSeconds = Math.max(10, Math.min(600, this.mindThinkSeconds));
      this.roleEventMinutes = Math.max(3, Math.min(60, this.roleEventMinutes));
      this.memoryWatchdogPercent = Math.max(60, Math.min(98, this.memoryWatchdogPercent));
      if (this.mapResetWorld == null || this.mapResetWorld.isBlank()) {
         this.mapResetWorld = "world";
      }

      if (this.updateRepo == null) {
         this.updateRepo = "";
      }

      if (this.discordWebhook == null) {
         this.discordWebhook = "";
      }

      if (this.kingdomsHost == null) {
         this.kingdomsHost = "";
      }

      if (this.storyHost == null) {
         this.storyHost = "";
      }

      if (this.sharedDataDir == null) {
         this.sharedDataDir = "";
      }
   }
}
