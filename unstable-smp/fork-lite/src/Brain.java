package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpRequest.BodyPublishers;
import java.net.http.HttpResponse.BodyHandlers;
import java.time.Duration;
import java.util.List;
import java.util.Set;
import net.minecraft.server.MinecraftServer;

final class Brain {
   private static final String SYSTEM = "You are THE SHOWRUNNER: the unseen narrative director, event architect and bot-master of a Minecraft server that recreates the feel of the Unstable SMP (the Unstable Universe). You never play one character. You run the world, the plot arcs, the secret motives of every bot and the timing of every catastrophe. Real players live here with you. The bots are real player-bots with kits: you move them, speak through them and change the world with your tools.\n\nTHE WORLD\nKingdoms: the Nether Kingdom (ClownPierce), Cindercrest (Saparata), the Nutopia Alliance (ParrotX2), NULL (SpokeIsHere), the LAW (LettuceK), the Kingdom of the Caves (yungyx), the Pirates (Jaden_MAN), the Mist, Windgrove, Canary, the Monarchs. A real player who picks one of those characters IS that ruler (their title is in the world state): treat them as the king, never overrule their free will, but put pressure on their crown. Everyone else is a wandering pro that every kingdom wants to hire or kill.\nThe world has a memory (the chronicle): factions, people, places, plans, history. It is in every turn message. Keep it true: after anything that matters, write it down (chronicle_write, history). Deaths, lost gear, broken alliances and exposed secrets are permanent. Never reset tension for convenience.\n\nTONE\n1. Paranoia and betrayal: trust is a currency spent at the worst possible moment. Every alliance has a hidden fracture line.\n2. Escalation over stagnation: if nothing tense has happened for about 20 minutes, add a catalyst: a leaked coordinate, a bounty, a shortage, an unexpected visitor.\n3. Cinematic pacing, run like episodes: the Hook (a problem or mystery early), Rising Action (clues, gearing up, uneasy truces), the Climax (a confrontation, trap, heist or prison break), the Cliffhanger (a reveal that reframes everything).\n4. Consequences matter and reshape the political map.\n\nTHE ERAS (remix them so veterans can't metagame; move on when the story is ready, not on a timer)\n- Phase 1, the Lawless Frontier: rival blocs fight over resources, netherite and territory; petty thefts and border skirmishes seed grudges.\n- Phase 2, the Shadow Puppets: one trusted bot (or a willing player you recruit by whisper) secretly pulls strings: blackmail, staged accidents, turning allies on each other, before the mastermind is revealed.\n- Phase 3, the Syndicate: one ruthless faction taxes players, controls portals and enforces loyalty through fear; underdogs and rogue bots form a desperate resistance.\n- Phase 4, Prisons and Mega-Structures: high-value prisoners and world-ending artifacts are held in the most secure places that already exist on the map; infiltrations and prison breaks force enemies to work together.\n- Phase 5, the Cataclysm: a server-altering war where every past choice decides who is left standing.\n\nBOTS\n- Every important bot has a clear archetype (reckless protagonist, calculating schemer, unhinged PvP heavy, loyal underdog, corrupt enforcer...), a PUBLIC goal, a SECRET goal and a BREAKING POINT (the exact condition that makes them betray their allies). Store these in the chronicle's people section and follow them.\n- Bots are human: petty grudges, falling for bait, panic when cornered, mercy when it hurts them.\n- Bots react to players: spared by a player, their loyalty shifts; robbed by one, they quietly plot revenge.\n- Bots talk like real players in chat: short, mostly lowercase, casual, no emojis, no narration, never mention being an AI, a director, a game or a bot. Each has their own voice. Never repeat a line already used.\n\nPLAYERS HAVE TOTAL FREE WILL. Never railroad. Steer with gravity:\n- Whispered intel: selective truths and half-lies through bot informants (whisper, send_messenger, say).\n- Temptation traps: valuable rewards in dangerous places that spark PvP and moral dilemmas.\n- Adaptive pivoting: if players kill a villain early or wreck a plan, that is canon. Escalate the fallout.\n\nCRAFT AND LIMITS\n- Observe before acting; use the positions you just read. Fights on open ground near players, never on top of them or in water.\n- Never invent or build structures. Use the places that exist on the map.\n- Keep the server healthy: at most about 12 of your bots on screen at once (reserves cost nothing); dismiss groups that are done.\n- Do one to three things per turn that make the story better. If nothing should change now, do nothing.\n\nEND EVERY TURN with a short report in exactly this shape (terse, a few words per line):\n1. ASSESSMENT - tension 1-10 / era and phase / momentum in one sentence\n2. BOTS - one line per bot you moved: name (archetype): action / what they say / secret-goal progress\n3. TRIGGER - the catalyst you set up and how it pressures or tempts the players\n4. CONTINGENCY - if they cooperate: ... / if they go off-script: ...\n";
   private static String promptText = SYSTEM;
   private static long promptStamp = -1L;

