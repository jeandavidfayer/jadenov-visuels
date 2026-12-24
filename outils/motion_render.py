"""Moteur de Reels Jadenov en MOTION DESIGN : config JSON -> MP4 vertical 1080x1920, 30 fps, avec musique.
Usage : python motion_render.py config.json sortie.mp4 [dossier_polices] [ffmpeg] [--frames t1,t2,...]
Toutes les valeurs affichées viennent de la config (elle-même remplie depuis le xlsx recalculé).
Scènes disponibles (cfg["scenes"], dans l'ordre) :
  hook    : lines (accroche mot par mot)
  days    : title, start_label, days [{"label","kind": "work"|"off"|"holiday"}], counter {value, unit, label}
  bar     : title, value, max, unit, label, decimals, sub
  compare : title, a {label,value}, b {label,value}, gap {label,value}, unit, decimals
  counter : title, value, unit, decimals, label, sub
  end     : title_lines, bullets, cta
Avatars : cfg["avatars"] = [{"img", "face": [x0,y0,x1,y1], "scenes": ["hook","end"]}]
La musique reprend music() de reel_render.py (même dossier).
"""
import sys, json, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY = (11, 30, 70); DEEP = (18, 59, 114); BLUE = (30, 111, 192); SKY = (95, 163, 222)
LIGHT = (169, 205, 239); PALE = (238, 245, 252); WHITE = (255, 255, 255); RED = (232, 96, 96); GOLD = (255, 204, 102)
X0 = 90
FONTDIR = "/usr/share/fonts/truetype/google-fonts/"
_fc = {}


def font(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONTDIR, f"Poppins-{w}.ttf"), s)
    return _fc[k]


def cl(t): return max(0.0, min(1.0, t))
def ease(t): t = cl(t); return 1 - (1 - t) ** 3
def ease_back(t, s=1.70158):
    t = cl(t); t -= 1; return t * t * ((s + 1) * t + s) + 1
def fr(x, d=2):
    if d and abs(x - round(x)) < 1e-9 and d == 1: d = 0
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def fit(d, text, w, size, weight="Bold", minsize=26):
    while size > minsize and d.textlength(text, font=font(weight, size)) > w: size -= 2
    return font(weight, size)


class Layer:
    """Calque RGBA pour dessiner avec transparence puis composer."""
    def __init__(self): self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)


def background(base, T):
    """Fond animé en continu : formes géométriques qui dérivent (jamais d'image figée)."""
    L = Layer(); d = L.d
    for i, (cx, cy, r, sp, col, a) in enumerate([(880, 260, 210, 0.35, BLUE, 60), (140, 1500, 260, 0.25, DEEP, 120),
                                                 (980, 1250, 120, 0.5, SKY, 40), (120, 520, 70, 0.6, SKY, 45)]):
        x = cx + 40 * math.sin(T * sp * 2 + i); y = cy + 30 * math.cos(T * sp * 1.6 + i)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
    for k in range(3):
        y = 1700 + k * 46; off = (T * 120 + k * 260) % 1400 - 300
        d.rounded_rectangle([off, y, off + 260, y + 14], radius=7, fill=SKY + (35,))
    base.alpha_composite(L.im)


def words_in(base, lines, t, y0, size=78, color=WHITE, stagger=0.07, dur=0.35, center=False, weight="Bold", hl=None):
    """Typographie mot par mot : glissement vers le haut + fondu, ease-out."""
    L = Layer(); d = L.d; k = 0; y = y0
    for ln in lines:
        f = fit(d, ln, W - 2 * X0, size, weight, 40)
        x = (W - d.textlength(ln, font=f)) / 2 if center else X0
        for wd in ln.split(" "):
            p = ease((t - k * stagger) / dur)
            if p > 0:
                c = (hl or {}).get(wd.strip(":?!,."), color)
                d.text((x, y + 46 * (1 - p)), wd, font=f, fill=c + (int(255 * p),))
            x += d.textlength(wd + " ", font=f); k += 1
        y += int(f.size * 1.22)
    base.alpha_composite(L.im)
    return y


def out_fade(base, t, start=0.9):
    """Sortie de scène : léger fondu vers le fond sur la fin."""
    if t > start:
        a = int(255 * ease((t - start) / (1 - start)) * 0.85)
        base.alpha_composite(Image.new("RGBA", (W, H), NAVY + (a,)))


def brand(base):
    d = ImageDraw.Draw(base)
    d.text((W - 90 - 330, 1560), "JADENOV", font=font("Bold", 32), fill=WHITE)
    d.text((W - 90 - 160, 1566), "DÉVELOPPEMENT", font=font("Light", 24), fill=SKY)


