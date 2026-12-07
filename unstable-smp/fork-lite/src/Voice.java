package dev.unstablesmp;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpClient.Redirect;
import java.net.http.HttpRequest.BodyPublishers;
import java.net.http.HttpResponse.BodyHandlers;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.Map.Entry;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.ThreadPoolExecutor.DiscardOldestPolicy;
import java.util.zip.GZIPInputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.class_124;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

final class Voice {
   static final int RATE = 48000;
   static volatile Voice.Out out;
   static volatile String status = "voice chat mod not loaded";
   private static Path dir;
   private static MinecraftServer server;
   private static final HttpClient HTTP = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10L)).followRedirects(Redirect.NORMAL).build();
   private static final ExecutorService SPEAK = new ThreadPoolExecutor(
      1, 1, 0L, TimeUnit.SECONDS, new LinkedBlockingQueue<>(12), var0 -> daemon(var0, "UnstableSMP-TTS"), new DiscardOldestPolicy()
   );
   private static final ExecutorService HEAR = new ThreadPoolExecutor(
      1, 2, 30L, TimeUnit.SECONDS, new LinkedBlockingQueue<>(8), var0 -> daemon(var0, "UnstableSMP-STT"), new DiscardOldestPolicy()
   );
   private static final ExecutorService FETCH = new ThreadPoolExecutor(
      1, 1, 30L, TimeUnit.SECONDS, new LinkedBlockingQueue<>(), var0 -> daemon(var0, "UnstableSMP-VoiceDownload")
   );
   static final List<Voice.Tts> TTS = List.of(new Voice.HttpTts(), new Voice.PiperTts(), new Voice.EspeakTts(), new Voice.FreeTtsTier());
   private static final Map<String, Long> DOWN = new ConcurrentHashMap<>();
   static volatile Path piperExe;
   static volatile Path piperModel;
   static volatile int piperRate = 22050;
   static volatile int piperSpeakers = 1;
   static volatile String espeak;
   static volatile boolean espeakChecked;
   static volatile Set<UUID> NEAR = Set.of();
   private static final Map<UUID, Voice.Utter> UTTER = new ConcurrentHashMap<>();
   private static long ticks;
   static final List<Voice.Stt> STT = List.of(new Voice.HttpStt(), new VoiceTiers.VoskStt());

   private Voice() {
   }

   private static Thread daemon(Runnable var0, String var1) {
      Thread var2 = new Thread(var0, var1);
      var2.setDaemon(true);
      return var2;
   }

   static void start(MinecraftServer var0) {
      server = var0;
      dir = FabricLoader.getInstance().getConfigDir().resolve("unstablesmp").resolve("voice").toAbsolutePath().normalize();

      try {
         Files.createDirectories(dir);
      } catch (Exception var2) {
         UnstableSmp.LOG.warn("[Voice] cannot create {}: {}", dir, var2.toString());
      }

      if (SmpConfig.get().voice && SmpConfig.get().voicePiper) {
         FETCH.submit(Voice::preparePiper);
      }

      if (SmpConfig.get().voice && SmpConfig.get().voiceListen) {
         FETCH.submit(VoiceTiers::prepareVosk);
      }
   }

   static Path dir() {
      return dir;
   }

   static void say(MinecraftServer var0, String var1, String var2) {
      Voice.Out var3 = out;
      if (var3 != null && SmpConfig.get().voice && var2 != null && !var2.isBlank()) {
         class_3222 var4 = Director.bot(var0, var1);
         double var5 = SmpConfig.get().voiceRange;
         if (var4 != null && var3.anyone(var4, var5)) {
            String var7 = speakable(var2);
            if (!var7.isBlank()) {
               int var8 = Math.floorMod(var1.hashCode(), 64);
               SPEAK.submit(() -> {
                  short[] var6 = tts(var7, var8);
                  if (var6 != null && var6.length > 0) {
                     var0.execute(() -> {
                        class_3222 var5x = Director.bot(var0, var1);
                        if (var5x != null && out != null) {
                           out.play(var5x, var6, var5);
                        }
                     });
                  }
               });
            }
         }
      }
   }

   static String speakable(String var0) {
      String var1 = var0.replaceAll("§.", "").replaceAll("[<>\\[\\]*_~`#]", " ");
      var1 = var1.replaceAll("(?i)\\bgg\\b", "good game")
         .replaceAll("(?i)\\bwtf\\b", "what the")
         .replaceAll("(?i)\\blol\\b", "ha")
         .replaceAll("(?i)\\bu\\b", "you")
         .replaceAll("(?i)\\bur\\b", "your")
         .replaceAll("(?i)\\bidk\\b", "I don't know")
         .replaceAll("(?i)\\bty\\b", "thank you")
         .replaceAll("(?i)\\bpls\\b", "please")
         .replaceAll("(?i)\\bomw\\b", "on my way")
         .replaceAll("(?i)\\bnvm\\b", "never mind")
         .replaceAll("(?i)\\bbrb\\b", "be right back");
      var1 = var1.replaceAll("\\s+", " ").trim();
      return var1.length() > 240 ? var1.substring(0, 240) : var1;
   }

   static short[] tts(String var0, int var1) {
      for (Voice.Tts var3 : TTS) {
         if (var3.ready() && DOWN.getOrDefault(var3.name(), 0L) <= System.currentTimeMillis()) {
            try {
               short[] var4 = var3.make(var0, var1);
               if (var4 != null && var4.length > 0) {
                  status = "speaking with " + var3.name();
                  return var4;
               }
            } catch (Throwable var5) {
               DOWN.put(var3.name(), System.currentTimeMillis() + 600000L);
               UnstableSmp.LOG.warn("[Voice] {} failed, using the next voice for 10 minutes: {}", var3.name(), var5.toString());
            }
         }
      }

      return null;
   }

   static void preparePiper() {
      try {
         String var0 = System.getProperty("os.name").toLowerCase(Locale.ROOT);
         String var1 = System.getProperty("os.arch").toLowerCase(Locale.ROOT);
         boolean var2 = var1.contains("aarch64") || var1.contains("arm64");
         String var3 = var0.contains("win")
            ? "piper_windows_amd64.zip"
            : (
               var0.contains("mac")
                  ? (var2 ? "piper_macos_aarch64.tar.gz" : "piper_macos_x64.tar.gz")
                  : (var2 ? "piper_linux_aarch64.tar.gz" : "piper_linux_x86_64.tar.gz")
            );
         Path var4 = dir.resolve("piper");
         Path var5 = var4.resolve("piper").resolve(var0.contains("win") ? "piper.exe" : "piper");
         if (!Files.exists(var5)) {
            String var6 = SmpConfig.get().voicePiperUrl.isBlank()
               ? "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/" + var3
               : SmpConfig.get().voicePiperUrl;
            UnstableSmp.LOG.info("[Voice] downloading Piper ({}) for bot voices...", var3);
            byte[] var7 = get(var6);
            Files.createDirectories(var4);
            if (var3.endsWith(".zip")) {
               unzip(var7, var4);
            } else {
               untgz(var7, var4);
            }

            var5.toFile().setExecutable(true);
         }

         String vname = SmpConfig.get().voicePiperVoice;
         vname = vname.substring(vname.lastIndexOf('/') + 1).replaceAll("[^A-Za-z0-9._-]", "_");
         Path var11 = var4.resolve(vname);
         Path var12 = var4.resolve(vname + ".json");
         if (!Files.exists(var11) || !Files.exists(var12)) {
            String var8 = SmpConfig.get().voicePiperVoice;
            Files.write(var12, get(var8 + ".json"));
            Files.write(var11, get(var8));
         }

         try {
            com.google.gson.JsonObject vj = JsonParser.parseString(Files.readString(var12)).getAsJsonObject();
            piperRate = vj.getAsJsonObject("audio").get("sample_rate").getAsInt();
            piperSpeakers = vj.has("num_speakers") ? Math.max(1, vj.get("num_speakers").getAsInt()) : 1;
         } catch (Exception var9) {
         }

         piperModel = var11;
         piperExe = var5;
         UnstableSmp.LOG.info("[Voice] Piper ready ({} Hz)", piperRate);
      } catch (Throwable var10) {
         UnstableSmp.LOG.warn("[Voice] Piper not available ({}); bots use the next voice", var10.toString());
      }
   }

   static boolean wants(UUID var0) {
      return SmpConfig.get().voice && SmpConfig.get().voiceListen && NEAR.contains(var0);
   }

   static void heard(UUID var0, short[] var1) {
      Voice.Utter var2 = UTTER.computeIfAbsent(var0, var0x -> new Voice.Utter());
      synchronized (var2) {
         if (var2.pcm.size() < 1920000) {
            for (short var7 : var1) {
               var2.pcm.write(var7 & 255);
               var2.pcm.write(var7 >> 8 & 0xFF);
            }
         }

         var2.last = System.currentTimeMillis();
      }
   }

   static void tick(MinecraftServer var0) {
      if (out != null) {
         if (++ticks % 20L == 0L) {
            HashSet var1 = new HashSet();
            double var2 = SmpConfig.get().voiceListenRange;
            List<class_3222> var4 = var0.method_3760().method_14571();
            ArrayList<class_3222> var5 = new ArrayList<>();

            for (class_3222 var7 : var4) {
               if (Bots.isBot(var0, var7.method_7334().name())) {
                  var5.add(var7);
               }
            }

            for (class_3222 var17 : var4) {
               if (!var5.contains(var17)) {
                  for (class_3222 var9 : var5) {
                     if (var9.method_51469() == var17.method_51469() && var9.method_5858(var17) < var2 * var2) {
                        var1.add(var17.method_5667());
                        break;
                     }
                  }
               }
            }

            NEAR = var1;
         }

         long var12 = System.currentTimeMillis();

         for (Entry var13 : UTTER.entrySet()) {
            Voice.Utter var14 = (Voice.Utter)var13.getValue();
            byte[] var16 = null;
            synchronized (var14) {
               if (var14.pcm.size() > 0 && (var12 - var14.last > 750L || var14.pcm.size() >= 1440000)) {
                  var16 = var14.pcm.toByteArray();
                  var14.pcm.reset();
               }
            }

            if (var16 != null && var16.length >= 38400) {
               UUID var18 = (UUID)var13.getKey();
               byte[] var19 = var16;
               HEAR.submit(() -> transcribe(var0, var18, var19));
            }
         }
      }
   }

   private static void transcribe(MinecraftServer var0, UUID var1, byte[] var2) {
      String var3 = null;
      String var4 = null;
      boolean var5 = false;

      for (Voice.Stt var7 : STT) {
         if (var7.ready() && DOWN.getOrDefault(var7.name(), 0L) <= System.currentTimeMillis()) {
            var5 = true;

            try {
               var3 = var7.text(var2);
               var4 = var7.name();
               break;
            } catch (Throwable var9) {
               DOWN.put(var7.name(), System.currentTimeMillis() + 600000L);
               UnstableSmp.LOG.warn("[Voice] {} failed, using the next one for 10 minutes: {}", var7.name(), var9.toString());
            }
         }
      }

      String var10 = var3 == null ? null : var3.trim();
      boolean var11 = !var5;
      String var8 = var4;
      var0.execute(() -> {
         class_3222 var5x = var0.method_3760().method_14602(var1);
         if (var5x != null) {
            if (var11) {
               var5x.method_7353(Txt.text("Bots can't hear voice right now (no speech recognizer). Type in chat instead.", class_124.field_1080), true);
            } else if (var10 != null && !var10.isBlank() && var10.length() >= 2) {
               var5x.method_7353(Txt.text("\ud83c\udfa4 \"" + var10 + "\"", class_124.field_1080), true);
               UnstableSmp.LOG.info("[Voice] {} said ({}): {}", new Object[]{var5x.method_7334().name(), var8, var10});
               Talk.heard(var0, var5x, var10, true);
            }
         }
      });
   }

   static short[] pcm16(byte[] var0, ByteOrder var1) {
      ByteBuffer var2 = ByteBuffer.wrap(var0).order(var1);
      short[] var3 = new short[var0.length / 2];

      for (int var4 = 0; var4 < var3.length; var4++) {
         var3[var4] = var2.getShort();
      }

      return var3;
   }

   static short[] resample(short[] var0, double var1) {
      if (var0.length == 0) {
         return var0;
      } else {
         double var3 = var1 / 48000.0;
         int var5 = (int)(var0.length / var3);
         short[] var6 = new short[var5];

         for (int var7 = 0; var7 < var5; var7++) {
            double var8 = var7 * var3;
            int var10 = (int)var8;
            int var11 = Math.min(var0.length - 1, var10 + 1);
            double var12 = var8 - var10;
            var6[var7] = (short)Math.round(var0[var10] * (1.0 - var12) + var0[var11] * var12);
         }

         for (int var14 = 0; var14 < Math.min(240, var5); var14++) {
            var6[var14] = (short)(var6[var14] * var14 / 240);
            var6[var5 - 1 - var14] = (short)(var6[var5 - 1 - var14] * var14 / 240);
         }

         return var6;
      }
   }

   static short[] wav(byte[] var0, double var1) {
      ByteBuffer var3 = ByteBuffer.wrap(var0).order(ByteOrder.LITTLE_ENDIAN);
      if (var0.length >= 44 && var3.getInt(0) == 1179011410) {
         short var4 = 1;
         int var5 = 22050;
         short var6 = 16;
         int var7 = 12;
         int var8 = -1;
         int var9 = 0;

         while (var7 + 8 <= var0.length) {
            int var10 = var3.getInt(var7);
            int var11 = var3.getInt(var7 + 4);
            if (var10 == 544501094) {
               var4 = var3.getShort(var7 + 10);
               var5 = var3.getInt(var7 + 12);
               var6 = var3.getShort(var7 + 22);
            } else if (var10 == 1635017060) {
               var8 = var7 + 8;
               var9 = var11 > 0 && var8 + var11 <= var0.length ? var11 : var0.length - var8;
               break;
            }

            var7 += 8 + Math.max(0, var11) + (var11 & 1);
         }

         if (var8 < 0) {
            throw new IllegalStateException("WAV without data");
         } else {
            int var14 = var6 / 8 * var4;
            short[] var15 = new short[var9 / var14];

            for (int var12 = 0; var12 < var15.length; var12++) {
               int var13 = var8 + var12 * var14;
               var15[var12] = var6 == 8 ? (short)((var0[var13] & 255) - 128 << 8) : var3.getShort(var13);
            }

            return resample(var15, var5 * var1);
         }
      } else {
         throw new IllegalStateException("not a WAV file");
      }
   }

   static byte[] downsample3(byte[] var0) {
      ByteBuffer var1 = ByteBuffer.wrap(var0).order(ByteOrder.LITTLE_ENDIAN);
      int var2 = var0.length / 6;
      ByteBuffer var3 = ByteBuffer.allocate(var2 * 2).order(ByteOrder.LITTLE_ENDIAN);

      for (int var4 = 0; var4 < var2; var4++) {
         short var5 = var1.getShort(var4 * 6);
         short var6 = var1.getShort(var4 * 6 + 2);
         short var7 = var1.getShort(var4 * 6 + 4);
         var3.putShort((short)((var5 + var6 + var7) / 3));
      }

      return var3.array();
   }

   static byte[] toWav(byte[] var0, int var1) {
      ByteBuffer var2 = ByteBuffer.allocate(44 + var0.length).order(ByteOrder.LITTLE_ENDIAN);
      var2.putInt(1179011410)
         .putInt(36 + var0.length)
         .putInt(1163280727)
         .putInt(544501094)
         .putInt(16)
         .putShort((short)1)
         .putShort((short)1)
         .putInt(var1)
         .putInt(var1 * 2)
         .putShort((short)2)
         .putShort((short)16)
         .putInt(1635017060)
         .putInt(var0.length)
         .put(var0);
      return var2.array();
   }

   static byte[] get(String var0) throws Exception {
      HttpResponse var1 = HTTP.send(HttpRequest.newBuilder(URI.create(var0)).timeout(Duration.ofMinutes(10L)).GET().build(), BodyHandlers.ofByteArray());
      if (var1.statusCode() != 200) {
         throw new IllegalStateException("HTTP " + var1.statusCode() + " for " + var0);
      } else {
         return (byte[])var1.body();
      }
   }

   static void unzip(byte[] var0, Path var1) throws Exception {
      try (ZipInputStream var2 = new ZipInputStream(new ByteArrayInputStream(var0))) {
         unzip(var2, var1);
      }
   }

   static void unzip(ZipInputStream var0, Path var1) throws Exception {
      var1 = var1.toAbsolutePath().normalize();

      ZipEntry var2;
      while ((var2 = var0.getNextEntry()) != null) {
         Path var3 = var1.resolve(var2.getName()).normalize();
         if (var3.startsWith(var1)) {
            if (var2.isDirectory()) {
               Files.createDirectories(var3);
            } else {
               Files.createDirectories(var3.getParent());
               Files.copy(var0, var3, StandardCopyOption.REPLACE_EXISTING);
            }
         }
      }
   }

   static void untgz(byte[] var0, Path var1) throws Exception {
      var1 = var1.toAbsolutePath().normalize();

      byte[] var2;
      try (GZIPInputStream var3 = new GZIPInputStream(new ByteArrayInputStream(var0))) {
         var2 = var3.readAllBytes();
      }

      int var19 = 0;
      String var4 = null;

      while (var19 + 512 <= var2.length) {
         String var5 = cstr(var2, var19, 100);
         if (var5.isEmpty()) {
            break;
         }

         String var6 = cstr(var2, var19 + 345, 155);
         long var7 = Long.parseLong(cstr(var2, var19 + 124, 12).trim().isEmpty() ? "0" : cstr(var2, var19 + 124, 12).trim(), 8);
         char var9 = (char)var2[var19 + 156];
         String var10 = cstr(var2, var19 + 157, 100);
         if (var4 != null) {
            var5 = var4;
            var4 = null;
         } else if (!var6.isEmpty()) {
            var5 = var6 + "/" + var5;
         }

         int var11 = var19 + 512;
         if (var9 == 'L') {
            var4 = cstr(var2, var11, (int)var7);
         } else {
            Path var12 = var1.resolve(var5).normalize();
            if (var12.startsWith(var1)) {
               if (var9 == '5') {
                  Files.createDirectories(var12);
               } else if (var9 == '0' || var9 == 0) {
                  Files.createDirectories(var12.getParent());
                  Files.write(var12, Arrays.copyOfRange(var2, var11, var11 + (int)var7));
                  int var13 = Integer.parseInt(cstr(var2, var19 + 100, 8).trim().isEmpty() ? "644" : cstr(var2, var19 + 100, 8).trim(), 8);
                  if ((var13 & 64) != 0) {
                     var12.toFile().setExecutable(true);
                  }
               } else if (var9 == '2' && !var10.isEmpty()) {
                  Files.createDirectories(var12.getParent());

                  try {
                     Files.deleteIfExists(var12);
                     Files.createSymbolicLink(var12, Path.of(var10));
                  } catch (Exception var17) {
                     Path var14 = var12.getParent().resolve(var10).normalize();
                     if (Files.exists(var14)) {
                        Files.copy(var14, var12, StandardCopyOption.REPLACE_EXISTING);
                     }
                  }
               }
            }
         }

         var19 = var11 + (int)((var7 + 511L) / 512L * 512L);
      }
   }

   private static String cstr(byte[] var0, int var1, int var2) {
      int var3 = var1;

      while (var3 < var1 + var2 && var3 < var0.length && var0[var3] != 0) {
         var3++;
      }

      return new String(var0, var1, var3 - var1, StandardCharsets.UTF_8);
   }

   static final class EspeakTts implements Voice.Tts {
      @Override
      public String name() {
         return "espeak";
      }

      @Override
      public boolean ready() {
         if (!Voice.espeakChecked) {
            Voice.espeakChecked = true;

            for (String var4 : new String[]{"espeak-ng", "espeak", "C:\\Program Files\\eSpeak NG\\espeak-ng.exe"}) {
               try {
                  Process var5 = new ProcessBuilder(var4, "--version").redirectErrorStream(true).start();
                  var5.getInputStream().readAllBytes();
                  if (var5.waitFor(5L, TimeUnit.SECONDS) && var5.exitValue() == 0) {
                     Voice.espeak = var4;
                     break;
                  }
               } catch (Exception var6) {
               }
            }
         }

         return Voice.espeak != null;
      }

      @Override
      public short[] make(String var1, int var2) throws Exception {
         String var3 = "en+" + (var2 % 3 == 2 ? "f" : "m") + (1 + var2 % 7);
         Process var4 = new ProcessBuilder(
               Voice.espeak, "--stdout", "-v", var3, "-p", String.valueOf(30 + var2 % 40), "-s", String.valueOf(150 + var2 % 30), var1
            )
            .redirectError(java.lang.ProcessBuilder.Redirect.DISCARD)
            .start();

         byte[] var5;
         try (InputStream var6 = var4.getInputStream()) {
            var5 = var6.readAllBytes();
         }

         var4.waitFor(20L, TimeUnit.SECONDS);
         return Voice.wav(var5, 1.0);
      }
   }

   static final class FreeTtsTier implements Voice.Tts {
      @Override
      public String name() {
         return "freetts";
      }

      @Override
      public boolean ready() {
         return true;
      }

      @Override
      public short[] make(String var1, int var2) throws Exception {
         return VoiceTiers.freetts(var1, var2);
      }
   }

   static final class HttpStt implements Voice.Stt {
      @Override
      public String name() {
         return "stt server";
      }

      @Override
      public boolean ready() {
         return !SmpConfig.get().voiceSttUrl.isBlank();
      }

      @Override
      public String text(byte[] var1) throws Exception {
         SmpConfig var2 = SmpConfig.get();
         byte[] var3 = Voice.toWav(Voice.downsample3(var1), 16000);
         String var4 = "----usmp" + System.nanoTime();
         ByteArrayOutputStream var5 = new ByteArrayOutputStream();
         String var6 = "--"
            + var4
            + "\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\n"
            + var2.voiceSttModel
            + "\r\n--"
            + var4
            + "\r\nContent-Disposition: form-data; name=\"language\"\r\n\r\nen\r\n--"
            + var4
            + "\r\nContent-Disposition: form-data; name=\"file\"; filename=\"voice.wav\"\r\nContent-Type: audio/wav\r\n\r\n";
         var5.write(var6.getBytes(StandardCharsets.UTF_8));
         var5.write(var3);
         var5.write(("\r\n--" + var4 + "--\r\n").getBytes(StandardCharsets.UTF_8));
         java.net.http.HttpRequest.Builder var7 = HttpRequest.newBuilder(URI.create(var2.voiceSttUrl))
            .timeout(Duration.ofSeconds(30L))
            .header("content-type", "multipart/form-data; boundary=" + var4)
            .POST(BodyPublishers.ofByteArray(var5.toByteArray()));
         if (!var2.voiceSttKey.isBlank()) {
            var7.header("authorization", "Bearer " + var2.voiceSttKey);
         }

         HttpResponse var8 = Voice.HTTP.send(var7.build(), BodyHandlers.ofString());
         if (var8.statusCode() != 200) {
            throw new IllegalStateException("HTTP " + var8.statusCode());
         } else {
            return JsonParser.parseString((String)var8.body()).getAsJsonObject().get("text").getAsString();
         }
      }
   }

   static final class HttpTts implements Voice.Tts {
      static final String[] VOICES = new String[]{"onyx", "echo", "fable", "alloy", "ash", "sage", "nova", "shimmer", "coral", "ballad"};

      @Override
      public String name() {
         return "tts server";
      }

      @Override
      public boolean ready() {
         return !SmpConfig.get().voiceTtsUrl.isBlank();
      }

      @Override
      public short[] make(String var1, int var2) throws Exception {
         SmpConfig var3 = SmpConfig.get();
         JsonObject var4 = new JsonObject();
         var4.addProperty("model", var3.voiceTtsModel);
         var4.addProperty("input", var1);
         var4.addProperty("voice", VOICES[var2 % VOICES.length]);
         var4.addProperty("response_format", "wav");
         java.net.http.HttpRequest.Builder var5 = HttpRequest.newBuilder(URI.create(var3.voiceTtsUrl))
            .timeout(Duration.ofSeconds(30L))
            .header("content-type", "application/json")
            .POST(BodyPublishers.ofString(var4.toString()));
         if (!var3.voiceTtsKey.isBlank()) {
            var5.header("authorization", "Bearer " + var3.voiceTtsKey);
         }

         HttpResponse var6 = Voice.HTTP.send(var5.build(), BodyHandlers.ofByteArray());
         if (var6.statusCode() != 200) {
            throw new IllegalStateException("HTTP " + var6.statusCode());
         } else {
            return Voice.wav((byte[])var6.body(), 1.0);
         }
      }
   }

   interface Out {
      boolean anyone(class_3222 var1, double var2);

      void play(class_3222 var1, short[] var2, double var3);

      boolean connected(UUID var1);
   }

   static final class PiperTts implements Voice.Tts {
      @Override
      public String name() {
         return "piper";
      }

      @Override
      public boolean ready() {
         return SmpConfig.get().voicePiper && Voice.piperExe != null && Voice.piperModel != null;
      }

      @Override
      public short[] make(String var1, int var2) throws Exception {
         int seed = Math.abs(var2 * 2654435 + 7);
         double var3 = 0.85 + seed % 7 * 0.05;
         double var5 = 0.86 + seed / 7 % 8 * 0.04;
         java.util.List<String> cmd = new java.util.ArrayList<>(java.util.List.of(
               Voice.piperExe.toString(), "-m", Voice.piperModel.toString(), "--output_raw", "-q", "--length_scale", String.format(Locale.ROOT, "%.2f", var3)));
         if (Voice.piperSpeakers > 1) {
            var5 = 0.94 + seed / 7 % 4 * 0.03;
            cmd.add("--speaker");
            cmd.add(String.valueOf(seed % Voice.piperSpeakers));
         }
         Process var7 = new ProcessBuilder(cmd)
            .directory(Voice.piperExe.getParent().toFile())
            .redirectError(java.lang.ProcessBuilder.Redirect.DISCARD)
            .start();

         try (OutputStream var8 = var7.getOutputStream()) {
            var8.write((var1 + "\n").getBytes(StandardCharsets.UTF_8));
         }

         byte[] var16;
         try (InputStream var9 = var7.getInputStream()) {
            var16 = var9.readAllBytes();
         }

         if (!var7.waitFor(30L, TimeUnit.SECONDS)) {
            var7.destroyForcibly();
            throw new IllegalStateException("piper timed out");
         } else if (var16.length < 1000) {
            throw new IllegalStateException("piper gave no audio (exit " + var7.exitValue() + ")");
         } else {
            return Voice.resample(Voice.pcm16(var16, ByteOrder.LITTLE_ENDIAN), Voice.piperRate * var5);
         }
      }
   }

   interface Stt {
      String name();

      boolean ready();

      String text(byte[] var1) throws Exception;
   }

   interface Tts {
      String name();

      boolean ready();

      short[] make(String var1, int var2) throws Exception;
   }

   static final class Utter {
      final ByteArrayOutputStream pcm = new ByteArrayOutputStream();
      volatile long last;
   }
}
