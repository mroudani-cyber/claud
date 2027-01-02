// SPDX-License-Identifier: GPL-3.0-or-later

// The phone's audio devices, as the iOS audio server sees it: a CoreAudio server plug-in (the
// public AudioServerPlugIn interface) that audiomxd's HAL loads from
// /Library/Audio/Plug-Ins/HAL beside the firmware's own drivers. On a phone the built-in
// devices come from BuiltinAudioPlugin, over the kernel's IOAudio2 family; here there is no
// such hardware, and this driver stands for it. The optional iPhone input is a separate
// DigitalMic with a Bottom data source. The host duplicates its mono capture to stereo PCM16.
//
// What the HAL mixes for the device is written, as it comes, to /dev/idroid-audio, which
// ikernel has in devfs and passes on to the host (kernel/hostlink.h): first what the
// samples are, then one write per IO cycle. The clock is the host's time; nothing paces
// the device but that.
//
// A second device stands for the phone's linear actuator. iOS synthesizes its haptics as
// audio and plays them on the device with the UID "Actuator": one channel, the waveform the
// motor is to follow. That goes to /dev/idroid-haptic, which ikernel connects to the app.
#include <CoreAudio/AudioServerPlugIn.h>
#include <CoreFoundation/CFPlugInCOM.h>
#include <CoreFoundation/CoreFoundation.h>
#include <TargetConditionals.h>
#if defined(TARGET_OS_OSX) && TARGET_OS_OSX
#define IDROID_AUDIO_MAC 1
#include <CoreAudio/AudioHardware.h>
#else
#define IDROID_AUDIO_MAC 0
#include <CoreFoundation/CFPreferences.h>
#include <dlfcn.h>
#include <objc/message.h>
#include <objc/runtime.h>
#endif
#include <errno.h>
#include <fcntl.h>
#include <mach/mach_time.h>
#include <os/log.h>
#include <poll.h>
#include <pthread.h>
#include <stddef.h>
#include <stdint.h>
#include <signal.h>
#include <math.h>
#include <stdatomic.h>
#include <sys/socket.h>
#include <sys/sysctl.h>
#include <string.h>
#include <unistd.h>

#if IDROID_AUDIO_MAC
enum { kObjPlugIn = kAudioObjectPlugInObject, kObjDevice = 2, kObjStream = 3, kObjVolume = 4, kObjMute = 5 };
enum { kSpeaker, kDeviceCount };
#else
enum {
  kObjPlugIn = kAudioObjectPlugInObject, kObjDevice = 2, kObjStream = 3, kObjActuator, kObjActuatorStream,
  kObjMic, kObjInput, kObjSource, kObjJack, kObjMicVolume, kObjReceiver, kObjReceiverStream
};
enum { kSpeaker, kActuator, kInput, kReceiver, kDeviceCount };  // the devices, as the arrays below have them
#endif

#define kDeviceUID CFSTR("Speaker")
#if !IDROID_AUDIO_MAC
#define kHDMIUID CFSTR("HDMI")
#define kActuatorUID CFSTR("Actuator")
#define kMicUID CFSTR("DigitalMic")
#define kReceiverUID CFSTR("Receiver")
#endif
#define kSampleRate 48000.0
#define kChannels 2
#define kMaxSpeakerChannels 4
#define kBytesPerFrame (kChannels * 2)
// The device's clock: a time stamp every kPeriodFrames, counted from when IO started.
#define kPeriodFrames 4800
#if IDROID_AUDIO_MAC
#define kMinBufferFrames 64
#define kMaxBufferFrames 4096
#define kDefaultBufferFrames 512
#define kMinVolumeDB (-96.0f)
#define kMaxVolumeDB (0.0f)
#endif

static os_log_t gLog;
static AudioServerPlugInHostRef gHost;
static pthread_mutex_t gLock = PTHREAD_MUTEX_INITIALIZER;
static UInt32 gRefCount;
static UInt32 gIOClients[kDeviceCount];       // guarded by gLock
static UInt64 gAnchorHostTime[kDeviceCount];  // guarded by gLock: host time of sample 0
static UInt64 gPeriods[kDeviceCount];         // guarded by gLock: time stamps given so far
static Float64 gHostTicksPerFrame;
static UInt64 gClockSeed[kDeviceCount];        // guarded by gLock
static UInt64 gStoppedHostTime[kDeviceCount];  // final client's stop, guarded by gLock
static void mic_open_failed(const char *endpoint, int error) {
  os_log(gLog, "device 'DigitalMic': %{public}s endpoint open failed (errno %d)", endpoint, error);
}
static bool speaker_record(int fd, const void *data, size_t size) {
  if (!data || !size || fd < 0) return false;
  ssize_t n = write(fd, data, size);
  if (n < 0 && errno == EINTR) n = write(fd, data, size);
  return n == (ssize_t)size;
}
static int gSpeaker = -1;          // /dev/idroid-audio
#if !IDROID_AUDIO_MAC
static int gMic = -1, gDemand = -1;  // opened once at initialization
static int gHaptic = -1;           // /dev/idroid-haptic, replaced under gLock
static atomic_bool gHapticGone = true;  // nobody is at its other end: the IO thread leaves it alone
#endif
static int gVolumeDev = -1;        // /dev/idroid-volume: guest volume, one record a change
#if IDROID_AUDIO_MAC
static float gVolume = 0.75f;      // guarded by gLock: macOS HAL volume scalar (0..1)
static atomic_bool gMuted = false;
static UInt32 gBufferFrames = kDefaultBufferFrames;  // guarded by gLock
#else
static float gVolume = -1;         // what iOS has; -1 until the first reading
#endif

// Interleaved Float32 for the iPhone speaker and macOS coreaudiod.
static const AudioStreamBasicDescription kFormat = {
    .mSampleRate = kSampleRate,
    .mFormatID = kAudioFormatLinearPCM,
    .mFormatFlags = kAudioFormatFlagIsFloat | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked,
    .mBytesPerPacket = kChannels * 4,
    .mFramesPerPacket = 1,
    .mBytesPerFrame = kChannels * 4,
    .mChannelsPerFrame = kChannels,
    .mBitsPerChannel = 32,
};
#if !IDROID_AUDIO_MAC
// iPad speaker DSP graphs (speaker_general) output 4 channels (two stereo pairs); iPhone uses 2.
// The host audio link always carries 2-channel stereo PCM, so 4-channel output is downmixed
// to stereo in DoIOOperation.
static UInt32 gSpeakerChannels = kChannels;
// Only the speaker copy expands to four channels on iPad. The input stays stereo PCM16.
static const AudioStreamBasicDescription kStereoFormat = {
    .mSampleRate = kSampleRate,
    .mFormatID = kAudioFormatLinearPCM,
    .mFormatFlags = kAudioFormatFlagIsSignedInteger | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked,
    .mBytesPerPacket = kBytesPerFrame,
    .mFramesPerPacket = 1,
    .mBytesPerFrame = kBytesPerFrame,
    .mChannelsPerFrame = kChannels,
    .mBitsPerChannel = 16,
};

#define kMicChannels 4 // The same as by the gain, further down.
static const AudioStreamBasicDescription kMicFormat = {
    .mSampleRate = kSampleRate,
    .mFormatID = kAudioFormatLinearPCM,
    .mFormatFlags = kAudioFormatFlagIsSignedInteger | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked,
    .mBytesPerPacket = kMicChannels * 2,
    .mFramesPerPacket = 1,
    .mBytesPerFrame = kMicChannels * 2,
    .mChannelsPerFrame = kMicChannels,
    .mBitsPerChannel = 16,
};
static AudioStreamBasicDescription gSpeakerFormat;
static bool gIsAppleTV;
static pthread_once_t gSpeakerFormatOnce = PTHREAD_ONCE_INIT;

static void init_speaker_format(void) {
  gSpeakerFormat = kStereoFormat;
  char machine[64] = {0};
  size_t len = sizeof machine - 1;
  if (sysctlbyname("hw.machine", machine, &len, NULL, 0) == 0) {
    if (strncmp(machine, "iPad", 4) == 0) {
      gSpeakerChannels = 4;
      gSpeakerFormat = kStereoFormat;
      gSpeakerFormat.mChannelsPerFrame = 4;
      gSpeakerFormat.mBytesPerFrame = 4 * 2;
      gSpeakerFormat.mBytesPerPacket = 4 * 2;
    } else if (strncmp(machine, "AppleTV", 7) == 0) {
      gIsAppleTV = true;
    }
  }
}

static const AudioStreamBasicDescription* speaker_format(void) {
  pthread_once(&gSpeakerFormatOnce, init_speaker_format);
  return &gSpeakerFormat;
}

static bool is_apple_tv(void) {
  pthread_once(&gSpeakerFormatOnce, init_speaker_format);
  return gIsAppleTV;
}

// Publish the input only if the host prepared both endpoints for this boot.
static bool mic_available(void) { return gMic >= 0 && gDemand >= 0; }

