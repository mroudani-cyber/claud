// SPDX-License-Identifier: APSL-2.0
// Adapted from ios-hyper components/faceid/faceunlockd.m (e4de8063c198cef4b664f298fb3487a9525d21e3).
/*
 * oneios-faceunlockd: who decides whether the face in front of the phone is the owner's, for the lock screen's Face ID
 * and for Settings' enrolment. It started as iOS 16.5's Enable Face ID 1.0 (com.ioshyper.faceid) engine.
 *
 * A root daemon (launchd job org.oneios.faceunlockd). SpringBoard (liboneios-faceid) asks for a SCAN when the screen
 * comes on with the phone locked; Settings' Face ID pane asks for an ENROLL. Nothing else may ask: requests come over a
 * UNIX socket (sandboxed apps cannot reach /var/run), and the asking process must be SpringBoard or Settings (its
 * executable path, from the socket's peer pid). It never unlocks anything itself: it answers MATCH / NOMATCH, and
 * SpringBoard's library hands a MATCH to the passcode (OneiOSPasscodeUnlockByFace).
 *
 * The eyes are the host's (runtime/xnuhost/src/ikernel_host/face_link.rs). Apple's own faceprint cannot run here: 24C69
 * has its networks for the Neural Engine only, without CPU weights. While asked to, the host looks at the front camera
 * and sends one record a picture through /dev/oneios-face-camera: a face or none, its size, the head's turn and 128
 * numbers that describe it. No picture comes here, and nothing leaves: the enrolled descriptions stay in STORE_PATH
 * (0600, root), and the host keeps nothing.
 *
 * Protocol (one text line each way, then more lines for ENROLL):
 *   LEARN       -> LEARNED | NOTHING   (the passcode was right: the face that just missed is the owner's)
 *   SCAN <ms>   -> MATCH <score> | NOMATCH <best score> | NOFACE | NOTENROLLED | ERROR <why>
 *   ENROLL      -> PROGRESS <n> <N> <yaw> <pitch> (each print taken) ... then ENROLLED <N> | ERROR <why>
 *   ENROLL APPEND  the same, the prints added to the ones there (Apple's second Face ID scan)
 *   ENROLL ... FACES  also FACE <found> <yaw> <pitch> <roll> <width> for every picture (Apple's screen)
 *   DONE        during an ENROLL: finish with what was seen so far (with nothing yet: at the first face)
 *   RESET       -> OK
 *   STATUS      -> STATUS <enrolled prints> <threshold>
 * A client that closes its end cancels a SCAN or ENROLL (the camera goes down at once).
 *
 * Store: org.oneios.faceunlock.plist { prints: [data 128 x float32], learned: [the same], threshold: number, revision:
 * number }, mode 0600. The learned ones come from use: a match that was a little off, or the face that missed just before
 * the right passcode. They must stay like the enrolled ones and count for less, so a stranger cannot be learned step by step.
 * The threshold, 0.50, was measured with the host's networks on 1000 photos of 250 people (Labeled Faces in the Wild):
 * none of 498000 pairs of different people reached it, and 93 % of single pairs of the same person, in other light,
 * years and cameras, did. A flat camera cannot tell a face from a good photo of it.
 */
#import <objc/message.h>
#import <objc/runtime.h>
#import <Foundation/Foundation.h>
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <poll.h>
#include <signal.h>
#include <spawn.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <mach/mach_time.h>
#include <mach-o/dyld.h>
#include <unistd.h>

#define SOCKET_PATH     "/var/run/org.oneios.faceunlockd.sock"
#define STORE_PATH      "/private/var/mobile/Library/Preferences/org.oneios.faceunlock.plist"
#define CAMERA_PATH     "/dev/oneios-face-camera"
#define GESTALT_CACHE   "/private/var/containers/Shared/SystemGroup/systemgroup.com.apple.mobilegestaltcache/Library/Caches/com.apple.MobileGestalt.plist"
#define PEARL_CACHE_KEY "8olRm6C1xqr7AJGpLRnpSw" /* MGCopyAnswer("PearlIDCapability") */
#define PRINT_FLOATS    128
#define DEFAULT_THRESH  0.50
#define STRANGER_MS     2500
#define ENGINE_REVISION 20211UL         /* what made the prints: SFace 2021dec on the host (Apple's revisions are 0xDECAF0xx) */
#define LEARNED_MOST    8
#define LEARNED_MORE    0.04            /* a learned print asks for this much more than an enrolled one */
#define LEARNED_LEAST   0.34            /* and for this much likeness to the enrolled ones */
#define MIN_WIDTH       0.20            /* a smaller face is too far away to describe */

