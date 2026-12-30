"""London New Year fireworks.  pip install numpy pillow opencv-python
Run: python london_fireworks_realistic.py      (Esc or Q to close)
"""
import math, time
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H, RIVER = 720, 900, 745
FPS, DURATION = 30, 15
DT = 1 / FPS
rng = np.random.default_rng(2027)

GOLD, WHITE = (255, 180, 70), (255, 235, 205)
RED, BLUE = (255, 55, 65), (70, 140, 255)
GREEN, PURPLE = (60, 255, 130), (190, 90, 255)

# launch time, x, burst height, colour, type
SHOW = [(2.0, 360, 270, GOLD, "willow"), (3.0, 170, 230, RED, "peony"),
        (3.3, 560, 210, BLUE, "peony"), (3.9, 360, 170, GREEN, "ring"),
        (4.3, 110, 330, WHITE, "crackle"), (4.6, 610, 340, PURPLE, "peony"),
        (8.2, 120, 190, BLUE, "peony"), (8.6, 600, 170, RED, "peony"),
        (9.3, 360, 130, WHITE, "crackle"), (10.0, 220, 260, GOLD, "willow"),
        (10.4, 520, 250, GOLD, "willow")]


def font(size):
    for path in ["DejaVuSerif-BoldItalic.ttf", "georgiaz.ttf",
                 "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf"]:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def text_points(text, size, y, count):
    mask = Image.new("L", (W, H))
    d = ImageDraw.Draw(mask)
    while d.textlength(text, font=font(size)) > W - 70:
        size -= 2
    d.text((W / 2, y), text, font=font(size), fill=255, anchor="mm")
    ys, xs = np.nonzero(np.asarray(mask) > 110)
    i = rng.choice(len(xs), min(count, len(xs)), replace=False)
    return np.column_stack((xs[i], ys[i])).astype(float)