// OneiOS: DigitalMic's input volume. VirtualAudio reads the input scope's volume range when a device appears
// ("Device Mic does not support hardware volume range property [inpt/0]") and drops the controls of one without,
// so nothing ever starts its IO. 0 dB is unity: a guest that never sets it changes nothing.
#define kMicMinDB (-64.0f)
static _Atomic float gMicScalar = 1.0f;

static float mic_clamp(float s) { return s > 0.0f ? (s < 1.0f ? s : 1.0f) : 0.0f; }
static float mic_db(float s) { return kMicMinDB * (1.0f - mic_clamp(s)); }
static float mic_scalar(float db) { return mic_clamp(1.0f - db / kMicMinDB); }
// The host's stereo copy of the one capture, in place, to every channel. VirtualAudio's built-in microphone graphs take
// four and pick theirs by number: bottom is 4, the second bottom 1, back 2, front 3. With two, channel 4 was silence.
// The level stays as captured: this phone's gain is already in the samples, and iOS's input volume (-25 dB in Voice
// Memos) took them down to a flat line.
#define kMicChannels 4
static void mic_spread(int16_t* pcm, size_t frames) {
  for (size_t i = frames; i-- > 0;) {
    const int16_t sample = pcm[2 * i];
    for (int c = 0; c < kMicChannels; ++c) pcm[kMicChannels * i + c] = sample;
  }
}

// OneiOS: DigitalMic's data sources, the four of an iPhone's built-in microphone. Before it records, VirtualAudio
// writes the sources its route wants ('ssrc' on 'inpt': a list, not one ID), waits for the change, and gives up the
// route on an error. All of them are the one capture here, so every list is taken.
enum { kMicSources = 4 };
static const uint32_t kMicSourceIDs[kMicSources] = {0x6d633031, 0x6d633032, 0x6d633033, 0x6d633034};  // 'mc01'..'mc04'
static uint32_t gMicSelected[kMicSources] = {0x6d633031};
static uint32_t gMicSelectedCount = 1;

// Takes the list (its first four). True when the selection is another one than before.
static bool mic_select(const uint32_t* ids, uint32_t count) {
  if (count > kMicSources) count = kMicSources;
  const bool changed = count != gMicSelectedCount || memcmp(ids, gMicSelected, count * sizeof *ids);
  memcpy(gMicSelected, ids, count * sizeof *ids);
  gMicSelectedCount = count;
  return changed;
}
static int mic_source_index(const void* id, uint32_t size) {
  for (int i = 0; id && size == sizeof(uint32_t) && i < kMicSources; ++i)
    if (*(const uint32_t*)id == kMicSourceIDs[i]) return i;
  return 0;
}

// The actuator's: the same but for its one channel.
static const AudioStreamBasicDescription kActuatorFormat = {
    .mSampleRate = kSampleRate,
    .mFormatID = kAudioFormatLinearPCM,
    .mFormatFlags = kAudioFormatFlagIsSignedInteger | kAudioFormatFlagsNativeEndian | kAudioFormatFlagIsPacked,
    .mBytesPerPacket = 2,
    .mFramesPerPacket = 1,
    .mBytesPerFrame = 2,
    .mChannelsPerFrame = 1,
    .mBitsPerChannel = 16,
};
#endif

static const char* fourcc(UInt32 v, char out[5]) {
  for (int i = 0; i < 4; ++i) {
    char c = (char)(v >> (24 - 8 * i));
    out[i] = (c >= 32 && c < 127) ? c : '.';
  }
  out[4] = 0;
  return out;
}

// ---- the system volume ----

// The volume the HUD shows is MediaExperience's, not the HAL's: measured with a probe, the
// audio server reads a control's class and never its level, and the scalar lives in
// com.apple.mediaexperience's 'volumes' -> 'Speaker~Speaker' -> 'Audio/Video'. A record goes
// to /dev/idroid-volume when it changes, and the app sets the phone's media volume to it.
#define kVolumeMagic 0x4C564449  // 'IDVL'

static void volume_report(float v) {
  if (gVolumeDev < 0) return;
  uint8_t r[8];
  uint32_t magic = kVolumeMagic;
  memcpy(r, &magic, sizeof magic);
  memcpy(r + 4, &v, sizeof v);
  write(gVolumeDev, r, sizeof r);  // SIGPIPE is ignored below: a host that went is EPIPE
}

#if IDROID_AUDIO_MAC
static float clamp_scalar(float s) {
  if (s < 0.0f) return 0.0f;
  if (s > 1.0f) return 1.0f;
  return s;
}

static float scalar_to_db(float s) {
  return kMinVolumeDB + clamp_scalar(s) * (kMaxVolumeDB - kMinVolumeDB);
}

static float db_to_scalar(float db) {
  if (db <= kMinVolumeDB) return 0.0f;
  if (db >= kMaxVolumeDB) return 1.0f;
  return (db - kMinVolumeDB) / (kMaxVolumeDB - kMinVolumeDB);
}

static void notify_volume_changed(void) {
  if (!gHost) return;
  static const AudioObjectPropertyAddress addrs[2] = {
      {kAudioLevelControlPropertyScalarValue, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain},
      {kAudioLevelControlPropertyDecibelValue, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain},
  };
  gHost->PropertiesChanged(gHost, kObjVolume, 2, addrs);
}

static void notify_mute_changed(void) {
  if (!gHost) return;
  static const AudioObjectPropertyAddress addr = {
      kAudioBooleanControlPropertyValue, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain};
  gHost->PropertiesChanged(gHost, kObjMute, 1, &addr);
}

// Event-driven: waits on /dev/idroid-volume for host (Android) volume changes and reflects
// them to coreaudiod via PropertiesChanged without polling.
static void* volume_reader(void* arg) {
  (void)arg;
  while (gVolumeDev >= 0) {
    struct pollfd p = {gVolumeDev, POLLIN, 0};
    int ready = poll(&p, 1, -1);
    if (ready < 0) {
      if (errno == EINTR) continue;
      break;
    }
    if (p.revents & (POLLHUP | POLLERR | POLLNVAL)) break;
    if (ready > 0 && (p.revents & POLLIN)) {
      uint8_t r[8];
      ssize_t n = read(gVolumeDev, r, sizeof r);
      if (n == (ssize_t)sizeof r) {
        uint32_t magic;
        float v;
        memcpy(&magic, r, 4);
        memcpy(&v, r + 4, 4);
        if (magic == kVolumeMagic && v >= 0.0f && v <= 1.0f) {
          bool changed = false;
          pthread_mutex_lock(&gLock);
          float d = v > gVolume ? v - gVolume : gVolume - v;
          if (d > 0.002f) {
            gVolume = v;
            changed = true;
          }
          pthread_mutex_unlock(&gLock);
          if (changed) notify_volume_changed();
        }
      }
    }
  }
  return NULL;
}
#else
#define kVolumeDomain CFSTR("com.apple.mediaexperience")
#define kVolumeDeviceKey CFSTR("Speaker~Speaker")
#define kVolumeValueKey CFSTR("Audio/Video")

static float system_volume(void) {
  CFPropertyListRef volumes = CFPreferencesCopyAppValue(CFSTR("volumes"), kVolumeDomain);
  float out = -1;
  if (volumes && CFGetTypeID(volumes) == CFDictionaryGetTypeID()) {
    CFTypeRef device = CFDictionaryGetValue(volumes, kVolumeDeviceKey);
    if (device && CFGetTypeID(device) == CFDictionaryGetTypeID()) {
      CFTypeRef value = CFDictionaryGetValue(device, kVolumeValueKey);
      if (value && CFGetTypeID(value) == CFNumberGetTypeID()) {
        double d = -1;
        if (CFNumberGetValue(value, kCFNumberFloat64Type, &d)) out = (float)d;  // the plist's precision
      }
    }
  }
  if (volumes) CFRelease(volumes);
  return out;
}

// Setting it is MediaExperience's too: the preference file alone is mediaserverd's to write.
static id gAVController;
static bool gAVTried;

static bool av_ready(void) {
  if (gAVTried) return gAVController != NULL;
  gAVTried = true;
  if (!dlopen("/System/Library/PrivateFrameworks/MediaExperience.framework/MediaExperience", RTLD_LAZY)) return false;
  Class cls = objc_getClass("AVSystemController");
  if (!cls) return false;
  gAVController = ((id(*)(id, SEL))objc_msgSend)((id)cls, sel_registerName("sharedAVSystemController"));
  return gAVController != NULL;
}

static void system_volume_set(float v) {
  if (!av_ready()) return;
  ((void(*)(id, SEL, float, id))objc_msgSend)(gAVController, sel_registerName("setVolumeTo:forCategory:"), v,
                                              (id)CFSTR("Audio/Video"));
}

// The app that plays the haptics comes and goes with the screen: the device is opened as iOS
// starts the actuator, and tried again while it runs, which can be for as long as a game does.
static void haptic_open(void) {  // holds gLock
  if (gHaptic >= 0) close(gHaptic);
  gHaptic = open("/dev/idroid-haptic", O_WRONLY | O_NONBLOCK | O_CLOEXEC);
  atomic_store(&gHapticGone, gHaptic < 0);
}

