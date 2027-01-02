/*
 * The always-on display stays on (SpringBoard). iOS goes fully dark instead of always-on for several reasons of its own;
 * two do not fit this phone and its owner:
 *  - CoreMotion's "suppression" (a phone in a pocket or on its screen). It is made from sensors this phone answers
 *    differently: the proximity sensor under the panel can keep saying near, and a dark room then is a pocket. The host
 *    turns the panel off itself when the phone lies on its screen, or after an hour without a touch or a move. Without
 *    the service, iOS also leaves the motion sensors alone while the screen is on.
 *  - a Focus (Sleep included).
 * Low Power Mode, heat and the first setup still turn it off, as on an iPhone. What iOS asks for is said in the log.
 */

static int aod_lines;

#define aod_say(...) do { if (aod_lines++ < 400) say("always-on: " __VA_ARGS__); } while (0)

/* -[CMSuppressionManager startSuppressionUpdatesToQueue:withHandler:] (CoreMotion; only the backlight uses it) */
static void
my_suppression_start(id self, SEL _cmd, id queue, id handler)
{
	static BOOL told;
	if (!told) {
		told = YES;
		say("always-on: iOS's own pocket detection is left out");
	}
}

/* -[BLSHBacklightTransitionStateMachine setAlwaysOnSuppressed:], for an update from before the hook */
static IMP o_suppressed;

static void
my_suppressed(id self, SEL _cmd, BOOL on)
{
	if (on) {
		aod_say("a pocket seen by iOS: ignored");
	}
	((void (*)(id, SEL, BOOL))o_suppressed)(self, _cmd, NO);
}

static void
my_focus_policy(id self, SEL _cmd)
{
	aod_say("a Focus wants the screen dark when locked (%s): ignored", object_getClassName(self));
}

/* the policies that stay: who turned it off */
static IMP o_policy[3];
static const char *const kept_policies[3] = { "SBLowPowerModeAlwaysOnPolicy", "SBThermalAlwaysOnPolicy", "SBSetupAlwaysOnPolicy" };

static void
my_kept_policy(id self, SEL _cmd)
{
	const char *name = object_getClassName(self);
	for (int i = 0; i < 3; i++) {
		if (strcmp(name, kept_policies[i]) == 0) {
			aod_say("off by %s", name);
			((void (*)(id, SEL))o_policy[i])(self, _cmd);
			return;
		}
	}
}

/* -[BLSHBacklightStateMachine setAlwaysOnDisabledByAssertion:] / performChangeRequest: (activity 0: dark or always-on,
 * 1 dimmed, 2 lit; the first sign of a wake, for Face ID) */
static IMP o_by_assertion, o_change;

static void
my_by_assertion(id self, SEL _cmd, BOOL off)
{
	aod_say("%s by an assertion", off ? "disabled" : "allowed again");
	((void (*)(id, SEL, BOOL))o_by_assertion)(self, _cmd, off);
}

static id
my_change(id self, SEL _cmd, id request)
{
	@try {
		long want = [[request valueForKey:@"requestedActivityState"] longValue];
		static long last = -1;
		if (want != last) {
			BOOL wakes = last == 0 && want != 0;
			last = want;
			if (wakes) {
				dispatch_async(dispatch_get_main_queue(), ^{
					screen_coming();
				});
			}
			aod_say("screen asked %ld by event %ld (always-on %s%s)", want, [[request valueForKey:@"sourceEvent"] longValue],
			    [[self valueForKey:@"alwaysOnEnabled"] boolValue] ? "enabled" : "NOT enabled",
			    [[self valueForKey:@"alwaysOnDisabledByAssertion"] boolValue] ? ", disabled by an assertion" : "");
		}
	} @catch (NSException *e) {
		aod_say("request not read: %s", e.reason.UTF8String ?: "?");
	}
	return ((id (*)(id, SEL, id))o_change)(self, _cmd, request);
}

static void
hook_always_on(void)
{
	static BOOL done;
	Class machine = objc_getClass("BLSHBacklightStateMachine"), trans = objc_getClass("BLSHBacklightTransitionStateMachine");
	if (done || machine == Nil || trans == Nil) {
		return;
	}
	done = YES;
	int before = hooks_done;
	Class motion = objc_getClass("CMSuppressionManager");
	if (motion != Nil) {
		replace(motion, "startSuppressionUpdatesToQueue:withHandler:", (IMP)my_suppression_start, NULL);
	}
	replace(trans, "setAlwaysOnSuppressed:", (IMP)my_suppressed, &o_suppressed);
	replace(machine, "setAlwaysOnDisabledByAssertion:", (IMP)my_by_assertion, &o_by_assertion);
	replace(machine, "performChangeRequest:", (IMP)my_change, &o_change);
	replace(objc_getClass("SBFocusModeAlwaysOnPolicy"), "activateAlwaysOnPolicy", (IMP)my_focus_policy, NULL);
	replace(objc_getClass("SBFocusModeSleepSuppressionPolicy"), "activateAlwaysOnPolicy", (IMP)my_focus_policy, NULL);
	for (int i = 0; i < 3; i++) {
		replace(objc_getClass(kept_policies[i]), "activateAlwaysOnPolicy", (IMP)my_kept_policy, &o_policy[i]);
	}
	say("always-on: %d of 9 hooked", hooks_done - before);
}