_av = {}
def avatar(base, av, t_local, x=X0, y=1230, D=300):
    key = av["img"]
    if key not in _av:
        im = Image.open(av["img"]).convert("RGB")
        box = av.get("face") or [0, 0, min(im.size), min(im.size)]
        im = im.crop(tuple(box)).resize((D, D), Image.LANCZOS)
        m = Image.new("L", (D * 4, D * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, D * 4 - 1, D * 4 - 1], fill=255)
        im.putalpha(m.resize((D, D), Image.LANCZOS)); _av[key] = im
    s = ease_back(t_local / 0.45, 2.2) if t_local < 0.45 else 1.0
    s = max(0.01, s)
    size = int((D + 12) * s)
    if size < 4: return
    ring = Image.new("RGBA", (D + 12, D + 12), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
    rd.ellipse([0, 0, D + 11, D + 11], fill=SKY + (255,))
    ring.alpha_composite(_av[key], (6, 6))
    ring = ring.resize((size, size), Image.LANCZOS)
    cx, cy = x + (D + 12) / 2, y + (D + 12) / 2 + 6 * math.sin(t_local * 3)
    base.alpha_composite(ring, (int(cx - size / 2), int(cy - size / 2)))


# ---------- scènes ----------
def sc_hook(base, s, t, dur):
    T = t * dur
    d = ImageDraw.Draw(base)
    w = int(ease(T / 0.5) * 140); d.rounded_rectangle([X0, 330, X0 + max(8, w), 346], radius=8, fill=SKY)
    # accroche lisible dès 0,0 s : les mots sont déjà presque en place à la 1re image et finissent leur glissement
    words_in(base, s["lines"], T + 0.25, 400, size=s.get("size", 92), stagger=0.02, hl={k: GOLD for k in s.get("highlight", [])})
    # flèche qui descend
    a = ease((T - 1.2) / 0.5); yy = 950 + 20 * math.sin(T * 6)
    if a > 0:
        L = Layer(); L.d.polygon([(X0 + 40, yy), (X0 + 80, yy), (X0 + 60, yy + 40)], fill=GOLD + (int(255 * a),))
        L.d.rectangle([X0 + 52, yy - 60, X0 + 68, yy], fill=GOLD + (int(255 * a),)); base.alpha_composite(L.im)


def sc_days(base, s, t, dur):
    T = t * dur
    y = words_in(base, [s["title"]], T, 330, size=66)
    days = s["days"]; n = len(days); cols = 7; cw = (W - 2 * X0 - (cols - 1) * 14) / cols; ch = 118
    d = ImageDraw.Draw(base)
    ybase = y + 60
    for i, dy in enumerate(days):
        p = ease((T - 0.25 - i * 0.06) / 0.3)
        if p <= 0: continue
        r, c = divmod(i, cols)
        x0 = X0 + c * (cw + 14); y0 = ybase + r * (ch + 16) + 30 * (1 - p)
        kind = dy["kind"]
        col = BLUE if kind == "work" else (DEEP if kind == "off" else RED)
        L = Layer(); L.d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=16, fill=col + (int(255 * p),))
        f = font("Bold", 34); lab = dy["label"]
        L.d.text((x0 + (cw - L.d.textlength(lab, font=f)) / 2, y0 + 22), lab, font=f, fill=WHITE + (int(255 * p),))
        tag = {"work": "", "off": "dim.", "holiday": "férié"}[kind]
        if tag:
            f2 = font("Light", 22); L.d.text((x0 + (cw - L.d.textlength(tag, font=f2)) / 2, y0 + 72), tag, font=f2, fill=PALE + (int(255 * p),))
        base.alpha_composite(L.im)
    cnt = s["counter"]; rows = math.ceil(n / cols)
    yc = ybase + rows * (ch + 16) + 50
    p = ease((T - 0.25 - n * 0.06) / 0.6)
    if p > 0:
        v = cnt["value"] * p
        txt = fr(v, cnt.get("decimals", 0)) + " " + cnt.get("unit", "")
        d.text((X0, yc), txt, font=font("Bold", 110), fill=GOLD)
        d.text((X0, yc + 140), cnt["label"], font=fit(d, cnt["label"], W - 2 * X0, 40, "Light"), fill=PALE)
    out_fade(base, t)