static void haptic_retry(void) {
  pthread_mutex_lock(&gLock);
  if (gIOClients[kActuator] && atomic_load(&gHapticGone)) haptic_open();
  pthread_mutex_unlock(&gLock);
}

// SPDX-License-Identifier: GPL-3.0-or-later
// OneiOS: the phone's two outputs and the volume. VirtualAudio plays a call on the device with the UID "Receiver"
// and everything else on "Speaker". Both end in the one /dev/idroid-audio link, so the driver tells the host which
// of them is playing: an 8-byte 'IDRT' record on /dev/idroid-volume, 0 for the loudspeaker and 1 for the earpiece.

#define kRouteMagic 0x54524449  // 'IDRT'
#define kCallMagic 0x41434449   // 'IDCA', from the host: 1 while the modem has a call up
#define kHandoverSeconds 0.25   // an output this long without a sound gives way to one that has some

static _Atomic int gRoute = kSpeaker;
static _Atomic uint64_t gHeard[kDeviceCount];  // host time of each output's last sound
static atomic_bool gVolumeStale;               // the host needs the new output's volume
static atomic_bool gCall;
static int gWake[2] = {-1, -1};  // ends volume_reader's wait

static void volume_wake(void) {
  if (gWake[1] >= 0) write(gWake[1], "w", 1);
}

// From any thread, the IO threads included: the link never blocks.
static void output_route(int i) {
  if (atomic_exchange(&gRoute, i) == i) return;
  const uint32_t record[2] = {kRouteMagic, i == kReceiver};
  if (gVolumeDev >= 0) write(gVolumeDev, record, sizeof record);
  atomic_store(&gVolumeStale, true);
  volume_wake();
}

// Whether output `i` may play this cycle. iOS can leave the other device running in silence while it moves a call
// from one to the other, and two streams on one link would play at half speed.
static bool output_owner(int i, const int16_t* pcm, size_t samples) {
  bool sound = false;
  for (size_t n = 0; n < samples && !sound; ++n) sound = pcm[n] != 0;
  const uint64_t now = mach_absolute_time();
  if (sound) atomic_store(&gHeard[i], now);
  const int owner = atomic_load(&gRoute);
  if (owner == i) return true;
  const uint64_t heard = atomic_load(&gHeard[owner]);
  if (!sound || (heard && now < heard + (uint64_t)(gHostTicksPerFrame * kSampleRate * kHandoverSeconds))) return false;
  output_route(i);
  return true;
}

static void speaker_mix(const int16_t* pcm, UInt32 frames) {
  if (output_owner(kSpeaker, pcm, (size_t)frames * kChannels))
    speaker_record(gSpeaker, pcm, (size_t)frames * kBytesPerFrame);
}

// The earpiece's one channel, doubled for the stereo link.
static void receiver_mix(const int16_t* pcm, UInt32 frames) {
  enum { kChunk = 2048 };
  int16_t stereo[kChunk * kChannels];
  if (!output_owner(kReceiver, pcm, frames)) return;
  for (UInt32 done = 0; done < frames;) {
    const UInt32 chunk = frames - done < kChunk ? frames - done : kChunk;
    for (UInt32 n = 0; n < chunk; ++n) stereo[2 * n] = stereo[2 * n + 1] = pcm[done + n];
    if (!speaker_record(gSpeaker, stereo, (size_t)chunk * kBytesPerFrame)) return;
    done += chunk;
  }
}

// ---- what iOS has picked ----

void* objc_autoreleasePoolPush(void);
void objc_autoreleasePoolPop(void*);

static bool av_responds(const char* selector) {
  return av_ready() &&
         ((BOOL(*)(id, SEL, SEL))objc_msgSend)(gAVController, sel_registerName("respondsToSelector:"),
                                               sel_registerName(selector));
}

// A modem call has no device of its own here, so nothing starts the earpiece's: ask for the route the call screen
// shows as picked. -1 when iOS names neither output.
static int picked_output(void) {
  if (!av_responds("pickableRoutesForCategory:andMode:")) return -1;
  CFArrayRef routes = (CFArrayRef)((id(*)(id, SEL, id, id))objc_msgSend)(
      gAVController, sel_registerName("pickableRoutesForCategory:andMode:"), (id)CFSTR("PhoneCall"), NULL);
  if (!routes || CFGetTypeID(routes) != CFArrayGetTypeID()) return -1;
  for (CFIndex n = 0; n < CFArrayGetCount(routes); ++n) {
    CFDictionaryRef route = CFArrayGetValueAtIndex(routes, n);
    if (CFGetTypeID(route) != CFDictionaryGetTypeID()) continue;
    CFTypeRef picked = CFDictionaryGetValue(route, CFSTR("RouteCurrentlyPicked"));
    CFTypeRef name = CFDictionaryGetValue(route, CFSTR("AVAudioRouteName"));
    if (!name) name = CFDictionaryGetValue(route, CFSTR("RouteType"));
    if (!picked || CFGetTypeID(picked) != CFBooleanGetTypeID() || !CFBooleanGetValue(picked)) continue;
    if (!name || CFGetTypeID(name) != CFStringGetTypeID()) continue;
    if (CFStringHasPrefix(name, CFSTR("Receiver"))) return kReceiver;
    if (CFStringHasPrefix(name, CFSTR("Speaker"))) return kSpeaker;
  }
  return -1;
}

// The volume iOS has for what plays now. Media is the preference (above). A call has a level of its own, on the
// earpiece and on the loudspeaker, and only MediaExperience knows which category is the active one.
static float output_volume(void) {
  const bool receiver = atomic_load(&gRoute) == kReceiver;
  if ((receiver || gIOClients[kInput] || atomic_load(&gCall)) && av_responds("getActiveCategoryVolume:andName:")) {
    float v = -1;
    id name = NULL;
    const BOOL ok = ((BOOL(*)(id, SEL, float*, id*))objc_msgSend)(
        gAVController, sel_registerName("getActiveCategoryVolume:andName:"), &v, &name);
    const bool call = name && CFGetTypeID((CFTypeRef)name) == CFStringGetTypeID() &&
                      (CFStringHasPrefix((CFStringRef)name, CFSTR("PhoneCall")) ||
                       CFStringHasPrefix((CFStringRef)name, CFSTR("Voice")));
    if (ok && v >= 0 && v <= 1 && (receiver || call)) return v;
  }
  const float media = system_volume();
  return media < 0 && receiver ? 0.75f : media;
}

static void volume_record(void) {  // one record from the host
  uint8_t r[8];
  if (read(gVolumeDev, r, sizeof r) != (ssize_t)sizeof r) return;
  uint32_t magic;
  float v;
  memcpy(&magic, r, 4);
  memcpy(&v, r + 4, 4);
  if (magic == kCallMagic) {
    uint32_t up;
    memcpy(&up, r + 4, 4);
    atomic_store(&gCall, up != 0);
    os_log(gLog, "modem call %{public}s", up ? "up" : "over");
    // iOS starts a call on the earpiece, and moves it if its speaker button says so.
    pthread_mutex_lock(&gLock);
    const bool receiver = up || gIOClients[kReceiver];
    pthread_mutex_unlock(&gLock);
    output_route(receiver ? kReceiver : kSpeaker);
    return;
  }
  if (magic != kVolumeMagic || !(v >= 0 && v <= 1)) return;
  const float d = v > gVolume ? v - gVolume : gVolume - v;
  if (gVolume >= 0 && d <= 0.002f) return;
  gVolume = v;
  system_volume_set(v);  // iOS's own volume, the HUD's included
}

// No notification comes to a HAL plug-in, so this looks every half second while something plays. With every device
// stopped it sleeps for a minute at a time: StartIO, a call and the host each end the wait.
static void* volume_reader(void* arg) {
  (void)arg;
  while (true) {
    haptic_retry();
    pthread_mutex_lock(&gLock);
    bool busy = atomic_load(&gCall);
    for (int i = 0; i < kDeviceCount; ++i) busy = busy || gIOClients[i];
    pthread_mutex_unlock(&gLock);
    struct pollfd p[2] = {{gVolumeDev, POLLIN, 0}, {gWake[0], POLLIN, 0}};
    if (poll(p, 2, busy ? 500 : gWake[0] >= 0 ? 60000 : 500) < 0 && errno != EINTR) break;
    if (p[1].revents & POLLIN) {
      char woken[16];
      read(gWake[0], woken, sizeof woken);
    }
    if (p[0].revents & POLLIN) volume_record();
    else if (p[0].revents & (POLLHUP | POLLERR | POLLNVAL)) gVolumeDev = -1;
    void* pool = objc_autoreleasePoolPush();
    if (atomic_load(&gCall)) {
      const int picked = picked_output();
      if (picked >= 0) output_route(picked);
    }
    const bool stale = atomic_exchange(&gVolumeStale, false);
    const float v = output_volume();
    objc_autoreleasePoolPop(pool);
    if (v < 0) continue;
    const float d = v > gVolume ? v - gVolume : gVolume - v;
    if (gVolume < 0 || d > 0.002f || stale) {
      gVolume = v;
      volume_report(v);  // the phone follows
    }
  }
  return NULL;
}
#endif

// ---- properties ----