def skyline():
    # Advance the shared RNG exactly as the original skyline did, so the
    # countdown, text and firework particles retain their original patterns.
    for _ in range(220):
        rng.integers(20, 90)
        rng.integers(W)
        rng.integers(560)
    for x in range(-5, W, 17):
        h = int(rng.integers(14, 62))
        for y in range(RIVER - h + 5, RIVER - 3, 8):
            for wx in (x + 3, x + 9):
                rng.random()
    # Supersampled architectural illustration; all geometry is procedural.
    S = 3
    ramp = (np.arange(H) / RIVER).clip(0, 1)[:, None, None] ** 3
    base = np.repeat(np.array([2, 4, 11]) + ramp * [14, 17, 30], W, axis=1)
    im = Image.fromarray(base.astype(np.uint8)).resize((W*S,H*S))
    d = ImageDraw.Draw(im)
    city_rng = np.random.default_rng(42)
    def rect(x,y,X,Y,c,outline=None,w=1):
        d.rectangle(tuple(round(v*S) for v in (x,y,X,Y)),fill=c,outline=outline,width=max(1,round(w*S)))
    def poly(p,c):
        d.polygon([(round(x*S),round(y*S)) for x,y in p],fill=c)
    def line(p,c,w=1):
        d.line([(round(x*S),round(y*S)) for x,y in p],fill=c,width=max(1,round(w*S)))
    def ellipse(x,y,X,Y,c=None,outline=None,w=1):
        d.ellipse(tuple(round(v*S) for v in (x,y,X,Y)),fill=c,outline=outline,width=max(1,round(w*S)))
    stone=(104,77,48); lit=(180,137,80); dark=(35,30,29); roof=(39,37,39)
    for _ in range(150):
        x,y=city_rng.uniform(0,W),city_rng.uniform(0,550); v=int(city_rng.integers(20,75))
        ellipse(x,y,x+.6,y+.6,(v,v,v+12))
    for x in range(-5,W,15):
        h=int(city_rng.integers(13,49)); rect(x,RIVER-h,x+14,RIVER,(12,17,28))
        for y in range(RIVER-h+5,RIVER-4,7):
            if city_rng.random()<.5: rect(x+4,y,x+6,y+2,(112,91,61))
    def arch(x,y,w,h,bright=True):
        poly([(x,y+h),(x,y+w*.65),(x+w*.5,y),(x+w,y+w*.65),(x+w,y+h)],dark)
        if bright:
            poly([(x+1,y+h-1),(x+1,y+w*.7),(x+w*.5,y+2),(x+w-1,y+w*.7),(x+w-1,y+h-1)],(157,105,47))
        line([(x+w/2,y+2),(x+w/2,y+h)],stone,.65)
    def pinnacle(x,y,h=12):
        rect(x-2,y-h*.55,x+2,y+2,stone); poly([(x-3,y-h*.55),(x,y-h),(x+3,y-h*.55)],lit)
        line([(x,y-h),(x,y-h-3)],lit,.6)
    # Palace of Westminster: long Gothic river facade, projecting bays and towers.
    rect(9,675,326,744,stone); rect(9,680,326,687,lit)
    poly([(9,675),(23,659),(310,659),(326,675)],roof)
    for x in range(14,326,13):
        rect(x,676,x+2,741,lit)
        for y,h in [(689,14),(710,13),(729,10)]: arch(x+4,y,7,h,city_rng.random()>.18)
        pinnacle(x+1,675,12)
    for y in (705,725,741): rect(9,y,326,y+2,(145,108,65))
    for x in (18,76,153,230,307):
        rect(x-5,665,x+6,744,(119,89,54)); rect(x-7,663,x+8,667,lit)
        for y in (680,702,724): arch(x-2,y,5,13)
        pinnacle(x,663,19)
    # Victoria Tower and central spire.
    rect(22,613,55,743,stone); rect(22,613,27,743,(146,108,64)); rect(49,613,55,743,(69,53,38))
    for y in (632,653,677,700,724):
        for x in (29,39): arch(x,y,7,15)
    for x in (23,33,44,54): pinnacle(x,613,17)
    rect(22,616,55,620,lit)
    poly([(167,660),(174,642),(181,605),(188,642),(195,660)],roof)
    line([(181,605),(181,595)],lit,1)
    # Elizabeth Tower: stepped Gothic shaft, clock stage, belfry and pyramidal spire.
    x=282
    rect(x-19,590,x+19,744,stone); rect(x-19,590,x-14,744,(157,116,66)); rect(x+12,590,x+19,744,(67,51,36))
    for a in (-12,-5,3,10):
        line([(x+a,641),(x+a,741)],(151,110,62),.8)
    for y in (650,671,692,713):
        arch(x-9,y,7,15); arch(x+2,y,7,15)
    for y in (638,646,737): rect(x-21,y,x+21,y+3,lit)
    rect(x-23,586,x+23,638,(117,87,50)); rect(x-25,585,x+25,589,lit)
    rect(x-21,592,x+21,633,(65,49,35))
    for a in (-20,20): rect(x+a-1,590,x+a+1,636,lit)
    ellipse(x-17,595,x+17,629,(49,38,29),lit,1.5)
    ellipse(x-14,598,x+14,626,(255,222,151),(210,159,80),1)
    for i in range(60):
        q=i*math.tau/60; r=12.7; r0=10.3 if i%5==0 else 11.9
        line([(x+r0*math.sin(q),612-r0*math.cos(q)),(x+r*math.sin(q),612-r*math.cos(q))],(74,52,30),.8 if i%5==0 else .4)
    line([(x,612),(x,601)],dark,1.4); line([(x,612),(x-2,602)],dark,1.8); ellipse(x-1,611,x+1,613,dark)
    rect(x-17,565,x+17,585,stone)
    for a in (-12,-4,4): arch(x+a,568,7,14)
    rect(x-20,563,x+20,566,lit)
    poly([(x-20,563),(x-14,550),(x-10,530),(x,503),(x+10,530),(x+14,550),(x+20,563)],roof)
    for a in (-10,-5,0,5,10): line([(x,505),(x+a,550),(x+a*1.7,562)],(116,89,55),.7)
    for a in (-19,19): pinnacle(x+a,563,15)
    line([(x,504),(x,493)],lit,1.1); ellipse(x-1.5,492,x+1.5,495,lit)
    # London Eye: perspective-compressed rim, paired tension cables and 32 capsules.
    cx,cy,rx,ry=550,620,99,112
    def wheel(q): return cx+rx*math.cos(q),cy+ry*math.sin(q)
    for foot in (cx-64,cx+64):
        line([(foot,744),(cx,cy)],(36,45,61),8)
        line([(foot,744),(cx,cy)],(145,155,173),3)
    for i in range(32):
        q=i*math.tau/32; px,py=wheel(q)
        for hx in (cx-5,cx+5): line([(hx,cy),(px,py)],(75,94,130),.55)
    for off,c,w in [(3,(45,63,98),2), (0,(157,190,235),1.5),(-3,(90,119,169),1)]:
        ellipse(cx-rx-off,cy-ry-off,cx+rx+off,cy+ry+off,None,c,w)
    for i in range(32):
        q=i*math.tau/32; px,py=wheel(q); px+=5*math.cos(q); py+=5*math.sin(q)
        ellipse(px-6,py-3.5,px+6,py+3.5,(42,62,91),(171,201,231),.9)
        line([(px-3,py-1.5),(px+3,py-1.5)],(186,211,235),.8)
        line([(px,py-2.5),(px,py+2.5)],(100,128,162),.6)
    ellipse(cx-7,cy-7,cx+7,cy+7,(57,72,97),(180,196,215),1.5)
    # Embankment and small lamps.
    rect(0,742,W,745,(39,39,43))
    for x in range(5,W,22): ellipse(x,739,x+2,741,(223,174,99))
    return np.asarray(im.resize((W,H),Image.Resampling.LANCZOS)).astype(np.float32)


