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
import java.util.Locale;
import java.util.Set;

final class Local {
   private static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3L)).build();
   static volatile String base;
   static volatile String model;
   static volatile String status = "not looked for yet";
   private static volatile long nextProbe;
   private static volatile boolean probing;
   // every chat model the server offers (best first), and models resting after a rate limit
   static final java.util.List<String> LIVE = new java.util.concurrent.CopyOnWriteArrayList<>();
   private static final java.util.Map<String, Long> REST = new java.util.concurrent.ConcurrentHashMap<>();
   private static final String[] PREFER = {
      "qwen/qwen3.8-27b", "openai/gpt-oss-120b", "qwen/qwen3-32b", "openai/gpt-oss-20b", "llama-3.3-70b-versatile",
      "moonshotai/kimi-k2-instruct", "meta-llama/llama-4-maverick-17b-128e-instruct", "llama-3.1-8b-instant"
   };

   private Local() {
   }

   static void reprobe() {
      nextProbe = 0L;
   }

   static boolean ready() {
      if (System.currentTimeMillis() >= nextProbe && !probing) {
         probing = true;
         Thread var0 = new Thread(Local::probe, "UnstableSMP-LocalModel");
         var0.setDaemon(true);
         var0.start();
      }

      return base != null && model != null;
   }

   static void probe() {
      try {
         String var0 = SmpConfig.get().localModelUrl.trim();
         if (var0.equalsIgnoreCase("groq")) {
            var0 = "https://api.groq.com/openai/v1";
         }
         if (var0.equalsIgnoreCase("off")) {
            base = null;
            status = "off";
         } else {
            String[] var1 = !var0.isEmpty() && !var0.equalsIgnoreCase("auto")
               ? new String[]{var0.replaceAll("/chat/completions/?$", "").replaceAll("/+$", "")}
               : new String[]{
                  LocalBrain.ready() ? LocalBrain.url() : "http://127.0.0.1:11434/v1",
                  "http://127.0.0.1:11434/v1",
                  "http://127.0.0.1:1234/v1",
                  "http://127.0.0.1:8080/v1",
                  "http://127.0.0.1:5001/v1",
                  "http://127.0.0.1:1337/v1",
                  "http://127.0.0.1:8000/v1"
               };

            for (String var5 : var1) {
               String var6 = models(var5);
               if (var6 != null) {
                  if (!var5.equals(base) || !var6.equals(model)) {
                     UnstableSmp.LOG.info("[Local] using local model {} at {}", var6, var5);
                  }

                  base = var5;
                  model = var6;
                  status = "ready: " + var6 + " at " + var5;
                  return;
               }
            }

            base = null;
            model = null;
            status = "none found (start Ollama or LM Studio, or set localModelUrl)";
         }
      } finally {
         nextProbe = System.currentTimeMillis() + (base == null ? 120000L : 600000L);
         probing = false;
      }
   }

   private static String models(String var0) {
      try {
         HttpResponse var1 = HTTP.send(
            auth(HttpRequest.newBuilder(URI.create(var0 + "/models")).timeout(Duration.ofSeconds(4L)).GET()).build(), BodyHandlers.ofString()
         );
         if (var1.statusCode() != 200) {
            return null;
         } else {
            String want = SmpConfig.get().localModelName.trim();
            JsonArray data = JsonParser.parseString((String)var1.body()).getAsJsonObject().getAsJsonArray("data");
            java.util.List<String> chat = new java.util.ArrayList<>();
            if (data != null) {
               for (JsonElement e : data) {
                  String id = e.getAsJsonObject().get("id").getAsString();
                  String l = id.toLowerCase(Locale.ROOT);
                  if (l.contains("embed") || l.contains("whisper") || l.contains("tts") || l.contains("rerank") || l.contains("orpheus")
                     || l.contains("guard") || l.contains("allam") || l.contains("distil")) continue;
                  chat.add(id);
               }
            }
            chat.sort(java.util.Comparator.comparingInt(Local::rank));
            LIVE.clear();
            LIVE.addAll(chat);
            if (!want.isEmpty()) {
               if (chat.isEmpty() || chat.contains(want)) {
                  if (chat.contains(want)) {
                     LIVE.remove(want);
                     LIVE.add(0, want);
                  }
                  return want;
               }
               UnstableSmp.LOG.warn("[Local] model '{}' is not offered by {} any more - using {} instead (set localModelName to \"\" to always pick automatically)", want, var0, chat.get(0));
            }
            return chat.isEmpty() ? null : chat.get(0);
         }
      } catch (Exception var11) {
         return null;
      }
   }

   private static int rank(String id) {
      for (int i = 0; i < PREFER.length; i++) if (PREFER[i].equalsIgnoreCase(id)) return i;
      String l = id.toLowerCase(Locale.ROOT);
      return l.contains("qwen") || l.contains("llama") || l.contains("gemma") || l.contains("mistral") || l.contains("gpt") ? 50 : 80;
   }

   /** The models to try, in order: the chosen one first, skipping any that is resting after a rate limit. */
   private static java.util.List<String> order() {
      java.util.List<String> o = new java.util.ArrayList<>();
      long now = System.currentTimeMillis();
      String m = model;
      if (m != null && REST.getOrDefault(m, 0L) <= now) o.add(m);
      for (String x : LIVE) if (!o.contains(x) && REST.getOrDefault(x, 0L) <= now) o.add(x);
      return o;
   }

   private static java.net.http.HttpRequest.Builder auth(java.net.http.HttpRequest.Builder var0) {
      String var1 = SmpConfig.get().localModelKey;
      return var1 != null && !var1.isBlank() ? var0.header("authorization", "Bearer " + var1.trim()) : var0;
   }

   static JsonObject chat(JsonArray var0, JsonArray var1, int var2, int var3) throws Exception {
      return chat(var0, var1, var2, var3, false, 0.8);
   }

   static JsonObject chat(JsonArray messages, JsonArray tools, int maxTokens, int timeout, boolean json, double temperature) throws Exception {
      String b = base;
      if (b == null || model == null) throw new IllegalStateException("no local model");
      Exception last = null;
      int tries = 0;
      for (String m : order()) {
         if (tries++ >= 3) break;
         JsonObject q = new JsonObject();
         q.addProperty("model", m);
         q.add("messages", messages);
         q.addProperty("max_tokens", maxTokens + (m.contains("gpt-oss") ? 250 : 0));
         q.addProperty("temperature", temperature);
         q.addProperty("stream", false);
         if (m.contains("gpt-oss")) {
            q.addProperty("reasoning_effort", "low");
            if (b.contains("groq")) q.addProperty("include_reasoning", false);
         }
         if (json) {
            JsonObject rf = new JsonObject();
            rf.addProperty("type", "json_object");
            q.add("response_format", rf);
         }
         if (tools != null && !tools.isEmpty()) q.add("tools", tools);
         HttpResponse<String> r = HTTP.send(
            auth(HttpRequest.newBuilder(URI.create(b + "/chat/completions"))
                  .timeout(Duration.ofSeconds(timeout))
                  .header("content-type", "application/json")
                  .header("user-agent", "UnstableSMP")
                  .POST(BodyPublishers.ofString(q.toString())))
               .build(),
            BodyHandlers.ofString()
         );
         int c = r.statusCode();
         if (c == 200) {
            if (!m.equals(model)) UnstableSmp.LOG.info("[Local] answered by {} ({} is resting)", m, model);
            return JsonParser.parseString(r.body()).getAsJsonObject().getAsJsonArray("choices").get(0).getAsJsonObject().getAsJsonObject("message");
         }
         last = new IllegalStateException("model " + m + " HTTP " + c + ": " + Brain.trim(r.body(), 200));
         if (c == 429) {
            long wait = 60000L;
            try {
               wait = (long) (Double.parseDouble(r.headers().firstValue("retry-after").orElse("60")) * 1000);
            } catch (Exception ignored) {
            }
            REST.put(m, System.currentTimeMillis() + Math.max(5000L, wait));
            UnstableSmp.LOG.info("[Local] {} hit its rate limit, resting {}s - trying the next model", m, Math.max(5, wait / 1000));
         } else if (c == 404 || c == 400 && r.body().contains("model")) {
            REST.put(m, System.currentTimeMillis() + 3600000L);
            LIVE.remove(m);
            nextProbe = 0L;
            UnstableSmp.LOG.warn("[Local] {} is gone ({}), switching model", m, Brain.trim(r.body(), 120));
         } else if (c >= 500) {
            REST.put(m, System.currentTimeMillis() + 20000L);
         } else {
            throw last; // a bad request: another model won't fix it
         }
      }
      throw last != null ? last : new IllegalStateException("every model is resting after rate limits");
   }

   static String line(String var0, String var1) throws Exception {
      JsonArray var2 = new JsonArray();
      var2.add(msg("system", var0));
      var2.add(msg("user", var1));
      JsonObject var3 = chat(var2, null, 120, 40);
      String var4 = var3.has("content") && !var3.get("content").isJsonNull() ? var3.get("content").getAsString() : "";
      return var4.replaceAll("(?s)<think>.*?</think>", "").trim();
   }

   static JsonObject msg(String var0, String var1) {
      JsonObject var2 = new JsonObject();
      var2.addProperty("role", var0);
      var2.addProperty("content", var1);
      return var2;
   }

   static JsonArray tools(JsonArray var0, Set<String> var1) {
      JsonArray var2 = new JsonArray();

      for (JsonElement var4 : var0) {
         JsonObject var5 = var4.getAsJsonObject();
         String var6 = var5.get("name").getAsString();
         if (var1 == null || var1.contains(var6)) {
            JsonObject var7 = new JsonObject();
            var7.addProperty("name", var6);
            var7.addProperty("description", var5.get("description").getAsString());
            var7.add("parameters", var5.get("input_schema"));
            JsonObject var8 = new JsonObject();
            var8.addProperty("type", "function");
            var8.add("function", var7);
            var2.add(var8);
         }
      }

      return var2;
   }
}