// One value of a fixed size.
#define PUT(type, value)                                                \
  do {                                                                  \
    *outSize = sizeof(type);                                            \
    if (out) {                                                          \
      if (inSize < sizeof(type)) return kAudioHardwareBadPropertySizeError; \
      *(type*)out = (value);                                            \
    }                                                                   \
    return kAudioHardwareNoError;                                       \
  } while (0)

// An array: all of it is the size; as many items as fit are given.
static OSStatus put_array(const void* items, UInt32 count, UInt32 item_size, UInt32 inSize, UInt32* outSize, void* out) {
  if (!out) {
    *outSize = count * item_size;
    return kAudioHardwareNoError;
  }
  UInt32 n = inSize / item_size;
  if (n > count) n = count;
  memcpy(out, items, (size_t)n * item_size);
  *outSize = n * item_size;
  return kAudioHardwareNoError;
}

// The value of a property, or with out == NULL its size; kAudioHardwareUnknownPropertyError
// for what the object does not have.
static OSStatus property(AudioObjectID object, const AudioObjectPropertyAddress* a, UInt32 qualifierSize,
                         const void* qualifier, UInt32 inSize, UInt32* outSize, void* out) {
  const bool output_side = a->mScope == kAudioObjectPropertyScopeGlobal || a->mScope == kAudioObjectPropertyScopeOutput;
#if IDROID_AUDIO_MAC
  static const AudioObjectID kDevices[kDeviceCount] = {kObjDevice};
  const UInt32 count = kDeviceCount;
  const bool input = false;
  static const AudioObjectID kOwned[3] = {kObjStream, kObjVolume, kObjMute};
  static const AudioObjectID kControls[2] = {kObjVolume, kObjMute};
  const int index = kSpeaker;
  const CFStringRef uid = kDeviceUID;
  const AudioStreamBasicDescription* format = &kFormat;
  const UInt32 channels = format->mChannelsPerFrame;
  const AudioObjectID device[1] = {kObjDevice};
  const AudioObjectID stream[1] = {kObjStream};
#else
  const bool tv = is_apple_tv();
  const CFStringRef output_uid = tv ? kHDMIUID : kDeviceUID;
  static const AudioObjectID kAllDevices[kDeviceCount] = {kObjDevice, kObjActuator, kObjInput, kObjReceiver};
  AudioObjectID devices[kDeviceCount];
  UInt32 count = 0;
  devices[count++] = kObjDevice;
  if (!tv) devices[count++] = kObjActuator;
  if (mic_available()) devices[count++] = kObjInput;
  if (!tv) devices[count++] = kObjReceiver;
  const bool input = object == kObjInput || object == kObjMic || object == kObjSource || object == kObjMicVolume;
  if (input && !mic_available()) return kAudioHardwareBadObjectError;
  const bool receiver = object == kObjReceiver || object == kObjReceiverStream;
  if (tv && (receiver || object == kObjActuator || object == kObjActuatorStream)) return kAudioHardwareBadObjectError;
  const int index = input ? kInput : receiver ? kReceiver : object == kObjActuator || object == kObjActuatorStream ? kActuator : kSpeaker;
  const CFStringRef uid = input ? kMicUID : receiver ? kReceiverUID : index == kActuator ? kActuatorUID : output_uid;
  const AudioStreamBasicDescription* format =
      input ? &kMicFormat : receiver || index == kActuator ? &kActuatorFormat : speaker_format();
  const UInt32 channels = format->mChannelsPerFrame;
  const AudioObjectID device[1] = {kAllDevices[index]};
  const AudioObjectID stream[1] = {input ? kObjMic : receiver ? kObjReceiverStream : index == kActuator ? kObjActuatorStream : kObjStream};
#endif
  const bool present = input ? a->mScope == kAudioObjectPropertyScopeInput || a->mScope == kAudioObjectPropertyScopeGlobal
                             : output_side;
  switch (object) {
    case kObjPlugIn:
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioObjectClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioPlugInClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kAudioObjectUnknown);
        case kAudioObjectPropertyManufacturer: PUT(CFStringRef, CFSTR("iDroid"));
        case kAudioObjectPropertyOwnedObjects:
        case kAudioPlugInPropertyDeviceList:
#if IDROID_AUDIO_MAC
          return put_array(kDevices, count, sizeof(AudioObjectID), inSize, outSize, out);
#else
          return put_array(devices, count, sizeof(AudioObjectID), inSize, outSize, out);
#endif
        case kAudioPlugInPropertyBoxList: return put_array(device, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioPlugInPropertyTranslateUIDToBox: PUT(AudioObjectID, kAudioObjectUnknown);
        case kAudioPlugInPropertyTranslateUIDToDevice: {
          CFStringRef wanted = qualifierSize == sizeof(CFStringRef) && qualifier ? *(CFStringRef*)qualifier : NULL;
          AudioObjectID found = kAudioObjectUnknown;
#if IDROID_AUDIO_MAC
          if (wanted && CFEqual(wanted, kDeviceUID)) found = kObjDevice;
#else
          if (wanted && CFEqual(wanted, output_uid)) found = kObjDevice;
          if (!tv && wanted && CFEqual(wanted, kActuatorUID)) found = kObjActuator;
          if (!tv && wanted && CFEqual(wanted, kReceiverUID)) found = kObjReceiver;
          if (wanted && mic_available() && CFEqual(wanted, kMicUID)) found = kObjInput;
#endif
          PUT(AudioObjectID, found);
        }
        case kAudioPlugInPropertyResourceBundle: PUT(CFStringRef, CFSTR(""));
      }
      break;
#if !IDROID_AUDIO_MAC
    case kObjJack:
      if (!tv) return kAudioHardwareBadObjectError;
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioBooleanControlClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioJackControlClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kObjDevice);
        case kAudioObjectPropertyOwnedObjects: return put_array(stream, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioControlPropertyScope: PUT(AudioObjectPropertyScope, kAudioObjectPropertyScopeOutput);
        case kAudioControlPropertyElement: PUT(AudioObjectPropertyElement, kAudioObjectPropertyElementMain);
        case kAudioBooleanControlPropertyValue: PUT(UInt32, 1);
      }
      break;
    case kObjMicVolume:
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioLevelControlClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioVolumeControlClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kObjInput);
        case kAudioObjectPropertyOwnedObjects: return put_array(stream, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioControlPropertyScope: PUT(AudioObjectPropertyScope, kAudioObjectPropertyScopeInput);
        case kAudioControlPropertyElement: PUT(AudioObjectPropertyElement, 0);
        case kAudioLevelControlPropertyScalarValue: PUT(Float32, atomic_load(&gMicScalar));
        case kAudioLevelControlPropertyDecibelValue: PUT(Float32, mic_db(atomic_load(&gMicScalar)));
        case kAudioLevelControlPropertyDecibelRange: {
          static const AudioValueRange kRange = {kMicMinDB, 0};
          PUT(AudioValueRange, kRange);
        }
        case kAudioLevelControlPropertyConvertScalarToDecibels:
        case kAudioLevelControlPropertyConvertDecibelsToScalar:
          *outSize = sizeof(Float32);
          if (out) {
            if (inSize < sizeof(Float32)) return kAudioHardwareBadPropertySizeError;
            const Float32 v = *(const Float32*)out;
            *(Float32*)out =
                a->mSelector == kAudioLevelControlPropertyConvertScalarToDecibels ? mic_db(v) : mic_scalar(v);
          }
          return kAudioHardwareNoError;
      }
      break;
    case kObjSource:
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioSelectorControlClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioDataSourceControlClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kObjInput);
        case kAudioObjectPropertyOwnedObjects: return put_array(stream, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioControlPropertyScope: PUT(UInt32, kAudioObjectPropertyScopeInput);
        case kAudioControlPropertyElement: PUT(UInt32, 0);
        case kAudioSelectorControlPropertyCurrentItem: {
          UInt32 selected[kMicSources];
          pthread_mutex_lock(&gLock);
          const UInt32 n = gMicSelectedCount;
          memcpy(selected, gMicSelected, sizeof selected);
          pthread_mutex_unlock(&gLock);
          return put_array(selected, n, sizeof(UInt32), inSize, outSize, out);
        }
        case kAudioSelectorControlPropertyAvailableItems:
          return put_array(kMicSourceIDs, kMicSources, sizeof(UInt32), inSize, outSize, out);
        case kAudioSelectorControlPropertyItemName: {
          static const CFStringRef names[kMicSources] = {CFSTR("Bottom"), CFSTR("Front"), CFSTR("Back"), CFSTR("Bottom 2")};
          PUT(CFStringRef, names[mic_source_index(qualifier, qualifierSize)]);
        }
        case kAudioSelectorControlPropertyItemKind: PUT(UInt32, 0);
      }
      break;
    case kObjInput:
    case kObjActuator:
    case kObjReceiver:
#endif
    case kObjDevice:
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioObjectClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioDeviceClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kObjPlugIn);
#if IDROID_AUDIO_MAC
        case kAudioObjectPropertyName: PUT(CFStringRef, CFSTR("iDroid Speakers"));