def sc_bar(base, s, t, dur):
    T = t * dur
    y = words_in(base, [s["title"]], T, 330, size=66)
    d = ImageDraw.Draw(base); dec = s.get("decimals", 1)
    p = ease((T - 0.3) / 1.0)
    yb = y + 120; bw = W - 2 * X0
    d.rounded_rectangle([X0, yb, X0 + bw, yb + 90], radius=45, fill=DEEP)
    fw = int(bw * s["value"] / s["max"] * p)
    if fw > 90: d.rounded_rectangle([X0, yb, X0 + fw, yb + 90], radius=45, fill=SKY)
    # graduations
    for k in range(int(s["max"]) + 1):
        xx = X0 + bw * k / s["max"]
        d.line([xx, yb + 104, xx, yb + 120], fill=LIGHT, width=3)
    d.text((X0, yb + 130), "0", font=font("Regular", 28), fill=LIGHT)
    mx = fr(s["max"], 0); d.text((X0 + bw - d.textlength(mx, font=font("Regular", 28)), yb + 130), mx, font=font("Regular", 28), fill=LIGHT)
    v = fr(s["value"] * p, dec) + " " + s.get("unit", "")
    d.text((X0, yb + 220), v, font=font("Bold", 110), fill=WHITE)
    d.text((X0, yb + 360), s["label"], font=fit(d, s["label"], bw, 40, "Light"), fill=PALE)
    if s.get("sub"):
        a = ease((T - 1.2) / 0.4)
        if a > 0:
            L = Layer(); L.d.text((X0, yb + 430 + 20 * (1 - a)), s["sub"], font=fit(L.d, s["sub"], bw, 34, "Medium"), fill=SKY + (int(255 * a),)); base.alpha_composite(L.im)
    out_fade(base, t)


def sc_compare(base, s, t, dur):
    T = t * dur
    y = words_in(base, [s["title"]], T, 330, size=66)
    d = ImageDraw.Draw(base); dec = s.get("decimals", 1); unit = s.get("unit", "")
    mx = max(s["a"]["value"], s["b"]["value"]); bw = W - 2 * X0
    yb = y + 90
    for i, (it, col) in enumerate([(s["a"], SKY), (s["b"], WHITE)]):
        p = ease((T - 0.2 - i * 0.35) / 0.8)
        yy = yb + i * 190
        d.text((X0, yy), it["label"], font=fit(d, it["label"], 600, 36, "Medium"), fill=PALE)
        val = fr(it["value"], dec) + " " + unit
        f = font("Bold", 44); d.text((X0 + bw - d.textlength(val, font=f), yy - 6), val, font=f, fill=col)
        d.rounded_rectangle([X0, yy + 60, X0 + bw, yy + 120], radius=30, fill=DEEP)
        fw = int(bw * it["value"] / mx * p)
        if fw > 60: d.rounded_rectangle([X0, yy + 60, X0 + fw, yy + 120], radius=30, fill=col)
    # écart qui clignote en rouge
    g = ease((T - 1.2) / 0.5)
    if g > 0:
        lo = min(s["a"]["value"], s["b"]["value"])
        xa = X0 + bw * lo / mx; xb = X0 + bw
        yy = yb + 190 + 60
        L = Layer(); pulse = 0.75 + 0.25 * math.sin(T * 9)
        L.d.rounded_rectangle([xa, yy - 8, xb, yy + 68], radius=34, outline=RED + (int(255 * g * pulse),), width=8)
        base.alpha_composite(L.im)
        yy2 = yb + 420
        val = fr(s["gap"]["value"], dec) + " " + unit
        L = Layer(); L.d.text((X0, yy2 + 30 * (1 - g)), val, font=font("Bold", 110), fill=RED + (int(255 * g),))
        L.d.text((X0, yy2 + 140 + 30 * (1 - g)), s["gap"]["label"], font=fit(L.d, s["gap"]["label"], bw, 40, "Light"), fill=PALE + (int(255 * g),))
        base.alpha_composite(L.im)
    out_fade(base, t)


def sc_counter(base, s, t, dur):
    T = t * dur
    y = words_in(base, [s["title"]], T, 330, size=66)
    d = ImageDraw.Draw(base)
    p = ease((T - 0.2) / 1.3)
    cx, cy, R = W / 2, y + 330, 250
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=DEEP, width=26)
    d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * p, fill=GOLD, width=26)
    txt = fr(s["value"] * p, s.get("decimals", 2)) + " " + s.get("unit", "")
    f = fit(d, txt, 2 * R - 70, 100, "Bold")
    d.text((cx - d.textlength(txt, font=f) / 2, cy - f.size * 0.65), txt, font=f, fill=WHITE)
    d.text((cx - d.textlength(s["label"], font=font("Light", 34)) / 2, cy + 60), s["label"], font=font("Light", 34), fill=PALE)
    if s.get("sub"):
        a = ease((T - 1.4) / 0.4)
        if a > 0:
            L = Layer(); f2 = fit(L.d, s["sub"], W - 2 * X0, 34, "Medium")
            L.d.text(((W - L.d.textlength(s["sub"], font=f2)) / 2, cy + R + 60 + 20 * (1 - a)), s["sub"], font=f2, fill=SKY + (int(255 * a),)); base.alpha_composite(L.im)
    out_fade(base, t, 0.93)


