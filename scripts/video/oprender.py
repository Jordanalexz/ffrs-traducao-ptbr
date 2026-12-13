"""Replace burned-in English text in the opening movie with PT-BR text.
usage: python -I oprender.py <frames_dir> <out_dir> [first last]
"""
import cv2, numpy as np, json, sys, os
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONT = 'C:/Windows/Fonts/FELIXTI.TTF'
SS = 4  # supersampling
K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))

CARDS = {
 1: dict(rng=(15, 416), box=(490, 630, 330, 1600), cap=30, lines=[520.5, 595.0],
         en=['A GREAT LEGEND IS TOLD ABOUT THE EIGHT', 'MYSTICAL CRYSTALS SCATTERED THROUGHOUT THIS LAND.'], enw=[796, 1093],
         pt=['UMA GRANDE LENDA FALA DOS OITO', 'CRISTAIS MÍSTICOS ESPALHADOS POR ESTA TERRA.']),
 2: dict(rng=(445, 641), box=(480, 630, 330, 1600), cap=33, lines=[512.0, 598.0],
         en=['WHEN THE CRYSTALS ARE NO MORE ,', 'A COLOSSAL CATASTROPHE WILL ENSUE...'], enw=[864, 1020],
         pt=['QUANDO OS CRISTAIS DEIXAREM DE EXISTIR,', 'UMA CATÁSTROFE COLOSSAL SE SEGUIRÁ...']),
 3: dict(rng=(641, 806), box=(470, 640, 420, 1500), cap=38, lines=[504.5, 605.0],
         en=['...AND THE ORDER OF THE WORLD', 'SHALL BE TORN ASUNDER.'], enw=[829, 629],
         pt=['...E A ORDEM DO MUNDO', 'SERÁ DESPEDAÇADA.']),
}
COLOR = np.array([228.0, 224.0, 218.0], np.float32)  # BGR

fit = {int(k): v for k, v in json.load(open('op/fit.json')).items()}

def th(g):
    return np.clip(g - cv2.morphologyEx(g, cv2.MORPH_OPEN, K), 0, 255)

def render_lines(c):
    """PT coverage (0..1) in full-frame coords at reference scale (s=1)."""
    d = CARDS[c]
    size = d['cap'] / 0.72
    font = ImageFont.truetype(FONT, int(round(size * SS)))
    # horizontal condense so Felix matches the original letter width
    hs = np.mean([w / (ImageFont.truetype(FONT, int(round(size))).getlength(t)) for t, w in zip(d['en'], d['enw'])])
    W, H = 1920, 1080
    canvas = np.zeros((H, W), np.float32)
    cx = (d['box'][2] + d['box'][3]) / 2
    for text, ly in zip(d['pt'], d['lines']):
        tw = int(font.getlength(text)) + 8 * SS
        img = Image.new('L', (tw, int(size * 2 * SS)), 0)
        dr = ImageDraw.Draw(img)
        bb = font.getbbox('H')
        capc = (bb[1] + bb[3]) / 2  # vertical centre of capitals
        dr.text((4 * SS, img.height / 2 - capc), text, font=font, fill=255)
        a = np.asarray(img, np.float32) / 255.0
        nw = max(1, int(round(a.shape[1] * hs / SS))); nh = int(round(a.shape[0] / SS))
        a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_AREA)
        x0 = int(round(cx - nw / 2)); y0 = int(round(ly - nh / 2))
        canvas[y0:y0 + nh, x0:x0 + nw] = np.maximum(canvas[y0:y0 + nh, x0:x0 + nw], a)
    return canvas, hs

def linfit(c, key):
    ns = [n for n, v in fit.items() if v['card'] == c and v['score'] > 0.9]
    return np.polyfit(ns, [fit[n][key] for n in ns], 1)