#else
        case kAudioObjectPropertyName: PUT(CFStringRef, uid);
#endif
        case kAudioObjectPropertyManufacturer: PUT(CFStringRef, CFSTR("iDroid"));
        case kAudioDevicePropertyDeviceUID: PUT(CFStringRef, uid);
        case kAudioDevicePropertyModelUID: PUT(CFStringRef, CFSTR("iDroidAudio"));
#if IDROID_AUDIO_MAC
        case kAudioDevicePropertyTransportType: PUT(UInt32, kAudioDeviceTransportTypeBuiltIn);
#else
        case kAudioDevicePropertyTransportType:
          PUT(UInt32, tv && index == kSpeaker ? kAudioDeviceTransportTypeHDMI : kAudioDeviceTransportTypeBuiltIn);
#endif
        case kAudioDevicePropertyRelatedDevices: return put_array(device, 1, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioDevicePropertyClockDomain: PUT(UInt32, 0);
        case kAudioDevicePropertyDeviceIsAlive: PUT(UInt32, 1);
        case kAudioDevicePropertyDeviceIsRunning: {
          pthread_mutex_lock(&gLock);
          UInt32 running = gIOClients[index] > 0;
          pthread_mutex_unlock(&gLock);
          PUT(UInt32, running);
        }
        case kAudioDevicePropertyDeviceCanBeDefaultDevice:
        case kAudioDevicePropertyDeviceCanBeDefaultSystemDevice:
          PUT(UInt32, present && (input || index == kSpeaker));  // no sound on the motor
        case kAudioDevicePropertyLatency:
        case kAudioDevicePropertySafetyOffset: PUT(UInt32, 0);
#if IDROID_AUDIO_MAC
        case kAudioObjectPropertyOwnedObjects:
          return put_array(kOwned, output_side ? 3 : 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioDevicePropertyStreams:
          return put_array(stream, output_side ? 1 : 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioObjectPropertyControlList:
          return put_array(kControls, output_side ? 2 : 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioDevicePropertyBufferFrameSize: {
          pthread_mutex_lock(&gLock);
          UInt32 frames = gBufferFrames;
          pthread_mutex_unlock(&gLock);
          PUT(UInt32, frames);
        }
        case kAudioDevicePropertyBufferFrameSizeRange: {
          static const AudioValueRange kRange = {(Float64)kMinBufferFrames, (Float64)kMaxBufferFrames};
          PUT(AudioValueRange, kRange);
        }
        case kAudioDevicePropertyClockIsStable: PUT(UInt32, 1);
#else
        case kAudioObjectPropertyOwnedObjects:
          if (input) {
            static const AudioObjectID children[] = {kObjMic, kObjSource, kObjMicVolume};
            return put_array(children, present ? 3 : 0, sizeof(AudioObjectID), inSize, outSize, out);
          }
          if (tv && index == kSpeaker) {
            static const AudioObjectID children[] = {kObjStream, kObjJack};
            return put_array(children, present ? 2 : 0, sizeof(AudioObjectID), inSize, outSize, out);
          }
          // fall through
        case kAudioDevicePropertyStreams: return put_array(stream, present, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioObjectPropertyControlList: {
          if (tv && index == kSpeaker) {
            static const AudioObjectID jack = kObjJack;
            return put_array(&jack, present, sizeof(AudioObjectID), inSize, outSize, out);
          }
          static const AudioObjectID controls[] = {kObjSource, kObjMicVolume};
          return put_array(controls, input && present ? 2 : 0, sizeof(AudioObjectID), inSize, outSize, out);
        }
#endif
        case kAudioDevicePropertyNominalSampleRate: PUT(Float64, kSampleRate);
        case kAudioDevicePropertyAvailableNominalSampleRates: {
          static const AudioValueRange kRates[1] = {{kSampleRate, kSampleRate}};
          return put_array(kRates, 1, sizeof(AudioValueRange), inSize, outSize, out);
        }
        case kAudioDevicePropertyIsHidden: PUT(UInt32, 0);
        case kAudioDevicePropertyZeroTimeStampPeriod: PUT(UInt32, kPeriodFrames);
        case kAudioDevicePropertyPreferredChannelsForStereo: {
          const UInt32 kLeftRight[2] = {1, channels >= 2 ? 2 : 1};
          *outSize = sizeof kLeftRight;
          if (out) {
            if (inSize < sizeof kLeftRight) return kAudioHardwareBadPropertySizeError;
            memcpy(out, kLeftRight, sizeof kLeftRight);
          }
          return kAudioHardwareNoError;
        }
        case kAudioDevicePropertyPreferredChannelLayout: {
          const UInt32 size = offsetof(AudioChannelLayout, mChannelDescriptions) + channels * sizeof(AudioChannelDescription);
          *outSize = size;
          if (out) {
            if (inSize < size) return kAudioHardwareBadPropertySizeError;
            AudioChannelLayout* layout = out;
            memset(layout, 0, size);
            layout->mChannelLayoutTag = kAudioChannelLayoutTag_UseChannelDescriptions;
            layout->mNumberChannelDescriptions = channels;
            if (channels == 1) {
              layout->mChannelDescriptions[0].mChannelLabel = kAudioChannelLabel_Mono;
            } else {
              static const AudioChannelLabel kLabels[kMaxSpeakerChannels] = {
                  kAudioChannelLabel_Left,
                  kAudioChannelLabel_Right,
                  kAudioChannelLabel_LeftSurround,
                  kAudioChannelLabel_RightSurround,
              };
              for (UInt32 i = 0; i < channels && i < kMaxSpeakerChannels; ++i)
                layout->mChannelDescriptions[i].mChannelLabel = kLabels[i];
            }
          }
          return kAudioHardwareNoError;
        }
      }
      break;
    case kObjStream:
#if !IDROID_AUDIO_MAC
    case kObjActuatorStream:
    case kObjReceiverStream:
    case kObjMic:
#endif
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioObjectClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioStreamClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, device[0]);
        case kAudioObjectPropertyOwnedObjects: return put_array(stream, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioStreamPropertyIsActive: PUT(UInt32, 1);
        case kAudioStreamPropertyDirection: PUT(UInt32, input);
        case kAudioStreamPropertyTerminalType:
#if IDROID_AUDIO_MAC
          PUT(UInt32, kAudioStreamTerminalTypeSpeaker);
#else
          PUT(UInt32, input ? kAudioStreamTerminalTypeMicrophone :
                      receiver ? kAudioStreamTerminalTypeReceiverSpeaker :
                      index == kActuator ? kAudioStreamTerminalTypeUnknown :
                      tv ? kAudioStreamTerminalTypeHDMI : kAudioStreamTerminalTypeSpeaker);
#endif
        case kAudioStreamPropertyStartingChannel: PUT(UInt32, 1);
        case kAudioStreamPropertyLatency: PUT(UInt32, 0);
        case kAudioStreamPropertyVirtualFormat:
        case kAudioStreamPropertyPhysicalFormat: PUT(AudioStreamBasicDescription, *format);
        case kAudioStreamPropertyAvailableVirtualFormats:
        case kAudioStreamPropertyAvailablePhysicalFormats: {
          const AudioStreamRangedDescription kFormats[1] = {{*format, {kSampleRate, kSampleRate}}};
          return put_array(kFormats, 1, sizeof(AudioStreamRangedDescription), inSize, outSize, out);
        }
      }
      break;
#if IDROID_AUDIO_MAC
    case kObjVolume:
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioLevelControlClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioVolumeControlClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kObjDevice);
        case kAudioObjectPropertyOwnedObjects: return put_array(stream, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioControlPropertyScope: PUT(AudioObjectPropertyScope, kAudioObjectPropertyScopeOutput);
        case kAudioControlPropertyElement: PUT(AudioObjectPropertyElement, kAudioObjectPropertyElementMain);
        case kAudioLevelControlPropertyScalarValue: {
          pthread_mutex_lock(&gLock);
          Float32 v = gVolume;
          pthread_mutex_unlock(&gLock);
          PUT(Float32, v);
        }
        case kAudioLevelControlPropertyDecibelValue: {
          pthread_mutex_lock(&gLock);
          Float32 db = scalar_to_db(gVolume);
          pthread_mutex_unlock(&gLock);
          PUT(Float32, db);
        }
        case kAudioLevelControlPropertyDecibelRange: {
          static const AudioValueRange kRange = {(Float64)kMinVolumeDB, (Float64)kMaxVolumeDB};
          PUT(AudioValueRange, kRange);
        }
        case kAudioLevelControlPropertyConvertScalarToDecibels: {
          *outSize = sizeof(Float32);
          if (out) {
            if (inSize < sizeof(Float32)) return kAudioHardwareBadPropertySizeError;
            *(Float32*)out = scalar_to_db(*(const Float32*)out);
          }
          return kAudioHardwareNoError;
        }
        case kAudioLevelControlPropertyConvertDecibelsToScalar: {
          *outSize = sizeof(Float32);
          if (out) {
            if (inSize < sizeof(Float32)) return kAudioHardwareBadPropertySizeError;
            *(Float32*)out = db_to_scalar(*(const Float32*)out);
          }
          return kAudioHardwareNoError;
        }
      }
      break;
    case kObjMute:
      switch (a->mSelector) {
        case kAudioObjectPropertyBaseClass: PUT(AudioClassID, kAudioBooleanControlClassID);
        case kAudioObjectPropertyClass: PUT(AudioClassID, kAudioMuteControlClassID);
        case kAudioObjectPropertyOwner: PUT(AudioObjectID, kObjDevice);
        case kAudioObjectPropertyOwnedObjects: return put_array(stream, 0, sizeof(AudioObjectID), inSize, outSize, out);
        case kAudioControlPropertyScope: PUT(AudioObjectPropertyScope, kAudioObjectPropertyScopeOutput);
        case kAudioControlPropertyElement: PUT(AudioObjectPropertyElement, kAudioObjectPropertyElementMain);
        case kAudioBooleanControlPropertyValue: PUT(UInt32, atomic_load(&gMuted) ? 1 : 0);
      }
      break;
#endif
    default:
      return kAudioHardwareBadObjectError;
  }
  return kAudioHardwareUnknownPropertyError;
}