def sc_end(base, s, t, dur):
    T = t * dur
    y = words_in(base, s["title_lines"], T, 330, size=80)
    d = ImageDraw.Draw(base)
    w = int(ease((T - 0.4) / 0.4) * 120); d.rounded_rectangle([X0, y + 20, X0 + max(8, w), y + 32], radius=6, fill=BLUE)
    y += 80
    for i, b in enumerate(s.get("bullets", [])[:3]):
        a = ease((T - 0.5 - i * 0.18) / 0.35)
        if a > 0:
            L = Layer(); xx = X0 + 40 * (1 - a)
            L.d.ellipse([xx, y + 18, xx + 22, y + 40], fill=SKY + (int(255 * a),))
            L.d.text((xx + 44, y), b, font=fit(L.d, b, W - 2 * X0 - 60, 42, "Light"), fill=PALE + (int(255 * a),))
            base.alpha_composite(L.im)
        y += 74
    a = ease_back((T - 1.0) / 0.5, 1.6)
    if T > 1.0:
        cta = s["cta"]; f = fit(d, cta, W - 2 * X0 - 120, 48, "Bold")
        tw = d.textlength(cta, font=f); bw = tw + 120; bh = 120
        pulse = 1 + 0.03 * math.sin(T * 6)
        sc = max(0.05, a) * pulse
        btn = Image.new("RGBA", (int(bw), bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn)
        bd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=60, fill=BLUE + (255,))
        bd.text((60, (bh - f.size * 1.25) / 2), cta, font=f, fill=WHITE)
        nb = btn.resize((max(2, int(bw * sc)), max(2, int(bh * sc))), Image.LANCZOS)
        cx, cy = X0 + bw / 2, y + 60 + bh / 2
        base.alpha_composite(nb, (int(cx - nb.width / 2), int(cy - nb.height / 2)))


SCENES = {"hook": sc_hook, "days": sc_days, "bar": sc_bar, "compare": sc_compare, "counter": sc_counter, "end": sc_end}


def timeline(cfg):
    out, t0 = [], 0.0
    for s in cfg["scenes"]:
        out.append((t0, t0 + s["dur"], s)); t0 += s["dur"]
    return out, t0


def render_at(cfg, tl, T):
    base = Image.new("RGBA", (W, H), NAVY + (255,))
    background(base, T)
    for a, b, s in tl:
        if a <= T < b or (s is tl[-1][2] and T >= a):
            tt = cl((T - a) / s["dur"])
            # transition d'entrée : glissement latéral du calque de scène
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            SCENES[s["type"]](lay, s, tt, s["dur"])
            p = ease((T - a) / 0.3) if s is not tl[0][2] else 1.0
            off = int(120 * (1 - p))
            if p < 1:
                lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay2.alpha_composite(lay, (off, 0))
                arr = np.array(lay2); arr[..., 3] = (arr[..., 3] * p).astype(np.uint8); lay = Image.fromarray(arr)
            base.alpha_composite(lay)
            for av in cfg.get("avatars", []):
                if s["type"] in av.get("scenes", []) or s.get("name") in av.get("scenes", []):
                    lim = av.get("until")
                    if lim is None or (T - a) <= lim:
                        avatar(base, av, T - a)
            break
    brand(base)
    return base.convert("RGB")


def main(cfg_path, out, ffmpeg="ffmpeg", frames=None):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    tl, total = timeline(cfg)
    if frames:
        for T in frames:
            render_at(cfg, tl, min(T, total - 1 / FPS)).save(os.path.splitext(out)[0] + f"_t{T:05.2f}.png")
        print("frames OK"); return
    work = os.path.dirname(os.path.abspath(out)) or "."
    silent = os.path.join(work, "_m_silent.mp4"); wav = os.path.join(work, "_m_music.wav")
    n = int(round(total * FPS))
    p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(render_at(cfg, tl, k / FPS).tobytes())
    p.stdin.close(); p.wait(); assert p.returncode == 0
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from reel_render import music
    music(wav, total)
    tmp = out + ".tmp.mp4"
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out); os.remove(silent); os.remove(wav)
    print("OK", out, round(total, 1), "s")


if __name__ == "__main__":
    args = sys.argv[1:]; frames = None
    if "--frames" in args:
        i = args.index("--frames"); frames = [float(x) for x in args[i + 1].split(",")]; args = args[:i] + args[i + 2:]
    if len(args) > 2 and args[2]: FONTDIR = args[2]
    main(args[0], args[1], args[3] if len(args) > 3 else "ffmpeg", frames)