int proc_pidpath(int pid, void *buffer, uint32_t buffersize);
#ifndef LOCAL_PEERPID
#define LOCAL_PEERPID   0x002
#endif
#ifndef SOL_LOCAL
#define SOL_LOCAL       0
#endif

static void
say(const char *fmt, ...)
{
	char line[400];
	va_list ap;
	va_start(ap, fmt);
	int n = vsnprintf(line, sizeof(line) - 1, fmt, ap);
	va_end(ap);
	if (n < 0) {
		return;
	}
	n = n > (int)sizeof(line) - 2 ? (int)sizeof(line) - 2 : n;
	line[n++] = '\n';
	/* launchd captures stderr in the daemon's persistent log. */
	(void)write(STDERR_FILENO, "faceunlockd: ", 13);
	(void)write(STDERR_FILENO, line, (size_t)n);
	static int console = -2;
	if (console == -2) {
		console = open("/dev/console", O_WRONLY | O_NOCTTY | O_NONBLOCK);
	}
	if (console >= 0) {
		write(console, "faceunlockd: ", 13);
		write(console, line, (size_t)n);
	}
}

static double
ms_since(uint64_t t)
{
	static mach_timebase_info_data_t tb;
	if (tb.denom == 0) {
		mach_timebase_info(&tb);
	}
	return (double)(mach_absolute_time() - t) * tb.numer / tb.denom / 1e6;
}

static double
cosine(NSData *a, NSData *b)
{
	const float *x = a.bytes, *y = b.bytes;
	double s = 0;
	for (int i = 0; i < PRINT_FLOATS; i++) {
		s += (double)x[i] * y[i];
	}
	return s;
}

/* ---- the store: root's own file, 0600, written in one piece -------------------------------------------------------- */

static NSMutableArray *prints;
static NSMutableArray *learned;         /* the owner in other light, with glasses, a beard: made by use (remember()) */
static double threshold = DEFAULT_THRESH;
static NSUInteger store_revision;       /* what the prints were made with (0: unknown) */

static void
load_store(void)
{
	NSData *data = [NSData dataWithContentsOfFile:@STORE_PATH];
	id d = data.length ? [NSPropertyListSerialization propertyListWithData:data options:0 format:NULL error:NULL] : nil;
	prints = [NSMutableArray array];
	learned = [NSMutableArray array];
	if (![d isKindOfClass:NSDictionary.class]) {
		d = @{};
	}
	id list = d[@"prints"];
	for (id p in [list isKindOfClass:NSArray.class] ? list : @[]) {
		if ([p isKindOfClass:NSData.class] && [p length] == PRINT_FLOATS * sizeof(float)) {
			[prints addObject:p];
		}
	}
	list = d[@"learned"];
	for (id p in [list isKindOfClass:NSArray.class] ? list : @[]) {
		if ([p isKindOfClass:NSData.class] && [p length] == PRINT_FLOATS * sizeof(float) && learned.count < LEARNED_MOST) {
			[learned addObject:p];
		}
	}
	store_revision = [d[@"revision"] isKindOfClass:NSNumber.class] ? [d[@"revision"] unsignedIntegerValue] : 0;
	/* (a threshold belongs to the engine it was set for) */
	threshold = store_revision == ENGINE_REVISION && [d[@"threshold"] isKindOfClass:NSNumber.class] ?
	    [d[@"threshold"] doubleValue] : DEFAULT_THRESH;
	if (!(threshold >= 0.45 && threshold <= 0.95)) {
		threshold = DEFAULT_THRESH;
	}
	struct stat st;
	if (stat(STORE_PATH, &st) == 0 && (st.st_mode & 0777) != 0600) {
		chmod(STORE_PATH, 0600);        /* (a file of 16.5's tweak could be 0644 for a moment) */
	}
}