PREP = {}
for c, d in CARDS.items():
    P, hs = render_lines(c)
    y0, y1, x0, x1 = d['box']
    T = np.zeros((1080, 1920), np.float32); T[y0:y1, x0:x1] = np.load(f'op/T{c}.npy')
    Tm = cv2.dilate((T > 20).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    PREP[c] = dict(P=P, T=T, Tm=Tm, s=linfit(c, 's'), cx=linfit(c, 'cx'), cy=linfit(c, 'cy'), hs=hs,
                   ref=((x0 + x1) / 2, (y0 + y1) / 2))
    print('card', c, 'hs=%.3f' % hs, file=sys.stderr)

def warp(img, c, n, interp=cv2.INTER_LINEAR):
    p = PREP[c]; s = np.polyval(p['s'], n); cx = np.polyval(p['cx'], n); cy = np.polyval(p['cy'], n)
    v = fit.get(n)
    if c == 3 and v and v['score'] > 0.55:  # card 3 jumps in scale: trust per-frame fit
        s, cx, cy = v['s'], v['cx'], v['cy']
    rx, ry = p['ref']
    M = np.float32([[s, 0, cx - s * rx], [0, s, cy - s * ry]])
    return cv2.warpAffine(img, M, (1920, 1080), flags=interp)

def classify(c, n):
    v = fit.get(n)
    if v is None: return 'skip'
    if c == 3:
        if v['bright'] < 150 or v['score'] < 0.28: return 'orig'
        if v['score'] < 0.86: return 'glitch'
    return 'normal'

def fit_effect(g, c, n):
    """least-squares gain a and blur sigma so that th(a*blur(T)) ~ th(frame)."""
    y0, y1, x0, x1 = CARDS[c]['box']
    pad = 40
    Y0, Y1, X0, X1 = y0 - pad, y1 + pad, x0 - pad, x1 + pad
    obs = th(g)[Y0:Y1, X0:X1]
    Tw = warp(PREP[c]['T'], c, n)[Y0:Y1, X0:X1]
    best = (1e18, 1.0, 0.0)
    for sg in [0, 0.75, 1.5, 2.5, 3.5, 5, 6.5, 8, 10, 12, 15]:
        B = cv2.GaussianBlur(Tw, (0, 0), sg) if sg else Tw
        m = th(B)
        den = float((m * m).sum())
        if den < 1e-6: continue
        a = max(0.0, float((m * obs).sum()) / den)
        e = float(((obs - a * m) ** 2).sum())
        if e < best[0]: best = (e, a, sg)
    return best[1], best[2]

def glitchify(alpha, n):
    rng = np.random.default_rng(n * 7919)
    alpha = cv2.dilate(alpha, np.ones((2, 2), np.uint8))
    out = np.zeros_like(alpha)
    ys = np.where(alpha.max(1) > 0.05)[0]
    if not len(ys): return alpha
    y = ys[0] - 4
    while y < ys[-1] + 4:
        h = int(rng.integers(3, 14))
        r = rng.random()
        dx = int(rng.integers(-24, 25)) if r < 0.35 else 0
        out[y:y + h] = 0 if r > 0.9 else np.roll(alpha[y:y + h], dx, axis=1)
        y += h
    b = int(rng.integers(3, 6))  # mosaic
    small = cv2.resize(out, (1920 // b, 1080 // b), interpolation=cv2.INTER_AREA)
    out = cv2.resize(small, (1920, 1080), interpolation=cv2.INTER_NEAREST)
    return np.where(out > 0.22, 1.0, 0.0).astype(np.float32)

def card_of(n):
    for c, d in CARDS.items():
        if d['rng'][0] <= n < d['rng'][1]: return c
    return None

FADES = {1: [(15, 110), (378, 416)], 2: [(445, 495)], 3: []}
def in_fade(c, n): return any(a <= n < b for a, b in FADES[c])
if os.path.exists('op/effect.json'):
    EFFECT = {int(k): tuple(v) for k, v in json.load(open('op/effect.json')).items()}
else:
    raw = {}
    for c in (1, 2):
        for a0, b0 in FADES[c]:
            for n in range(a0, b0):
                g = cv2.cvtColor(cv2.imread(f'{SRC}/f{n + 1:04d}.png'), cv2.COLOR_BGR2GRAY).astype(np.float32)
                raw[n] = fit_effect(g, c, n)
    ks = sorted(raw); EFFECT = {}
    for i, n in enumerate(ks):  # smooth over +-2 frames inside each window
        win = [raw[k] for k in ks[max(0, i - 2):i + 3] if abs(k - n) <= 2]
        EFFECT[n] = (float(np.median([w[0] for w in win])), float(np.median([w[1] for w in win])))
    json.dump(EFFECT, open('op/effect.json', 'w'))
    print('effects fitted', len(EFFECT), file=sys.stderr)
first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
last = int(sys.argv[4]) if len(sys.argv) > 4 else 840
log = {}
for n in range(first, last):
    f = cv2.imread(f'{SRC}/f{n + 1:04d}.png')
    c = card_of(n)
    kind = classify(c, n) if c else 'none'
    if kind in ('none', 'orig', 'skip'):
        cv2.imwrite(f'{OUT}/f{n + 1:04d}.png', f); log[n] = kind; continue
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    a, sg = EFFECT.get(n, (1.0, 0.0))
    # --- remove English text ---
    mask = warp(PREP[c]['Tm'], c, n, cv2.INTER_NEAREST)
    extra = int(min(np.ceil(1.6 * sg), 12))
    if extra: mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * extra + 1, 2 * extra + 1)))
    if kind == 'glitch' or c == 3:
        y0, y1, x0, x1 = CARDS[c]['box']
        gm = np.zeros_like(mask); t = th(g)
        gm[y0 - 30:y1 + 30, x0 - 60:x1 + 60] = (t[y0 - 30:y1 + 30, x0 - 60:x1 + 60] > 30)
        mask = np.maximum(mask, cv2.dilate(gm, np.ones((5, 5), np.uint8)))
    if a < 0.01:
        cv2.imwrite(f'{OUT}/f{n + 1:04d}.png', f); log[n] = 'faded'; continue
    bg = cv2.inpaint(f, mask * 255, 5, cv2.INPAINT_TELEA) if mask.any() else f
    # --- draw PT text ---
    al = warp(PREP[c]['P'], c, n)
    if sg: al = cv2.GaussianBlur(al, (0, 0), sg)
    if kind == 'glitch': al = glitchify(al, n)
    al = np.clip(al * a, 0, 1)[..., None]
    out = bg.astype(np.float32) * (1 - al) + COLOR * al
    cv2.imwrite(f'{OUT}/f{n + 1:04d}.png', np.clip(out + 0.5, 0, 255).astype(np.uint8))
    log[n] = f'{kind} a={a:.2f} s={sg}'
    if n % 25 == 0: print(n, log[n], flush=True)
json.dump(log, open(f'{OUT}/log_{first}_{last}.json', 'w'))