static bool settable(AudioObjectID object, AudioObjectPropertySelector selector) {
#if IDROID_AUDIO_MAC
  if (object == kObjDevice)
    return selector == kAudioDevicePropertyNominalSampleRate || selector == kAudioDevicePropertyBufferFrameSize;
  if (object == kObjStream)
    return selector == kAudioStreamPropertyIsActive || selector == kAudioStreamPropertyVirtualFormat ||
           selector == kAudioStreamPropertyPhysicalFormat;
  if (object == kObjVolume)
    return selector == kAudioLevelControlPropertyScalarValue || selector == kAudioLevelControlPropertyDecibelValue;
  if (object == kObjMute) return selector == kAudioBooleanControlPropertyValue;
#else
  if ((object == kObjInput || object == kObjMic || object == kObjSource || object == kObjMicVolume) && !mic_available())
    return false;
  if (object == kObjMicVolume)
    return selector == kAudioLevelControlPropertyScalarValue || selector == kAudioLevelControlPropertyDecibelValue;
  if (object == kObjSource) return selector == kAudioSelectorControlPropertyCurrentItem;
  if (is_apple_tv() && (object == kObjActuator || object == kObjActuatorStream)) return false;
  if (object == kObjDevice || object == kObjActuator || object == kObjInput || object == kObjReceiver)
    return selector == kAudioDevicePropertyNominalSampleRate;
  if (object == kObjStream || object == kObjActuatorStream || object == kObjReceiverStream || object == kObjMic)
    return selector == kAudioStreamPropertyIsActive || selector == kAudioStreamPropertyVirtualFormat ||
           selector == kAudioStreamPropertyPhysicalFormat;
#endif
  return false;
}

// What the server asks for and the device does not have, once each: how to learn what the
// layers above (Virtual Audio) expect of a built-in device.
static void note_unknown(AudioObjectID object, const AudioObjectPropertyAddress* a) {
  static UInt32 seen[64][2];
  static int count;
  pthread_mutex_lock(&gLock);
  bool is_new = count < 64;
  for (int i = 0; i < count && is_new; ++i) is_new = !(seen[i][0] == object && seen[i][1] == a->mSelector);
  if (is_new) {
    seen[count][0] = object;
    seen[count++][1] = a->mSelector;
  }
  pthread_mutex_unlock(&gLock);
  char sel[5], scope[5];
  if (is_new)
    os_log_debug(gLog, "object %u has no property '%{public}s' (scope '%{public}s', element %u)", object,
           fourcc(a->mSelector, sel), fourcc(a->mScope, scope), a->mElement);
}

static Boolean HasProperty(AudioServerPlugInDriverRef driver, AudioObjectID object, pid_t client,
                           const AudioObjectPropertyAddress* address) {
  UInt32 size = 0;
  bool has = property(object, address, 0, NULL, 0, &size, NULL) == kAudioHardwareNoError;
  if (!has) note_unknown(object, address);
  return has;
}

static OSStatus IsPropertySettable(AudioServerPlugInDriverRef driver, AudioObjectID object, pid_t client,
                                   const AudioObjectPropertyAddress* address, Boolean* outIsSettable) {
  UInt32 size = 0;
  OSStatus err = property(object, address, 0, NULL, 0, &size, NULL);
  if (err == kAudioHardwareNoError) *outIsSettable = settable(object, address->mSelector);
  return err;
}

static OSStatus GetPropertyDataSize(AudioServerPlugInDriverRef driver, AudioObjectID object, pid_t client,
                                    const AudioObjectPropertyAddress* address, UInt32 qualifierSize,
                                    const void* qualifier, UInt32* outDataSize) {
  return property(object, address, qualifierSize, qualifier, 0, outDataSize, NULL);
}

static OSStatus GetPropertyData(AudioServerPlugInDriverRef driver, AudioObjectID object, pid_t client,
                                const AudioObjectPropertyAddress* address, UInt32 qualifierSize, const void* qualifier,
                                UInt32 inDataSize, UInt32* outDataSize, void* outData) {
  if (!outData) return kAudioHardwareIllegalOperationError;
  return property(object, address, qualifierSize, qualifier, inDataSize, outDataSize, outData);
}

static OSStatus SetPropertyData(AudioServerPlugInDriverRef driver, AudioObjectID object, pid_t client,
                                const AudioObjectPropertyAddress* address, UInt32 qualifierSize, const void* qualifier,
                                UInt32 inDataSize, const void* inData) {
  char sel[5];
  os_log_debug(gLog, "set '%{public}s' of object %u (%u bytes)", fourcc(address->mSelector, sel), object, inDataSize);
  if (!settable(object, address->mSelector)) return kAudioHardwareUnsupportedOperationError;
  switch (address->mSelector) {
    case kAudioDevicePropertyNominalSampleRate:
      if (inDataSize != sizeof(Float64)) return kAudioHardwareBadPropertySizeError;
      return *(const Float64*)inData == kSampleRate ? kAudioHardwareNoError : kAudioHardwareIllegalOperationError;
    case kAudioStreamPropertyIsActive:
      return kAudioHardwareNoError;
#if !IDROID_AUDIO_MAC
    case kAudioSelectorControlPropertyCurrentItem: {
      if (!inDataSize || inDataSize % sizeof(UInt32)) return kAudioHardwareBadPropertySizeError;
      const UInt32 wanted = inDataSize / sizeof(UInt32);
      pthread_mutex_lock(&gLock);
      const bool changed = mic_select(inData, wanted);
      pthread_mutex_unlock(&gLock);
      if (changed && gHost) {
        static const AudioObjectPropertyAddress current = {
            kAudioSelectorControlPropertyCurrentItem, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain};
        gHost->PropertiesChanged(gHost, kObjSource, 1, &current);
        os_log(gLog, "DigitalMic: %u data source(s) selected, first '%{public}s'", wanted,
               fourcc(*(const UInt32*)inData, sel));
      }
      return kAudioHardwareNoError;
    }
    case kAudioLevelControlPropertyScalarValue:
    case kAudioLevelControlPropertyDecibelValue: {
      if (inDataSize != sizeof(Float32)) return kAudioHardwareBadPropertySizeError;
      const Float32 raw = *(const Float32*)inData;
      const float v = address->mSelector == kAudioLevelControlPropertyScalarValue ? mic_clamp(raw) : mic_scalar(raw);
      if (atomic_exchange(&gMicScalar, v) != v && gHost) {
        static const AudioObjectPropertyAddress changed[2] = {
            {kAudioLevelControlPropertyScalarValue, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain},
            {kAudioLevelControlPropertyDecibelValue, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain},
        };
        gHost->PropertiesChanged(gHost, kObjMicVolume, 2, changed);
        os_log(gLog, "DigitalMic: input volume %.2f (%.1f dB)", v, mic_db(v));
      }
      return kAudioHardwareNoError;
    }
#endif
#if IDROID_AUDIO_MAC
    case kAudioDevicePropertyBufferFrameSize: {
      if (inDataSize != sizeof(UInt32)) return kAudioHardwareBadPropertySizeError;
      UInt32 frames = *(const UInt32*)inData;
      if (frames < kMinBufferFrames) frames = kMinBufferFrames;
      if (frames > kMaxBufferFrames) frames = kMaxBufferFrames;
      bool changed = false;
      pthread_mutex_lock(&gLock);
      if (gBufferFrames != frames) {
        gBufferFrames = frames;
        changed = true;
      }
      pthread_mutex_unlock(&gLock);
      if (changed && gHost) {
        static const AudioObjectPropertyAddress addr = {
            kAudioDevicePropertyBufferFrameSize, kAudioObjectPropertyScopeGlobal, kAudioObjectPropertyElementMain};
        gHost->PropertiesChanged(gHost, kObjDevice, 1, &addr);
      }
      return kAudioHardwareNoError;
    }
    case kAudioLevelControlPropertyScalarValue:
    case kAudioLevelControlPropertyDecibelValue: {
      if (inDataSize != sizeof(Float32)) return kAudioHardwareBadPropertySizeError;
      Float32 raw = *(const Float32*)inData;
      float v = address->mSelector == kAudioLevelControlPropertyScalarValue ? clamp_scalar(raw) : db_to_scalar(raw);
      pthread_mutex_lock(&gLock);
      gVolume = v;
      pthread_mutex_unlock(&gLock);
      volume_report(v);
      notify_volume_changed();
      return kAudioHardwareNoError;
    }
    case kAudioBooleanControlPropertyValue: {
      if (inDataSize != sizeof(UInt32)) return kAudioHardwareBadPropertySizeError;
      bool muted = *(const UInt32*)inData != 0;
      bool prev = atomic_exchange(&gMuted, muted);
      if (prev != muted) notify_mute_changed();
      return kAudioHardwareNoError;
    }
#endif
    default: {  // the stream's format: there is one
      if (inDataSize != sizeof(AudioStreamBasicDescription)) return kAudioHardwareBadPropertySizeError;
      const AudioStreamBasicDescription* f = inData;
#if IDROID_AUDIO_MAC
      const AudioStreamBasicDescription* own = &kFormat;
#else
      const AudioStreamBasicDescription* own =
          object == kObjMic ? &kMicFormat : object == kObjActuatorStream || object == kObjReceiverStream ? &kActuatorFormat : speaker_format();
#endif
      bool same = f->mSampleRate == own->mSampleRate && f->mFormatID == own->mFormatID &&
                  f->mFormatFlags == own->mFormatFlags && f->mChannelsPerFrame == own->mChannelsPerFrame &&
                  f->mBitsPerChannel == own->mBitsPerChannel &&
                  (object != kObjStream || (f->mBytesPerFrame == own->mBytesPerFrame &&
                                            f->mFramesPerPacket == own->mFramesPerPacket &&
                                            f->mBytesPerPacket == own->mBytesPerPacket));
      if (!same)
        os_log(gLog, "format refused: %.0f Hz, flags %#x, %u channels, %u bits", f->mSampleRate, f->mFormatFlags,
               f->mChannelsPerFrame, f->mBitsPerChannel);
      return same ? kAudioHardwareNoError : kAudioDeviceUnsupportedFormatError;
    }
  }
}