static BOOL
save_store(void)
{
	NSDictionary *d = @{ @"prints": prints, @"learned": learned, @"threshold": @(threshold), @"revision": @(ENGINE_REVISION) };
	NSData *data = [NSPropertyListSerialization dataWithPropertyList:d format:NSPropertyListBinaryFormat_v1_0 options:0 error:NULL];
	const char *tmp = STORE_PATH ".new";
	unlink(tmp);
	int fd = data ? open(tmp, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0600) : -1;
	BOOL ok = NO;
	if (fd >= 0) {
		ok = fchmod(fd, 0600) == 0 && write(fd, data.bytes, data.length) == (ssize_t)data.length && fsync(fd) == 0;
		close(fd);
		ok = ok && rename(tmp, STORE_PATH) == 0;
	}
	if (!ok) {
		say("the store cannot be written: %s", strerror(errno));
		unlink(tmp);
	} else {
		store_revision = ENGINE_REVISION;
	}
	return ok;
}

/* the prints this engine can compare with: its own */
static BOOL
prints_usable(void)
{
	return prints.count > 0 && store_revision == ENGINE_REVISION;
}

/* ---- the host's eyes ------------------------------------------------------------------------------------------------- */

/* one picture's record, as the host writes it (face_link.rs) */
struct record {
	uint32_t found;
	float width, yaw, pitch;
	float print[PRINT_FLOATS];
};
_Static_assert(sizeof(struct record) == 528, "the host's record");

struct camera {
	int fd;
	int pictures, faces, opened;
	size_t got;             /* bytes of the next record that are here */
	struct record part;
};

static void
camera_close(struct camera *c)
{
	if (c->fd >= 0) {
		close(c->fd);   /* (the host stops the camera, if it runs for this alone) */
		c->fd = -1;
	}
}

static BOOL client_gone(int s);

/*
 * The next record, until `t0` is `ms` ago or the client is gone. The host ends a connection when the camera's owner
 * changes (Settings' viewfinder opens, another app takes the camera): then it is asked again.
 */
static BOOL
camera_next(struct camera *c, struct record *out, uint64_t t0, double ms, int client)
{
	while (ms_since(t0) < ms && !client_gone(client)) {
		if (c->fd < 0) {
			c->fd = open(CAMERA_PATH, O_RDWR | O_CLOEXEC);
			if (c->fd < 0) {
				if (c->opened++ == 0) {
					say("camera: %s: %s", CAMERA_PATH, strerror(errno));
				}
				usleep(250 * 1000);
				continue;
			}
			c->opened++;
			c->got = 0;
		}
		struct pollfd p = { .fd = c->fd, .events = POLLIN };
		int r = poll(&p, 1, 100);
		if (r == 0 || (r < 0 && errno == EINTR)) {
			continue;
		}
		ssize_t n = r < 0 ? -1 : read(c->fd, (char *)&c->part + c->got, sizeof(c->part) - c->got);
		if (n <= 0) {
			if (n < 0 && (errno == EINTR || errno == EAGAIN)) {
				continue;
			}
			camera_close(c);
			usleep(250 * 1000);
			continue;
		}
		c->got += (size_t)n;
		if (c->got < sizeof(c->part)) {
			continue;
		}
		c->got = 0;
		*out = c->part;
		c->pictures++;
		if (out->found) {
			double n2 = 0;
			for (int i = 0; i < PRINT_FLOATS; i++) {
				n2 += (double)out->print[i] * out->print[i];
			}
			/* (a description has length 1) */
			out->found = n2 > 0.98 && n2 < 1.02 && out->width > 0 && isfinite(out->yaw) && isfinite(out->pitch);
			c->faces += out->found != 0;
		}
		return YES;
	}
	return NO;
}

/* ---- the client ---------------------------------------------------------------------------------------------------------- */

/* (only an enrolment's client says more, once: DONE) */
static BOOL
client_done(int s)
{
	char b[8];
	ssize_t n = recv(s, b, sizeof(b), MSG_DONTWAIT);
	return n > 0 && b[0] == 'D';
}

static BOOL
client_gone(int s)
{
	struct pollfd p = { .fd = s, .events = POLLIN };
	if (poll(&p, 1, 0) <= 0) {
		return NO;
	}
	char ch;
	ssize_t r = recv(s, &ch, 1, MSG_PEEK | MSG_DONTWAIT);
	return r == 0 || (p.revents & (POLLHUP | POLLERR));
}

