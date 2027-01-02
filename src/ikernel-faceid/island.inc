/*
 * Face ID in the Dynamic Island (SpringBoard): the island grows a little, the face glyph looks around while the camera
 * does, turns green on a match, and the island closes again. Drawn here, in a window of its own over the island, as
 * iOS 27 asks a Face ID sensor this phone does not have before it shows its own. Nothing is drawn, and the window is
 * gone, outside those moments. Touches pass through.
 */

#define ISLAND_SCAN_SECONDS     1.6     /* looking is shown for this long; the camera may go on */
#define ISLAND_LEAST_SECONDS    0.25    /* the face is seen before it turns green */
#define ISLAND_MATCH_SECONDS    0.62
#define ISLAND_FAIL_SECONDS     0.5

@interface OIIslandWindow : UIWindow
@end

@implementation OIIslandWindow
- (BOOL)_canShowWhileLocked { return YES; }
- (BOOL)_isSecure { return YES; }
- (BOOL)_shouldCreateContextAsSecure { return YES; }
- (BOOL)_canBecomeKeyWindow { return NO; }
- (UIView *)hitTest:(CGPoint)point withEvent:(UIEvent *)event { return nil; }
@end

static OIIslandWindow *face_window;
static UIView *face_pill;
static CALayer *face_glyph;
static CAShapeLayer *face_lines;
static CGRect face_home;                /* the island at rest */
static unsigned face_turn;              /* a later step of an older animation does nothing */
static CFAbsoluteTime face_shown_at;
static enum { FACE_HIDDEN, FACE_LOOKING, FACE_DONE } face_state;

static UIView *
find_island_in(UIView *v, Class c)
{
	if ([v isKindOfClass:c]) {
		return v;
	}
	for (UIView *sub in v.subviews) {
		UIView *r = find_island_in(sub, c);
		if (r) {
			return r;
		}
	}
	return nil;
}

/* the island where it is now, in the screen's points, and the scene it is in */
static CGRect
island_frame(UIWindowScene **scene, UIWindowLevel *level)
{
	Class c = objc_getClass("SBSystemApertureContainerView"), wc = objc_getClass("SBSystemApertureWindow");
	CGRect screen = UIScreen.mainScreen.bounds, best = CGRectZero;
	UIWindowScene *any = nil;
	for (UIScene *s in UIApplication.sharedApplication.connectedScenes) {
		if (![s isKindOfClass:UIWindowScene.class] || ((UIWindowScene *)s).screen != UIScreen.mainScreen) {
			continue;
		}
		any = any ?: (UIWindowScene *)s;
		for (UIWindow *w in ((UIWindowScene *)s).windows) {
			if (w == face_window || (wc && ![w isKindOfClass:wc])) {
				continue;
			}
			UIView *v = c ? find_island_in(w, c) : nil;
			if (!v) {
				continue;
			}
			any = (UIWindowScene *)s;
			*level = MAX(*level, w.windowLevel);
			CGRect f = [v convertRect:v.bounds toView:nil];
			/* an island at rest, near the top's middle */
			if (f.size.width >= 60 && f.size.width <= 260 && f.size.height >= 20 && f.size.height <= 60 && f.origin.y < 60 &&
			    fabs(CGRectGetMidX(f) - screen.size.width / 2) < 60) {
				best = f;
			}
		}
	}
	*scene = any;
	if (CGRectIsEmpty(best)) {
		best = CGRectMake(screen.size.width / 2 - 62, 12, 124, 36);
	}
	return best;
}