// ---- the driver ----

static HRESULT QueryInterface(void* driver, REFIID iid, LPVOID* outInterface);
static ULONG AddRef(void* driver) {
  pthread_mutex_lock(&gLock);
  ULONG n = ++gRefCount;
  pthread_mutex_unlock(&gLock);
  return n;
}
static ULONG Release(void* driver) {
  pthread_mutex_lock(&gLock);
  ULONG n = gRefCount ? --gRefCount : 0;
  pthread_mutex_unlock(&gLock);
  return n;
}

static OSStatus Initialize(AudioServerPlugInDriverRef driver, AudioServerPlugInHostRef host) {
  gHost = host;
#if !IDROID_AUDIO_MAC
  (void)speaker_format();
  gMic = open("/dev/idroid-mic-pcm", O_RDONLY | O_NONBLOCK | O_CLOEXEC);
  if (gMic < 0) {
    mic_open_failed("PCM", errno);
  } else {
    gDemand = open("/dev/idroid-mic-demand", O_RDWR | O_NONBLOCK | O_CLOEXEC);
    if (gDemand < 0) {
      const int error = errno;
      close(gMic);
      gMic = -1;
      mic_open_failed("demand", error);
    }
  }
  os_log(gLog, "device 'DigitalMic': %{public}s",
         mic_available() ? "input ready for publication (device 7, stream 6)" : "input not published");
#endif
  mach_timebase_info_data_t tb;
  mach_timebase_info(&tb);
  gHostTicksPerFrame = (1e9 / kSampleRate) * tb.denom / tb.numer;
  signal(SIGPIPE, SIG_IGN);
  gSpeaker = open("/dev/idroid-audio", O_WRONLY | O_CLOEXEC);
  // IDAU sample width identifies the wire encoding: 16 = signed PCM, 32 = IEEE float.
#if IDROID_AUDIO_MAC
  const UInt32 bits = 16;
#else
  const UInt32 bits = gSpeakerFormat.mBitsPerChannel;
#endif
  const UInt32 format[4] = {0x55414449 /* 'IDAU' */, (UInt32)kSampleRate, kChannels, bits};
  if (gSpeaker >= 0 && !speaker_record(gSpeaker, format, sizeof format)) { close(gSpeaker); gSpeaker = -1; }
#if IDROID_AUDIO_MAC
  const bool use_volume_link = true;
#else
  const bool use_volume_link = !is_apple_tv();
#endif
  if (use_volume_link) {
    gVolumeDev = open("/dev/idroid-volume", O_RDWR | O_CLOEXEC);
    if (gVolumeDev >= 0) {
      int one = 1;
      setsockopt(gVolumeDev, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof one);  // a host that went: EPIPE
    }
    if (gVolumeDev >= 0) {
#if !IDROID_AUDIO_MAC
      gVolume = system_volume();
      if (gVolume >= 0) volume_report(gVolume);  // what iOS has now, before the first change
#endif
#if !IDROID_AUDIO_MAC
      if (pipe(gWake) == 0) {
        for (int i = 0; i < 2; ++i) {
          fcntl(gWake[i], F_SETFL, O_NONBLOCK);
          fcntl(gWake[i], F_SETFD, FD_CLOEXEC);
        }
      }
#endif
      pthread_t t;
      if (pthread_create(&t, NULL, volume_reader, NULL) == 0) pthread_detach(t);
    }
  }
#if IDROID_AUDIO_MAC
  os_log(gLog, "device '%{public}@', %.0f Hz, %d channels, 16-bit: %{public}s", kDeviceUID, kSampleRate, kChannels,
         gSpeaker >= 0 ? "ready" : "no /dev/idroid-audio, the sound goes nowhere");
#else
  os_log(gLog, "device '%{public}@', %.0f Hz, %u channels (-> %d ch out), %u-bit: %{public}s",
         is_apple_tv() ? kHDMIUID : kDeviceUID, kSampleRate,
         gSpeakerChannels, kChannels, bits, gSpeaker >= 0 ? "ready" : "no /dev/idroid-audio, the sound goes nowhere");
#endif
  return kAudioHardwareNoError;
}

static OSStatus CreateDevice(AudioServerPlugInDriverRef driver, CFDictionaryRef description,
                             const AudioServerPlugInClientInfo* client, AudioObjectID* outDevice) {
  return kAudioHardwareUnsupportedOperationError;
}
static OSStatus DestroyDevice(AudioServerPlugInDriverRef driver, AudioObjectID device) {
  return kAudioHardwareUnsupportedOperationError;
}
static OSStatus AddDeviceClient(AudioServerPlugInDriverRef driver, AudioObjectID device,
                                const AudioServerPlugInClientInfo* client) {
  return kAudioHardwareNoError;
}
static OSStatus RemoveDeviceClient(AudioServerPlugInDriverRef driver, AudioObjectID device,
                                   const AudioServerPlugInClientInfo* client) {
  return kAudioHardwareNoError;
}
static OSStatus PerformDeviceConfigurationChange(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt64 action,
                                                 void* info) {
  return kAudioHardwareNoError;
}
static OSStatus AbortDeviceConfigurationChange(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt64 action,
                                               void* info) {
  return kAudioHardwareNoError;
}

static int device_index(AudioObjectID device) {
#if IDROID_AUDIO_MAC
  return device == kObjDevice ? kSpeaker : -1;
#else
  if (device == kObjInput) return mic_available() ? kInput : -1;
  if (device == kObjActuator) return is_apple_tv() ? -1 : kActuator;
  if (device == kObjReceiver) return is_apple_tv() ? -1 : kReceiver;
  return device == kObjDevice ? kSpeaker : -1;
#endif
}

static OSStatus StartIO(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt32 client) {
  const int i = device_index(device);
  if (i < 0) return kAudioHardwareBadObjectError;
  pthread_mutex_lock(&gLock);
  if (gIOClients[i]++ == 0) {
    gPeriods[i] = 0;
    gAnchorHostTime[i] = mach_absolute_time();
    ++gClockSeed[i];
#if !IDROID_AUDIO_MAC
    if (i == kInput) {
      // Bound the work spent draining stale audio from the previous recording.
      char stale[4096];
      for (int j = 0; j < 16 && read(gMic, stale, sizeof stale) > 0; ++j) {}
    }
    if (i == kReceiver) output_route(kReceiver);
    volume_wake();
    if (i == kActuator) haptic_open();  // anew: the app that was there may be gone, or back
#endif
  }
  UInt32 n = gIOClients[i];
  pthread_mutex_unlock(&gLock);
  os_log(gLog, "device %u: IO started (client %u, %u running)", device, client, n);
  return kAudioHardwareNoError;
}