static BOOL
reply(int s, const char *fmt, ...)
{
	char line[200];
	va_list ap;
	va_start(ap, fmt);
	int n = vsnprintf(line, sizeof(line) - 1, fmt, ap);
	va_end(ap);
	if (n < 0) {
		return NO;
	}
	n = n > (int)sizeof(line) - 2 ? (int)sizeof(line) - 2 : n;
	line[n++] = '\n';
	return send(s, line, (size_t)n, 0) == n;
}

static double best_of(NSArray *list, NSData *fp);
static NSData *average_of(NSArray *list);

static NSData *missed;                  /* the best face of the last scan that did not match, and when */
static double missed_score;
static uint64_t missed_at;

/* how much a print is like the enrolled face: the nearest of its angles, or their middle */
static double
enrolled_score(NSData *fp, NSData *middle)
{
	return fmax(best_of(prints, fp), cosine(fp, middle));
}

/* the whole decision: >= threshold is the owner */
static double
owner_score(NSData *fp, NSData *middle)
{
	double own = enrolled_score(fp, middle);
	if (own >= threshold || own < LEARNED_LEAST || !learned.count) {
		return own;
	}
	return fmax(own, best_of(learned, fp) - LEARNED_MORE);
}

/* keeps a print of the owner that the others do not cover yet; the oldest goes */
static BOOL
remember(NSData *fp)
{
	if (fmax(best_of(learned, fp), best_of(prints, fp)) > 0.80) {
		return NO;
	}
	[learned addObject:fp];
	if (learned.count > LEARNED_MOST) {
		[learned removeObjectAtIndex:0];
	}
	return save_store();
}

static void
do_learn(int s)
{
	BOOL kept = NO;
	if (missed && prints_usable() && missed_score >= LEARNED_LEAST && ms_since(missed_at) < 25000) {
		kept = remember(missed);
		say("learn: the face missed with %.3f %s (%lu learned)", missed_score, kept ? "kept" : "known", (unsigned long)learned.count);
	}
	missed = nil;
	reply(s, kept ? "LEARNED" : "NOTHING");
}

static void
do_scan(int s, int ms)
{
	if (!prints_usable()) {
		reply(s, "NOTENROLLED");
		return;
	}
	ms = ms < 500 ? 500 : ms > 10000 ? 10000 : ms;
	struct camera c = { .fd = -1 };
	struct record seen;
	uint64_t t0 = mach_absolute_time();
	double best = -1, first_face = 0, last_yaw = 0, last_pitch = 0;
	BOOL matched = NO;
	NSData *middle = average_of(prints), *last = nil, *best_print = nil;
	missed = nil;
	while (!matched && camera_next(&c, &seen, t0, ms, s)) {
		if (!seen.found || seen.width < MIN_WIDTH) {
			continue;
		}
		@autoreleasepool {
			NSData *fp = [NSData dataWithBytes:seen.print length:sizeof(seen.print)];
			double sc = owner_score(fp, middle);
			/* two pictures of the same pose together carry less noise than either (a dark room) */
			if (sc < threshold && last && hypot(seen.yaw - last_yaw, seen.pitch - last_pitch) < 0.15 && cosine(fp, last) > 0.6) {
				NSData *both = average_of(@[ fp, last ]);
				double sb = owner_score(both, middle);
				if (sb > sc) {
					sc = sb;
					fp = both;
				}
			}
			last = [NSData dataWithBytes:seen.print length:sizeof(seen.print)];
			last_yaw = seen.yaw;
			last_pitch = seen.pitch;
			if (sc > best) {
				best = sc;
				best_print = fp;
			}
			if (!first_face) {
				first_face = ms_since(t0);
			}
		}
		matched = best >= threshold;
		/* a face that is not the owner's: said after a while, so that the padlock shakes and the PIN pad can come */
		if (!matched && first_face && ms_since(t0) - first_face > STRANGER_MS) {
			break;
		}
	}
	camera_close(&c);
	say("scan: %s, best %.3f (threshold %.2f), %d pictures, %d with a face, %.0f ms", matched ? "MATCH" : best > -1 ? "no match" :
	    c.pictures ? "no face" : "NO PICTURES", best, threshold, c.pictures, c.faces, ms_since(t0));
	if (matched) {
		reply(s, "MATCH %.3f", best);
		/* surely the owner, by the enrolled prints alone, yet a little different from them: kept for the next time */
		double own = enrolled_score(best_print, middle);
		if (own >= threshold + 0.02 && own < 0.66 && remember(best_print)) {
			say("learn: a match with %.3f kept (%lu learned)", own, (unsigned long)learned.count);
		}
	} else if (best > -1) {
		missed = best_print;
		missed_score = enrolled_score(best_print, middle);
		missed_at = mach_absolute_time();
		reply(s, "NOMATCH %.3f", best);
	} else if (c.pictures) {
		reply(s, "NOFACE");
	} else {
		reply(s, "ERROR camera");
	}
}