/* Apple's Face ID glyph, in 100 x 100: four corners, two eyes, the nose and the smile */
static UIBezierPath *
face_path(void)
{
	UIBezierPath *p = [UIBezierPath bezierPath];
	for (int i = 0; i < 4; i++) {
		UIBezierPath *q = [UIBezierPath bezierPath];
		[q moveToPoint:CGPointMake(-44, -22)];
		[q addLineToPoint:CGPointMake(-44, -30)];
		[q addQuadCurveToPoint:CGPointMake(-30, -44) controlPoint:CGPointMake(-44, -44)];
		[q addLineToPoint:CGPointMake(-22, -44)];
		[q applyTransform:CGAffineTransformMakeRotation(i * M_PI_2)];
		[p appendPath:q];
	}
	for (int side = -1; side <= 1; side += 2) {
		[p moveToPoint:CGPointMake(side * 19, -16)];
		[p addLineToPoint:CGPointMake(side * 19, -7)];
	}
	[p moveToPoint:CGPointMake(2, -16)];
	[p addLineToPoint:CGPointMake(2, 3)];
	[p addQuadCurveToPoint:CGPointMake(-4, 7) controlPoint:CGPointMake(2, 7)];
	[p moveToPoint:CGPointMake(-16, 17)];
	[p addQuadCurveToPoint:CGPointMake(16, 17) controlPoint:CGPointMake(0, 30)];
	return p;
}

static void
face_window_make(void)
{
	UIWindowScene *scene = nil;
	UIWindowLevel level = 0;
	face_home = island_frame(&scene, &level);
	if (!scene) {
		return;
	}
	if (!face_window) {
		face_window = [[OIIslandWindow alloc] initWithWindowScene:scene];
		face_window.backgroundColor = UIColor.clearColor;
		face_window.userInteractionEnabled = NO;
		face_pill = [[UIView alloc] initWithFrame:face_home];
		face_pill.backgroundColor = UIColor.blackColor;
		face_pill.layer.cornerCurve = kCACornerCurveContinuous;
		face_pill.clipsToBounds = YES;
		face_glyph = [CALayer layer];
		face_lines = [CAShapeLayer layer];
		face_lines.path = face_path().CGPath;
		face_lines.fillColor = NULL;
		face_lines.lineWidth = 6.5;
		face_lines.contentsScale = UIScreen.mainScreen.scale;
		face_lines.lineCap = kCALineCapRound;
		face_lines.lineJoin = kCALineJoinRound;
		face_lines.affineTransform = CGAffineTransformMakeScale(0.46, 0.46);
		[face_glyph addSublayer:face_lines];
		[face_pill.layer addSublayer:face_glyph];
		[face_window addSubview:face_pill];
		say("island: drawn over %.0f,%.0f %.0fx%.0f, above level %.0f", face_home.origin.x, face_home.origin.y,
		    face_home.size.width, face_home.size.height, level);
	}
	if (face_window.windowScene != scene) {
		face_window.windowScene = scene;
	}
	face_window.windowLevel = MAX(level + 1, 100000);
}

static void
face_color(UIColor *c, double seconds)
{
	[CATransaction begin];
	[CATransaction setAnimationDuration:seconds];
	face_lines.strokeColor = c.CGColor;
	[CATransaction commit];
}

static void
face_place(CGRect f, CGFloat glyph_alpha)
{
	face_pill.frame = f;
	face_pill.layer.cornerRadius = MIN(f.size.height / 2, 30);
	face_glyph.position = CGPointMake(f.size.width / 2, f.size.height / 2);
	face_glyph.opacity = glyph_alpha;
}

static void
face_gone(unsigned turn)
{
	if (turn != face_turn) {
		return;
	}
	[face_glyph removeAllAnimations];
	face_window.hidden = YES;
	face_state = FACE_HIDDEN;
}

static void
face_close(void)
{
	if (face_state == FACE_HIDDEN) {
		return;
	}
	unsigned turn = ++face_turn;
	face_state = FACE_DONE;
	[UIView animateWithDuration:0.34 delay:0 usingSpringWithDamping:0.86 initialSpringVelocity:0
	    options:UIViewAnimationOptionBeginFromCurrentState animations:^{
		face_place(face_home, 0);
	} completion:^(BOOL finished) {
		face_gone(turn);
	}];
}