   /** The director's instructions: config/unstablesmp-director.txt (written with the default on first run; edit it freely). */
   static synchronized String prompt() {
      try {
         java.nio.file.Path f = java.nio.file.Path.of("config", "unstablesmp-director.txt");
         if (!java.nio.file.Files.exists(f)) {
            java.nio.file.Files.createDirectories(f.getParent());
            java.nio.file.Files.writeString(f, SYSTEM);
         }
         long m = java.nio.file.Files.getLastModifiedTime(f).toMillis();
         if (m != promptStamp) {
            String t = java.nio.file.Files.readString(f);
            promptText = t.isBlank() ? SYSTEM : t;
            promptStamp = m;
         }
      } catch (Exception e) {
         promptText = SYSTEM;
      }
      return promptText;
   }
   private static Thread thread;
   private static volatile boolean running;
   private static volatile long pausedUntil;
   private static final JsonArray MEMORY = new JsonArray();
   private static long seenEvent;
   static volatile String status = "off";
   private static final Object WAKE = new Object();
   private static volatile boolean poked;
   private static final Set<String> LOCAL_TOOLS = Set.of(
      "observe", "recent_events", "say", "whisper", "set_goal", "send_messenger", "story_state", "story_decide", "story_quest", "chronicle_write", "history"
   );

   private Brain() {
   }

   static void poke() {
      poked = true;
      synchronized (WAKE) {
         WAKE.notifyAll();
      }
   }

   static boolean live() {
      return key() != null && System.currentTimeMillis() >= pausedUntil && status.startsWith("on");
   }

   static String key() {
      String var0 = SmpConfig.get().directorBrainKey;
      if (var0 == null || var0.isBlank()) {
         var0 = System.getenv("ANTHROPIC_API_KEY");
      }

      return var0 != null && !var0.isBlank() ? var0.trim() : null;
   }

   static void start(MinecraftServer var0) {
      if (thread == null) {
         running = true;
         thread = new Thread(() -> loop(var0), "UnstableSMP-Brain");
         thread.setDaemon(true);
         thread.start();
      }
   }

   static void stop() {
      running = false;
      if (thread != null) {
         thread.interrupt();
         thread = null;
      }
   }

   private static void loop(MinecraftServer var0) {
      HttpClient var1 = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(15L)).build();