/*
 * ENROLL: Apple's enrolment asks for a slow circle of the head, so the prints are taken at DIFFERENT head angles:
 * ENROLL_ANGLES prints, each at least MIN_TURN from all the earlier ones, or after ANGLE_WAIT ms without a new angle.
 * With "faces" (Apple's screen), every picture is also told as FACE <found> <yaw> <pitch> <roll> <width>, for its
 * "position your face" stage and its coaching. DONE ends it with the prints there are, or at the first one.
 * The same person throughout: a print far from the average is dropped, and of an APPEND (Apple's second scan) those
 * that are not the face of the first scan.
 */
#define ENROLL_ANGLES   6
#define MIN_TURN        0.10
#define ANGLE_WAIT      900
#define ENROLL_MS       45000
#define DONE_MS         8000
#define SAME_AS_ALL     0.50
#define SAME_AS_FIRST   0.40

static double
best_of(NSArray *list, NSData *fp)
{
	double best = -1;
	for (NSData *p in list) {
		double sc = cosine(fp, p);
		best = sc > best ? sc : best;
	}
	return best;
}

static NSData *
average_of(NSArray *list)
{
	float mean[PRINT_FLOATS] = { 0 };
	for (NSData *g in list) {
		const float *v = g.bytes;
		for (int i = 0; i < PRINT_FLOATS; i++) {
			mean[i] += v[i];
		}
	}
	double n2 = 0;
	for (int i = 0; i < PRINT_FLOATS; i++) {
		n2 += (double)mean[i] * mean[i];
	}
	for (int i = 0; i < PRINT_FLOATS; i++) {
		mean[i] = (float)(mean[i] / sqrt(n2 > 0 ? n2 : 1));
	}
	return [NSData dataWithBytes:mean length:sizeof(mean)];
}