static void
face_close_after(double seconds)
{
	unsigned turn = face_turn;
	dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(seconds * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
		if (turn == face_turn) {
			face_close();
		}
	});
}

/* at once, with the screen */
static void
face_hide(void)
{
	++face_turn;
	face_gone(face_turn);
}

static void
face_open(void)
{
	face_window_make();
	if (!face_window) {
		return;
	}
	++face_turn;
	BOOL fresh = face_state == FACE_HIDDEN;
	face_state = FACE_LOOKING;
	face_shown_at = CFAbsoluteTimeGetCurrent();
	[face_glyph removeAllAnimations];
	if (fresh) {
		[UIView performWithoutAnimation:^{
			face_place(face_home, 0);
		}];
	}
	face_color(UIColor.whiteColor, 0);
	face_window.hidden = NO;
	CGFloat w = MAX(face_home.size.width, 124), h = face_home.size.height + 62;
	CGRect big = CGRectMake(CGRectGetMidX(face_home) - w / 2, face_home.origin.y, w, h);
	[UIView animateWithDuration:0.32 delay:0 usingSpringWithDamping:0.72 initialSpringVelocity:0.4
	    options:UIViewAnimationOptionBeginFromCurrentState animations:^{
		face_place(big, 1);
		/* below the camera's hole */
		face_glyph.position = CGPointMake(w / 2, face_home.size.height / 2 + h / 2 - 4);
	} completion:nil];
}

static void
face_looking(void)
{
	if (face_state == FACE_LOOKING) {
		return;
	}
	face_open();
	if (!face_window) {
		return;
	}
	CATransform3D eye = CATransform3DIdentity;
	eye.m34 = -1.0 / 160;
	CAKeyframeAnimation *look = [CAKeyframeAnimation animationWithKeyPath:@"transform"];
	NSMutableArray *poses = [NSMutableArray array];
	const double turns[5][2] = { { 0, 0 }, { 0, 0.55 }, { -0.4, 0 }, { 0, -0.55 }, { 0, 0 } };
	for (int i = 0; i < 5; i++) {
		CATransform3D t = CATransform3DRotate(CATransform3DRotate(eye, turns[i][1], 0, 1, 0), turns[i][0], 1, 0, 0);
		[poses addObject:[NSValue valueWithCATransform3D:t]];
	}
	look.values = poses;
	look.calculationMode = kCAAnimationCubic;
	look.duration = 1.2;
	look.repeatCount = 2;
	[face_glyph addAnimation:look forKey:@"look"];
	face_close_after(ISLAND_SCAN_SECONDS);
}

static void
face_result(BOOL match)
{
	if (match && face_state != FACE_LOOKING) {
		face_open();
	}
	if (face_state != FACE_LOOKING) {
		return;
	}
	unsigned turn = ++face_turn;
	double wait = ISLAND_LEAST_SECONDS - (CFAbsoluteTimeGetCurrent() - face_shown_at);
	dispatch_block_t show = ^{
		if (turn != face_turn) {
			return;
		}
		[face_glyph removeAnimationForKey:@"look"];
		CAKeyframeAnimation *move = [CAKeyframeAnimation animationWithKeyPath:match ? @"transform.scale" : @"transform.translation.x"];
		move.values = match ? @[ @1, @1.16, @1 ] : @[ @0, @-9, @8, @-6, @4, @0 ];
		move.duration = match ? 0.3 : 0.4;
		[face_glyph addAnimation:move forKey:@"result"];
		if (match) {
			face_color(UIColor.systemGreenColor, 0.14);
		}
		face_close_after(match ? ISLAND_MATCH_SECONDS : ISLAND_FAIL_SECONDS);
	};
	if (wait > 0) {
		dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(wait * NSEC_PER_SEC)), dispatch_get_main_queue(), show);
	} else {
		show();
	}
}