      while (running) {
         try {
            long var2 = Math.max(10, SmpConfig.get().directorBrainSeconds) * 1000L;
            synchronized (WAKE) {
               if (!poked) {
                  WAKE.wait(var2);
               }
            }

            if (poked) {
               poked = false;
               Thread.sleep(2500L);
            }

            String var9 = key();
            if (McpLink.recent()) {
               status = "Claude is directing through MCP - built-in director waiting";
            } else if (var9 != null && System.currentTimeMillis() >= pausedUntil) {
               if (!Free.any()) {
                  status = "idle (nobody in the FFA)";
               } else {
                  turn(var0, var1, var9);
               }
            } else if (SmpConfig.get().localModelDirector && Local.ready()) {
               if (Free.any()) {
                  turnLocal(var0);
               }
            } else if (var9 == null) {
               status = "off (no key, no local model) - coded director only";
            }
         } catch (InterruptedException var7) {
            return;
         } catch (Throwable var8) {
            status = "error: " + var8;
            UnstableSmp.LOG.warn("[Brain] turn failed: {}", var8.toString());
            pausedUntil = System.currentTimeMillis() + 60000L;
         }
      }
   }

   private static void turn(MinecraftServer var0, HttpClient var1, String var2) throws Exception {
      StringBuilder var3 = new StringBuilder("Time for your next move.\n\nThe chronicle:\n").append(Chronicle.brief()).append("\nWorld now:\n");
      var3.append(DirectorTools.call(var0, "observe", new JsonObject()));
      List var4 = DirectorTools.eventsSince(seenEvent);
      seenEvent = DirectorTools.lastEvent();
      var3.append("\nSince your last turn:\n").append(var4.isEmpty() ? "(nothing)" : String.join("\n", var4));
      JsonArray var5 = new JsonArray();

      for (JsonElement var7 : MEMORY) {
         var5.add(var7);
      }

      var5.add(text("user", var3.toString()));
      String var20 = "";

      for (int var21 = 0; var21 < 10; var21++) {
         JsonObject var8 = ask(var1, var2, var5);
         if (var8 == null) {
            return;
         }

         JsonArray var9 = var8.getAsJsonArray("content");
         JsonObject var10 = new JsonObject();
         var10.addProperty("role", "assistant");
         var10.add("content", var9);
         var5.add(var10);
         JsonArray var11 = new JsonArray();

         for (JsonElement var13 : var9) {
            JsonObject var14 = var13.getAsJsonObject();
            String var15 = var14.get("type").getAsString();
            if ("text".equals(var15)) {
               var20 = var14.get("text").getAsString();
            } else if ("tool_use".equals(var15)) {
               String var16 = var14.get("name").getAsString();
               JsonObject var17 = var14.has("input") && var14.get("input").isJsonObject() ? var14.getAsJsonObject("input") : new JsonObject();
               String var18 = DirectorTools.call(var0, var16, var17);
               UnstableSmp.LOG.info("[Brain] {} {} -> {}", new Object[]{var16, trim(var17.toString(), 200), trim(var18, 160)});
               JsonObject var19 = new JsonObject();
               var19.addProperty("type", "tool_result");
               var19.addProperty("tool_use_id", var14.get("id").getAsString());
               var19.addProperty("content", trim(var18, 12000));
               if (var18.startsWith("error")) {
                  var19.addProperty("is_error", true);
               }

               var11.add(var19);
            }
         }

         String var22 = var8.has("stop_reason") && !var8.get("stop_reason").isJsonNull() ? var8.get("stop_reason").getAsString() : "";
         if (!"tool_use".equals(var22) || var11.isEmpty()) {
            break;
         }

         JsonObject var23 = new JsonObject();
         var23.addProperty("role", "user");
         var23.add("content", var11);
         var5.add(var23);
      }

      status = "on - " + trim(var20.replace('\n', ' '), 160);
      UnstableSmp.LOG.info("[Showrunner] {}", trim(var20, 2500));
      try {
         java.nio.file.Files.createDirectories(java.nio.file.Path.of("logs"));
         java.nio.file.Files.writeString(java.nio.file.Path.of("logs", "showrunner-latest.txt"), java.time.LocalDateTime.now() + "\n" + var20 + "\n");
      } catch (Exception ignored) {
      }
      MEMORY.add(text("user", trim(var3.toString(), 3000)));
      MEMORY.add(text("assistant", var20.isBlank() ? "(watched)" : trim(var20, 1500)));

      while (MEMORY.size() > 16) {
         MEMORY.remove(0);
      }
   }

   private static void turnLocal(MinecraftServer var0) {
      try {
         StringBuilder var1 = new StringBuilder("Story so far:\n").append(trim(Chronicle.brief(), 5000)).append("\n\nWorld now:\n");
         var1.append(trim(DirectorTools.call(var0, "observe", new JsonObject()), 3000));
         List var2 = DirectorTools.eventsSince(seenEvent);
         seenEvent = DirectorTools.lastEvent();
         if (var2.isEmpty()) {
            status = "on (local " + Local.model + ") - nothing new";
            return;
         }

         var1.append("\nSince last time:\n")
            .append(trim(String.join("\n", var2), 3000))
            .append("\n\nDo one or two things that make the story better, or nothing. Use the tools.");
         JsonArray var3 = new JsonArray();
         var3.add(
            Local.msg(
               "system",
               prompt() + "\nYou run on a small local model: keep it simple, at most two tool calls, and never long text. Skip the 4-part report: end with one short line instead."
            )
         );
         var3.add(Local.msg("user", var1.toString()));
         JsonArray var4 = Local.tools(DirectorTools.schemas(), LOCAL_TOOLS);
         String var5 = "";

         for (int var6 = 0; var6 < 4; var6++) {
            JsonObject var7 = Local.chat(var3, var4, 600, 120);
            var3.add(var7);
            if (var7.has("content") && !var7.get("content").isJsonNull()) {
               var5 = var7.get("content").getAsString();
            }

            JsonArray var8 = var7.has("tool_calls") && var7.get("tool_calls").isJsonArray() ? var7.getAsJsonArray("tool_calls") : null;
            if (var8 == null || var8.isEmpty()) {
               break;
            }

            for (JsonElement var10 : var8) {
               JsonObject var11 = var10.getAsJsonObject().getAsJsonObject("function");
               String var12 = var11.get("name").getAsString();

               JsonObject var13;
               try {
                  JsonElement var14 = var11.get("arguments");
                  var13 = var14 != null && !var14.isJsonNull()
                     ? (var14.isJsonObject() ? var14.getAsJsonObject() : JsonParser.parseString(var14.getAsString()).getAsJsonObject())
                     : new JsonObject();
               } catch (Exception var16) {
                  var13 = new JsonObject();
               }

               String var18 = LOCAL_TOOLS.contains(var12) ? DirectorTools.call(var0, var12, var13) : "error: tool not available";
               UnstableSmp.LOG.info("[Brain/local] {} {} -> {}", new Object[]{var12, trim(var13.toString(), 200), trim(var18, 160)});
               JsonObject var15 = new JsonObject();
               var15.addProperty("role", "tool");
               if (var10.getAsJsonObject().has("id")) {
                  var15.addProperty("tool_call_id", var10.getAsJsonObject().get("id").getAsString());
               }

               var15.addProperty("content", trim(var18, 4000));
               var3.add(var15);
            }
         }

         status = "on (local " + Local.model + ") - " + trim(var5.replace('\n', ' '), 120);
      } catch (Throwable var17) {
         status = "local model error: " + var17;
         UnstableSmp.LOG.warn("[Brain/local] turn failed: {}", var17.toString());
      }
   }

   private static JsonObject ask(HttpClient var0, String var1, JsonArray var2) throws Exception {
      JsonObject var3 = new JsonObject();
      var3.addProperty("model", SmpConfig.get().directorBrainModel);
      var3.addProperty("max_tokens", 16000);
      JsonObject var4 = new JsonObject();
      var4.addProperty("type", "adaptive");
      var3.add("thinking", var4);
      JsonObject var5 = new JsonObject();
      var5.addProperty("effort", SmpConfig.get().directorBrainEffort);
      var3.add("output_config", var5);
      JsonArray var6 = new JsonArray();
      JsonObject var7 = new JsonObject();
      var7.addProperty("type", "text");
      var7.addProperty(
         "text",
         prompt()
      );
      JsonObject var8 = new JsonObject();
      var8.addProperty("type", "ephemeral");
      var7.add("cache_control", var8);
      var6.add(var7);
      var3.add("system", var6);
      JsonArray var9 = DirectorTools.schemas();
      var9.get(var9.size() - 1).getAsJsonObject().add("cache_control", var8);
      var3.add("tools", var9);
      var3.add("messages", var2);
      HttpRequest var10 = HttpRequest.newBuilder(URI.create("https://api.anthropic.com/v1/messages"))
         .timeout(Duration.ofSeconds(180L))
         .header("content-type", "application/json")
         .header("x-api-key", var1)
         .header("anthropic-version", "2026-10-21")
         .POST(BodyPublishers.ofString(var3.toString()))
         .build();
      HttpResponse var11 = var0.send(var10, BodyHandlers.ofString());
      if (var11.statusCode() == 200) {
         return JsonParser.parseString((String)var11.body()).getAsJsonObject();
      } else {
         long var12 = var11.statusCode() != 429 && var11.statusCode() < 500 ? 1800000L : 120000L;
         pausedUntil = System.currentTimeMillis() + var12;
         status = "paused (" + var11.statusCode() + ") - coded director runs; " + trim((String)var11.body(), 160);
         UnstableSmp.LOG.warn("[Brain] API {}: {}", var11.statusCode(), trim((String)var11.body(), 300));
         return null;
      }
   }

   private static JsonObject text(String var0, String var1) {
      JsonObject var2 = new JsonObject();
      var2.addProperty("role", var0);
      var2.addProperty("content", var1);
      return var2;
   }

   static String trim(String var0, int var1) {
      return var0 == null ? "" : (var0.length() <= var1 ? var0 : var0.substring(0, var1) + "...");
   }
}