static void
do_enroll(int s, BOOL append, BOOL faces)
{
	if (append && !prints_usable()) {
		append = NO;    /* nothing to add to: a first scan */
	}
	say("enroll: start (append %d)", append);
	struct camera c = { .fd = -1 };
	struct record seen;
	NSMutableArray *got = [NSMutableArray array];
	double yaws[ENROLL_ANGLES], pitches[ENROLL_ANGLES], last_print = 0, limit = ENROLL_MS;
	BOOL finish = NO;
	uint64_t t0 = mach_absolute_time();
	while (got.count < ENROLL_ANGLES && !(finish && got.count) && ms_since(t0) < limit && !client_gone(s)) {
		if (!finish && client_done(s)) {
			finish = YES;
			limit = ms_since(t0) + DONE_MS;
			say("enroll: Done after %lu prints", (unsigned long)got.count);
			if (got.count) {
				break;
			}
		}
		if (!camera_next(&c, &seen, t0, fmin(limit, ms_since(t0) + 300), s)) {
			continue;       /* (Done is heard without pictures too) */
		}
		if (faces) {
			reply(s, "FACE %d %.3f %.3f %.3f %.3f", seen.found != 0, seen.yaw, seen.pitch, 0.0, seen.width);
		}
		if (!seen.found || seen.width < MIN_WIDTH) {
			continue;
		}
		BOOL new_angle = ms_since(t0) - last_print >= ANGLE_WAIT;
		if (!new_angle) {
			new_angle = YES;
			for (NSUInteger i = 0; i < got.count; i++) {
				if (hypot(seen.yaw - yaws[i], seen.pitch - pitches[i]) < MIN_TURN) {
					new_angle = NO;
				}
			}
		}
		if (!new_angle) {
			continue;
		}
		yaws[got.count] = seen.yaw;
		pitches[got.count] = seen.pitch;
		[got addObject:[NSData dataWithBytes:seen.print length:sizeof(seen.print)]];
		last_print = ms_since(t0);
		/* + the head angle of this print (radians): Apple's ring wants a 3 x 3 pose grid */
		reply(s, "PROGRESS %lu %d %.3f %.3f", (unsigned long)got.count, ENROLL_ANGLES, seen.yaw, seen.pitch);
	}
	camera_close(&c);
	if (got.count < ENROLL_ANGLES && !finish) {
		say("enroll: %lu of %d angles (%d pictures, %d with a face), not kept", (unsigned long)got.count, ENROLL_ANGLES,
		    c.pictures, c.faces);
		reply(s, "ERROR %s", client_gone(s) ? "cancelled" : !c.pictures ? "camera" : "not enough head angles");
		return;
	}
	if (!got.count) {
		say("enroll: no face seen (%d pictures)", c.pictures);
		reply(s, "ERROR %s", c.pictures ? "no face" : "camera");
		return;
	}
	NSMutableArray *kept = [NSMutableArray array];
	NSData *average = average_of(got);
	double worst = 1;
	for (NSData *g in got) {
		double sc = cosine(g, average);
		worst = sc < worst ? sc : worst;
		if (sc >= SAME_AS_ALL && (!append || best_of(prints, g) >= SAME_AS_FIRST)) {
			[kept addObject:g];
		}
	}
	if (kept.count * 2 < got.count) {
		say("enroll: %lu of %lu prints agree (the worst %.3f), not kept", (unsigned long)kept.count, (unsigned long)got.count, worst);
		reply(s, "ERROR the face changed");
		return;
	}
	if (append) {
		[prints addObjectsFromArray:kept];
	} else {
		prints = kept;
		[learned removeAllObjects];
	}
	BOOL ok = save_store();
	say("enroll: %lu prints kept (%lu new of %lu, the worst %.3f from the average), %d pictures, %d with a face, saved %d",
	    (unsigned long)prints.count, (unsigned long)kept.count, (unsigned long)got.count, worst, c.pictures, c.faces, ok);
	reply(s, ok ? "ENROLLED %lu" : "ERROR saving", (unsigned long)prints.count);
}

/* ---- who may ask ------------------------------------------------------------------------------------------------------- */

static BOOL
allowed_peer(int s)
{
	pid_t pid = 0;
	socklen_t len = sizeof(pid);
	if (getsockopt(s, SOL_LOCAL, LOCAL_PEERPID, &pid, &len) != 0 || pid <= 0) {
		return NO;
	}
	char path[1024] = { 0 };
	if (proc_pidpath(pid, path, sizeof(path)) <= 0) {
		return NO;
	}
	/* (both read in 24A437's root file system, 2026-11-26) */
	static const char *const ok[] = {
		"/System/Library/CoreServices/SpringBoard.app/SpringBoard",
		"/Applications/Preferences.app/Preferences",
	};
	for (size_t i = 0; i < sizeof(ok) / sizeof(ok[0]); i++) {
		if (strcmp(path, ok[i]) == 0) {
			return YES;
		}
	}
	say("refused a request from %s (pid %d)", path, pid);
	return NO;
}

static void
serve(int s)
{
	char line[64];
	size_t n = 0;
	while (n < sizeof(line) - 1) {
		ssize_t r = recv(s, line + n, 1, 0);
		if (r <= 0) {
			return;
		}
		if (line[n] == '\n') {
			break;
		}
		n++;
	}
	line[n] = 0;
	int ms = 0;
	if (sscanf(line, "SCAN %d", &ms) == 1) {
		do_scan(s, ms);
	} else if (strncmp(line, "ENROLL", 6) == 0 && (line[6] == 0 || line[6] == ' ')) {
		/* ENROLL [APPEND] [FACES]: APPEND = Apple's second Face ID scan; FACES = every frame told */
		do_enroll(s, strstr(line, " APPEND") != NULL, strstr(line, " FACES") != NULL);
	} else if (strcmp(line, "LEARN") == 0) {
		do_learn(s);
	} else if (strcmp(line, "RESET") == 0) {
		[prints removeAllObjects];
		[learned removeAllObjects];
		missed = nil;
		save_store();
		say("reset: no face enrolled");
		reply(s, "OK");
	} else if (strcmp(line, "STATUS") == 0) {
		reply(s, "STATUS %lu %.2f", (unsigned long)(prints_usable() ? prints.count : 0), threshold);
	} else {
		reply(s, "ERROR unknown request");
	}
}