static OSStatus StopIO(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt32 client) {
  const int i = device_index(device);
  if (i < 0) return kAudioHardwareBadObjectError;
  pthread_mutex_lock(&gLock);
  if (gIOClients[i] && --gIOClients[i] == 0) gStoppedHostTime[i] = mach_absolute_time();
  UInt32 n = gIOClients[i];
#if !IDROID_AUDIO_MAC
  if (i == kReceiver && !n && !atomic_load(&gCall)) output_route(kSpeaker);
#endif
  pthread_mutex_unlock(&gLock);
  os_log(gLog, "device %u: IO stopped (client %u, %u running)", device, client, n);
  return kAudioHardwareNoError;
}

// The clock: sample kPeriodFrames * n was at the anchor plus n periods of host time.
static OSStatus GetZeroTimeStamp(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt32 client,
                                 Float64* outSampleTime, UInt64* outHostTime, UInt64* outSeed) {
  const int i = device_index(device);
  if (i < 0) return kAudioHardwareBadObjectError;
  const Float64 ticks_per_period = gHostTicksPerFrame * kPeriodFrames;
  pthread_mutex_lock(&gLock);
  UInt64 now = gIOClients[i] ? mach_absolute_time() : gStoppedHostTime[i];
  // The most recent period is the one now falls in: after a stall (a descheduled
  // IO thread, a busy machine) whole periods are gone, and the HAL's clock needs
  // the mapping at once, not one period per call.
  if (gAnchorHostTime[i] && ticks_per_period > 0 && now > gAnchorHostTime[i]) {
    UInt64 periods = (UInt64)((now - gAnchorHostTime[i]) / ticks_per_period);
    if (periods > gPeriods[i]) gPeriods[i] = periods;
  }
  *outSampleTime = (Float64)(gPeriods[i] * kPeriodFrames);
  *outHostTime = gAnchorHostTime[i] + (UInt64)(gPeriods[i] * ticks_per_period);
  *outSeed = gClockSeed[i];
  pthread_mutex_unlock(&gLock);
  return kAudioHardwareNoError;
}

static OSStatus WillDoIOOperation(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt32 client,
                                  UInt32 operation, Boolean* outWillDo, Boolean* outWillDoInPlace) {
  *outWillDo = operation == kAudioServerPlugInIOOperationWriteMix;
#if !IDROID_AUDIO_MAC
  if (device == kObjInput) *outWillDo = mic_available() && operation == kAudioServerPlugInIOOperationReadInput;
#endif
  *outWillDoInPlace = true;
  return kAudioHardwareNoError;
}

static OSStatus BeginIOOperation(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt32 client,
                                 UInt32 operation, UInt32 frames, const AudioServerPlugInIOCycleInfo* cycle) {
  return kAudioHardwareNoError;
}

#if !IDROID_AUDIO_MAC
static int16_t clamp_s16(int32_t v) {
  if (v > 32767) return 32767;
  if (v < -32768) return -32768;
  return (int16_t)v;
}
#endif

static OSStatus DoIOOperation(AudioServerPlugInDriverRef driver, AudioObjectID device, AudioObjectID stream,
                              UInt32 client, UInt32 operation, UInt32 frames, const AudioServerPlugInIOCycleInfo* cycle,
                              void* mainBuffer, void* secondaryBuffer) {
#if !IDROID_AUDIO_MAC
  if (operation == kAudioServerPlugInIOOperationReadInput && device == kObjInput && stream == kObjMic) {
    if (!mainBuffer || frames == 0) return kAudioHardwareNoError;
    // Never wait for the host on the real-time thread. Missing frames stay silent.
    size_t size = (size_t)frames * kMicFormat.mBytesPerFrame;
    memset(mainBuffer, 0, size);
    if (mic_available()) {
      write(gDemand, "R", 1);
      const ssize_t got = read(gMic, mainBuffer, (size_t)frames * kBytesPerFrame);
      if (got > 0) mic_spread((int16_t*)mainBuffer, (size_t)got / kBytesPerFrame);
    }
    return kAudioHardwareNoError;
  }
#endif
  if (operation != kAudioServerPlugInIOOperationWriteMix) return kAudioHardwareNoError;
#if !IDROID_AUDIO_MAC
  if (stream == kObjActuatorStream) {
    // A cycle the app has no room for is lost; where there is no app, volume_reader looks for it.
    if (!atomic_load(&gHapticGone) &&
        write(gHaptic, mainBuffer, (size_t)frames * kActuatorFormat.mBytesPerFrame) < 0 && errno != EAGAIN)
      atomic_store(&gHapticGone, true);
    return kAudioHardwareNoError;
  }
#endif
#if !IDROID_AUDIO_MAC
  if (stream == kObjReceiverStream) {
    if (mainBuffer && frames && gSpeaker >= 0) receiver_mix(mainBuffer, frames);
    return kAudioHardwareNoError;
  }
#endif
  if (stream != kObjStream) return kAudioHardwareNoError;
  if (gSpeaker < 0) return kAudioHardwareNoError;
#if IDROID_AUDIO_MAC
  if (atomic_load(&gMuted) || !mainBuffer || frames == 0) return kAudioHardwareNoError;
  const Float32* src = (const Float32*)mainBuffer;
  int16_t pcm[kMaxBufferFrames * kChannels];
  UInt32 done = 0;
  while (done < frames) {
    UInt32 chunk = frames - done;
    if (chunk > kMaxBufferFrames) chunk = kMaxBufferFrames;
    size_t samples = (size_t)chunk * kChannels;
    const Float32* in = src + (size_t)done * kChannels;
    for (size_t i = 0; i < samples; ++i) {
      float s = in[i];
      if (s > 1.0f) s = 1.0f;
      else if (s < -1.0f) s = -1.0f;
      pcm[i] = (int16_t)(s * 32767.0f);
    }
    write(gSpeaker, pcm, (size_t)chunk * kBytesPerFrame);
    done += chunk;
  }
#else
  if (!mainBuffer || frames == 0) return kAudioHardwareNoError;
  if (gSpeakerChannels == kChannels) {
    // The mix, in the stream's format. A write that is not taken (nobody reads fast enough)
    // is a cycle lost: this thread does not wait.
    speaker_mix(mainBuffer, frames);
  } else {
    // Downmix 4-channel speaker DSP output to 2-channel stereo for /dev/idroid-audio.
    // On 2-speaker iPads (e.g. iPad mini 6) the DSP graph writes stereo to channels 0/1
    // and zeros to 2/3; summing pairs with saturation preserves full amplitude there and
    // combines woofer/tweeter pairs on 4-speaker iPads without attenuation.
    const int16_t* src = (const int16_t*)mainBuffer;
    int16_t stereo[512 * kChannels];
    UInt32 done = 0;
    while (done < frames) {
      UInt32 chunk = frames - done;
      if (chunk > 512) chunk = 512;
      const int16_t* in = src + (size_t)done * gSpeakerChannels;
      for (UInt32 i = 0; i < chunk; ++i) {
        stereo[i * 2 + 0] = clamp_s16((int32_t)in[i * 4 + 0] + (int32_t)in[i * 4 + 2]);
        stereo[i * 2 + 1] = clamp_s16((int32_t)in[i * 4 + 1] + (int32_t)in[i * 4 + 3]);
      }
      if (write(gSpeaker, stereo, (size_t)chunk * kBytesPerFrame) < 0) break;
      done += chunk;
    }
  }
#endif
  return kAudioHardwareNoError;
}

static OSStatus EndIOOperation(AudioServerPlugInDriverRef driver, AudioObjectID device, UInt32 client, UInt32 operation,
                               UInt32 frames, const AudioServerPlugInIOCycleInfo* cycle) {
  return kAudioHardwareNoError;
}

static AudioServerPlugInDriverInterface gInterface = {
    NULL,
    QueryInterface,
    AddRef,
    Release,
    Initialize,
    CreateDevice,
    DestroyDevice,
    AddDeviceClient,
    RemoveDeviceClient,
    PerformDeviceConfigurationChange,
    AbortDeviceConfigurationChange,
    HasProperty,
    IsPropertySettable,
    GetPropertyDataSize,
    GetPropertyData,
    SetPropertyData,
    StartIO,
    StopIO,
    GetZeroTimeStamp,
    WillDoIOOperation,
    BeginIOOperation,
    DoIOOperation,
    EndIOOperation,
};
static AudioServerPlugInDriverInterface* gInterfacePtr = &gInterface;
static AudioServerPlugInDriverRef gDriver = &gInterfacePtr;

static HRESULT QueryInterface(void* driver, REFIID iid, LPVOID* outInterface) {
  CFUUIDRef wanted = CFUUIDCreateFromUUIDBytes(NULL, iid);
  bool ours = CFEqual(wanted, IUnknownUUID) || CFEqual(wanted, kAudioServerPlugInDriverInterfaceUUID);
  CFRelease(wanted);
  if (!ours) {
    *outInterface = NULL;
    return E_NOINTERFACE;
  }
  AddRef(driver);
  *outInterface = gDriver;
  return S_OK;
}

// The factory named in Info.plist (CFPlugInFactories).
void* IDroidAudio_Create(CFAllocatorRef allocator, CFUUIDRef requestedType) {
  if (!CFEqual(requestedType, kAudioServerPlugInTypeUUID)) return NULL;
  if (!gLog) gLog = os_log_create("dev.idroid.audio", "driver");
  return gDriver;
}
