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
            String var2 = SmpConfig.get().localModelName.trim();
            if (var2.isEmpty() && var0.contains("api.groq.com")) {
               var2 = "llama-3.3-70b-versatile";
            }
            JsonArray var3 = JsonParser.parseString((String)var1.body()).getAsJsonObject().getAsJsonArray("data");
            if (!var2.isEmpty()) {
               return var2;
            } else if (var3 != null && !var3.isEmpty()) {
               String var4 = null;
               int var5 = -1;

               for (JsonElement var7 : var3) {
                  String var8 = var7.getAsJsonObject().get("id").getAsString();
                  String var9 = var8.toLowerCase(Locale.ROOT);
                  if (!var9.contains("embed") && !var9.contains("whisper") && !var9.contains("tts") && !var9.contains("rerank")) {
                     int var10 = !var9.contains("qwen")
                           && !var9.contains("llama3")
                           && !var9.contains("llama-3")
                           && !var9.contains("gemma")
                           && !var9.contains("mistral")
                           && !var9.contains("phi")
                        ? 1
                        : 2;
                     if (var10 > var5) {
                        var5 = var10;
                        var4 = var8;
                     }
                  }
               }

               return var4;
            } else {
               return null;
            }
         }
      } catch (Exception var11) {
         return null;
      }
   }

   private static java.net.http.HttpRequest.Builder auth(java.net.http.HttpRequest.Builder var0) {
      String var1 = SmpConfig.get().localModelKey;
      return var1 != null && !var1.isBlank() ? var0.header("authorization", "Bearer " + var1.trim()) : var0;
   }

   static JsonObject chat(JsonArray var0, JsonArray var1, int var2, int var3) throws Exception {
      String var4 = base;
      String var5 = model;
      if (var4 != null && var5 != null) {
         JsonObject var6 = new JsonObject();
         var6.addProperty("model", var5);
         var6.add("messages", var0);
         var6.addProperty("max_tokens", var2);
         var6.addProperty("temperature", 0.8);
         var6.addProperty("stream", false);
         if (var1 != null && !var1.isEmpty()) {
            var6.add("tools", var1);
         }

         HttpResponse var7 = HTTP.send(
            auth(
                  HttpRequest.newBuilder(URI.create(var4 + "/chat/completions"))
                     .timeout(Duration.ofSeconds(var3))
                     .header("content-type", "application/json")
                     .POST(BodyPublishers.ofString(var6.toString()))
               )
               .build(),
            BodyHandlers.ofString()
         );
         if (var7.statusCode() == 200) {
            return JsonParser.parseString((String)var7.body()).getAsJsonObject().getAsJsonArray("choices").get(0).getAsJsonObject().getAsJsonObject("message");
         } else {
            if (var7.statusCode() == 404 || var7.statusCode() >= 500) {
               nextProbe = 0L;
            }

            throw new IllegalStateException("local model HTTP " + var7.statusCode() + ": " + Brain.trim((String)var7.body(), 200));
         }
      } else {
         throw new IllegalStateException("no local model");
      }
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