/* MobileGestalt reads its CacheExtra before Settings chooses the passcode pane.
 * Watch the cache because MobileGestaltHelper may create or replace it at boot. */
static int
configure_gestalt(void)
{
    struct stat before, current;
    if (lstat(GESTALT_CACHE, &before) != 0) return errno == ENOENT ? 0 : 1;
    if (!S_ISREG(before.st_mode)) return 1;
    NSData *data = [NSData dataWithContentsOfFile:@GESTALT_CACHE];
    if (!data) return 1;
    NSPropertyListFormat format;
    id plist = [NSPropertyListSerialization propertyListWithData:data
        options:NSPropertyListMutableContainersAndLeaves format:&format error:NULL];
    if (![plist isKindOfClass:NSMutableDictionary.class]) return 1;
    id extra = plist[@"CacheExtra"];
    if (extra && ![extra isKindOfClass:NSMutableDictionary.class]) return 1;
    if (!extra) plist[@"CacheExtra"] = extra = [NSMutableDictionary dictionary];
    if (CFGetTypeID((__bridge CFTypeRef)(extra[@PEARL_CACHE_KEY] ?: NSNull.null)) == CFBooleanGetTypeID()
        && [extra[@PEARL_CACHE_KEY] boolValue]) return 0;
    extra[@PEARL_CACHE_KEY] = @YES;
    NSData *out = [NSPropertyListSerialization dataWithPropertyList:plist format:NSPropertyListBinaryFormat_v1_0
                                                           options:0 error:NULL];
    if (!out) return 1;
    char tmp[] = GESTALT_CACHE ".oneios.XXXXXX";
    int fd = mkstemp(tmp);
    if (fd < 0) return 1;
    BOOL ok = fchown(fd, before.st_uid, before.st_gid) == 0 && fchmod(fd, before.st_mode & 0777) == 0;
    const uint8_t *bytes = out.bytes;
    size_t left = out.length;
    while (ok && left) {
        ssize_t n = write(fd, bytes, left);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) { ok = NO; break; }
        bytes += n; left -= (size_t)n;
    }
    if (ok) ok = fsync(fd) == 0;
    if (close(fd) != 0) ok = NO;
    if (ok) ok = lstat(GESTALT_CACHE, &current) == 0 && current.st_dev == before.st_dev
        && current.st_ino == before.st_ino && current.st_size == before.st_size
        && current.st_mtime == before.st_mtime;
    if (ok) ok = rename(tmp, GESTALT_CACHE) == 0;
    if (!ok) { unlink(tmp); return 1; }
    say("MobileGestalt: PearlIDCapability set in CacheExtra");
    return 0;
}

int
main(int argc, char **argv)
{
	@autoreleasepool {
		signal(SIGPIPE, SIG_IGN);
        if (argc > 1 && strcmp(argv[1], "gestalt") == 0) return configure_gestalt();
		load_store();
		unlink(SOCKET_PATH);
		int ls = socket(AF_UNIX, SOCK_STREAM, 0);
		struct sockaddr_un a = { .sun_family = AF_UNIX };
		strlcpy(a.sun_path, SOCKET_PATH, sizeof(a.sun_path));
		if (ls < 0 || bind(ls, (struct sockaddr *)&a, sizeof(a)) != 0 || listen(ls, 4) != 0) {
			say("socket %s: %s", SOCKET_PATH, strerror(errno));
			return 1;
		}
		chmod(SOCKET_PATH, 0666);       /* SpringBoard and Settings run as mobile; who may ask is checked per request */
		say("ready: %lu prints enrolled (revision %lu), threshold %.2f", (unsigned long)prints.count,
		    (unsigned long)store_revision, threshold);
		for (;;) {
			int s = accept(ls, NULL, NULL);
			if (s < 0) {
				if (errno != EINTR) {
					sleep(1);
				}
				continue;
			}
			struct timeval tv = { .tv_sec = 40 };
			setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
			int on = 1;
			setsockopt(s, SOL_SOCKET, SO_NOSIGPIPE, &on, sizeof(on));
			if (allowed_peer(s)) {
				@autoreleasepool {
					serve(s);
				}
			}
			close(s);
		}
	}
}