def splat(buf, pos, colour):
    """Anti-aliased additive points (colour is one row per point)."""
    x, y = pos[:, 0], pos[:, 1]
    ok = (x >= 0) & (x < W - 1) & (y >= 0) & (y < RIVER - 1)
    x, y, colour = x[ok], y[ok], colour[ok]
    ix, iy = x.astype(int), y.astype(int)
    fx, fy = x - ix, y - iy
    idx = iy * W + ix
    idx = np.concatenate((idx, idx + 1, idx + W, idx + W + 1))
    wt = np.concatenate(((1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy))
    col = np.tile(colour, (4, 1)) * wt[:, None]
    flat = (idx[:, None] * 3 + np.arange(3)).ravel()
    np.add.at(buf.ravel(), flat, col.ravel().astype(np.float32))


class Sparks:
    """All burning particles, moved by real drag and gravity."""
    FIELDS = ("p", "v", "c", "age", "life", "drag", "flicker")

    def __init__(self):
        self.p, self.v = np.empty((0, 2)), np.empty((0, 2))
        self.c = np.empty((0, 3))
        self.age, self.life = np.empty(0), np.empty(0)
        self.drag, self.flicker = np.empty(0), np.empty(0)

    def add(self, p, v, colour, life, drag, flicker=0.0):
        n = len(p)
        new = (p, v, np.broadcast_to(colour, (n, 3)), np.zeros(n),
               life * rng.uniform(.65, 1.15, n), np.full(n, drag), np.full(n, flicker))
        for name, value in zip(self.FIELDS, new):
            setattr(self, name, np.concatenate((getattr(self, name), value)))

    def step(self, buf):
        old = self.p.copy()
        self.v *= np.exp(-self.drag * DT)[:, None]
        self.v[:, 1] += 75 * DT
        self.p = self.p + self.v * DT
        self.age += DT
        heat = np.clip(1 - self.age / self.life, 0, 1)
        sparkle = 1 - self.flicker * (rng.random(len(heat)) < .65)
        # embers start white-hot, then take their colour, then cool
        white = np.clip(1 - self.age / .22, 0, 1)[:, None]
        col = (self.c * (1 - white) + np.array(WHITE) * white)
        col = col * (heat ** .8 * sparkle)[:, None] * .55
        steps = (.25, .5, .75, 1.0)                  # streak along the movement
        splat(buf, np.concatenate([old + (self.p - old) * f for f in steps]),
              np.concatenate([col * f * 1.2 for f in steps]))
        keep = self.age < self.life
        for name in self.FIELDS:
            setattr(self, name, getattr(self, name)[keep])


def explode(sparks, x, y, colour, kind):
    n = {"willow": 420, "peony": 520, "ring": 160, "crackle": 340}[kind]
    d = rng.normal(size=(n, 3))                       # a 3D sphere, seen flat
    d /= np.linalg.norm(d, axis=1)[:, None]
    speed = rng.uniform(.82, 1.05, n)[:, None]
    v = d[:, :2] * speed
    if kind == "ring":
        q = rng.uniform(0, math.tau, n)
        v = np.column_stack((np.cos(q), np.sin(q) * .45)) * speed
    power, life, drag, flick = {"willow": (210, 3.6, 1.25, .2),
                                "peony": (270, 1.9, 1.7, 0),
                                "ring": (250, 1.8, 1.7, 0),
                                "crackle": (230, 1.7, 1.9, .9)}[kind]
    p = np.tile((x, y), (n, 1)).astype(float)
    sparks.add(p, v * power, colour, life, drag, flick)
    if kind == "peony":                               # inner core, second colour
        sparks.add(p[:150], v[:150] * power * .5, GOLD, 1.3, drag)


class Show:
    def __init__(self):
        self.t = 0.0
        self.sparks = Sparks()
        self.trail = np.zeros((H, W, 3), np.float32)
        self.smoke = np.zeros((H // 4, W // 4, 3), np.float32)
        self.flash = np.zeros(3, np.float32)
        self.pending = list(SHOW)
        self.shells = []
        self.text = np.concatenate((text_points("Happy New Year", 72, 250, 3200),
                                    text_points("2027", 220, 390, 4200)))
        n = len(self.text)
        self.origin = np.array((360, 300)) + rng.normal(0, 110, (n, 2))
        self.phase = rng.uniform(0, math.tau, n)
        self.colour = np.where(self.text[:, 1:] < 300, WHITE, GOLD)
        self.digits = [text_points(s, 170, 200, 1400) for s in "321"]
        self.fallen = False

    def step(self):
        t = self.t
        self.trail *= .80                             # long-exposure fade
        self.flash *= .90
        while self.pending and self.pending[0][0] <= t:
            _, x, top, colour, kind = self.pending.pop(0)
            self.shells.append((t, x + rng.uniform(-40, 40), x, top, colour, kind))
        flying = []
        for born, x0, x1, top, colour, kind in self.shells:
            u = (t - born) / 1.1
            if u < 1:
                pos = np.array([x0 + (x1 - x0) * u, RIVER - (RIVER - top) * u * (2 - u)])
                self.sparks.add(pos + rng.normal(0, 1, (7, 2)),
                                rng.normal(0, 14, (7, 2)), GOLD, .5, 2)
                splat(self.trail, pos + rng.normal(0, 1.2, (25, 2)),
                      np.tile(WHITE, (25, 1)) * .5)
                flying.append((born, x0, x1, top, colour, kind))
            else:
                explode(self.sparks, x1, top, colour, kind)
                self.flash += np.array(colour) / 255 * .8
                cv2.circle(self.smoke, (int(x1) // 4, top // 4), 22,
                           (14, 13, 15), -1)
        self.shells = flying
        self.sparks.step(self.trail)

        if t < 3:                                     # countdown
            pts = self.digits[int(t)]
            fade = min(1, (t % 1) * 6, (1 - t % 1) * 3)
            splat(self.trail, pts + rng.normal(0, .8, pts.shape),
                  np.tile(GOLD, (len(pts), 1)) * .22 * fade)
        if 5.0 <= t < 10.8:                           # sparks form the words
            u = min(1, (t - 5) / 1.6)
            u = u * u * (3 - 2 * u)
            pos = self.origin * (1 - u) + self.text * u
            twinkle = .45 + .55 * np.sin(self.phase + t * 9) ** 2
            splat(self.trail, pos + rng.normal(0, .35, pos.shape),
                  self.colour * (twinkle * min(1, (t - 5) * 1.5) * .3)[:, None])
        if t >= 10.8 and not self.fallen:             # ...then crumble and fall
            i = rng.choice(len(self.text), min(2600, len(self.text)), replace=False)
            self.sparks.add(self.text[i], rng.normal(0, 16, (len(i), 2)),
                            self.colour[i], 2.8, .7, .5)
            self.fallen = True
        self.t += DT


CITY = skyline()
yy, xx = np.mgrid[RIVER:H, 0:W].astype(np.float32)
DEPTH = yy - RIVER


def compose(show):
    small = cv2.resize(show.trail, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(small, (0, 0), 1.2) * 1.4 + cv2.GaussianBlur(small, (0, 0), 7) * 2.2
    drift = np.float32([[1, 0, .25], [0, 1, -.2]])
    show.smoke = cv2.GaussianBlur(cv2.warpAffine(
        show.smoke, drift, (W // 4, H // 4)), (0, 0), .8) * .985
    haze = show.smoke * (.35 + show.flash * 2.2).astype(np.float32)
    soft = cv2.resize(glow + haze, (W, H))
    light = show.trail * 1.5 + soft
    # bursts light up the sky and the buildings
    scene = CITY * (1 + show.flash * .9) + show.flash * 9 + light
    wob = np.sin(DEPTH * .35 - show.t * 4 + np.sin(xx * .025)) * (1 + DEPTH * .07)
    mapy = np.clip(RIVER - DEPTH * 2.6 + wob, 0, RIVER - 1).astype(np.float32)
    water = cv2.remap(scene.astype(np.float32), (xx + wob * 1.6).astype(np.float32),
                      mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    water = cv2.blur(water, (3, 9))
    scene[RIVER:] = water * (.6 * np.exp(-DEPTH / 140))[..., None] + (2, 5, 12)
    return (255 * (1 - np.exp(-scene / 190))).astype(np.uint8)   # soft highlights


def main():
    name = "London New Year 2027 - Esc to exit"
    cv2.namedWindow(name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(name, 480, 600)

    show = Show()
    last, owed = time.perf_counter(), 0.0

    while True:
        started = time.perf_counter()

        owed += min(started - last, 0.1) * 1.0
        last = started
        while owed >= DT:
            show.step()
            owed -= DT

        # Render the current frame
        frame = compose(show)

        cv2.imshow(
            name,
            cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        )

        # Process window events
        elapsed = time.perf_counter() - started
        wait = max(1, int((DT - elapsed) * 1000))

        if cv2.waitKey(wait) & 0xff in (27, ord("q")):
            break

        if cv2.getWindowProperty(
            name, cv2.WND_PROP_VISIBLE
        ) < 1:
            break

        if show.t >= DURATION:
            show = Show()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()