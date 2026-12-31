"""Moteur de Reels Jadenov : config JSON -> MP4 vertical 1080x1920 (avec musique).
Usage : python reel_render.py config.json sortie.mp4 [dossier_polices] [ffmpeg]
"""
import sys, json, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
NAVY = (11, 30, 70); DEEP = (18, 59, 114); BLUE = (30, 111, 192); SKY = (95, 163, 222)
LIGHT = (169, 205, 239); PALE = (238, 245, 252); WHITE = (255, 255, 255)
YEL = (255, 242, 204); GREEN = (229, 244, 228); INK = (30, 34, 45); GREY = (120, 128, 140)
X0, ROWH = 90, 74
FONTDIR = "/usr/share/fonts/truetype/google-fonts/"
_fc = {}
def font(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTDIR, f"Poppins-{w}.ttf"), s)
    return _fc[k]
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def fr(x, d=2): return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")

def fit(d, text, w, size, weight="Regular", minsize=22):
    while size > minsize and d.textlength(text, font=font(weight, size)) > w: size -= 2
    return font(weight, size)

def caption(d, text, y=200, size=66):
    for i, ln in enumerate(text.split("\n")):
        f = fit(d, ln, 860, size, "Bold", 40)
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2 - 60, y + i * (size + 18)), ln, font=f, fill=WHITE)

def brand(d):
    d.text((X0, 1440), "JADENOV", font=font("Bold", 34), fill=WHITE)
    d.text((X0 + 175, 1446), "DÉVELOPPEMENT", font=font("Light", 28), fill=SKY)

def table(d, tb, y0, rows, typed, typing_t, offset=0, cascade=None):
    cols = tb["columns"]; inp = set(tb.get("input_cols", [])); res = set(tb.get("result_cols", []))
    x = X0
    for name, w in cols:
        d.rectangle([x, y0, x + w - 4, y0 + ROWH - 4], fill=DEEP)
        d.text((x + 14, y0 + 20), name, font=fit(d, name, w - 24, 30, "Medium"), fill=WHITE)
        x += w
    y = y0 + ROWH - offset
    for i, r in enumerate(rows):
        if y > 1380: break
        if y < y0 + ROWH - 2: y += ROWH; continue
        if cascade is None:
            prog = 1 if i < typed else (typing_t if i == typed else 0)
        else:
            prog = 1 if i < typed else ease((cascade * (len(rows) - typed) - (i - typed)))
        x = X0
        order = sorted(inp)
        for c, (name, w) in enumerate(cols):
            bg = YEL if c in inp else (GREEN if c in res else WHITE)
            d.rectangle([x, y, x + w - 4, y + ROWH - 4], fill=bg)
            txt = str(r[c]) if c < len(r) else ""
            if c in inp:
                k = order.index(c); a = k / max(1, len(order)) * 0.95; b = (k + 1) / max(1, len(order)) * 0.95
                p = (prog - a) / (b - a)
                show = txt[:int(len(txt) * max(0, min(1, p)) + 0.999)] if p > 0 else ""
            elif c in res:
                show = txt if prog >= 1 else ""
            else:
                show = txt
            f = fit(d, show or "x", w - 24, 32, "Bold" if c in res else "Regular")
            d.text((x + 14, y + 18), show, font=f, fill=BLUE if c in res else INK)
            x += w
        y += ROWH

def card(d, y, c, t, big=False):
    h = 150 if big else 120
    d.rounded_rectangle([X0, y, W - 170, y + h], radius=22, fill=BLUE if big else WHITE)
    sub = c.get("sub")
    lab = c["label"]
    d.text((X0 + 34, y + (22 if sub else 38) + (8 if big else 0)), lab,
           font=fit(d, lab, 470, 34, "Medium"), fill=PALE if big else GREY)
    if sub: d.text((X0 + 34, y + 70), sub, font=fit(d, sub, 470, 26, "Light"), fill=LIGHT if big else GREY)
    if "text" in c: v = c["text"] if t > 0.05 else ""
    else: v = fr(float(c["value"]) * ease(t), int(c.get("decimals", 2))) + c.get("unit", "")
    f = fit(d, v or "0", 300, 58 if big else 48, "Bold")
    w = d.textlength(v, font=f)
    d.text((W - 170 - 34 - w, y + (h - (70 if big else 58)) / 2 - 4), v, font=f, fill=WHITE if big else NAVY)

def results(d, blk, t):
    caption(d, blk["title"])
    cards = blk["cards"][:5]
    y = 470
    for i, c in enumerate(cards):
        big = c.get("big", False)
        s = max(0, min(1, (t - i * 0.12) / 0.35))
        card(d, y, c, s, big)
        y += (170 if big else 150)
    if blk.get("note"): d.text((X0, y + 10), blk["note"], font=fit(d, blk["note"], 880, 28, "Light"), fill=LIGHT)
    brand(d)

def frame(cfg, scene, t):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    tb = cfg["table"]; rows = tb["rows"] + tb.get("more_rows", [])
    if scene == "hook":
        caption(d, cfg["hook"], size=70)
        table(d, tb, 520 + int(700 * (1 - ease(t / 0.8))), rows, 0, 0); brand(d)
    elif scene == "type":
        caption(d, tb["title"])
        n = len(tb["rows"]); per = 1.0 / n
        k = int(min(n - 0.001, t / per)); tt = (t - k * per) / per
        if t >= 1: k, tt = n, 0
        table(d, tb, 520, rows, k, min(1, tt * 1.15)); brand(d)
    elif scene == "more":
        caption(d, tb.get("more_title", ""))
        extra = len(tb.get("more_rows", []))
        off = int(ease(t) * ROWH * max(0, len(rows) - 10))
        table(d, tb, 520, rows, len(tb["rows"]), 0, offset=off, cascade=min(1, t * 1.4) if extra else 1); brand(d)
    elif scene in ("res1", "res2"):
        results(d, cfg[scene], t)
    elif scene == "end":
        e = cfg["end"]; y = 470
        for ln in e["title_lines"]:
            d.text((X0, y), ln, font=fit(d, ln, 860, 72, "Bold"), fill=WHITE); y += 92
        d.rectangle([X0, y + 26, X0 + 90, y + 34], fill=BLUE); y += 76
        for ln in e.get("bullets", [])[:4]:
            d.text((X0, y), ln, font=fit(d, ln, 860, 42, "Light"), fill=PALE); y += 70
        if t > 0.1:
            cta = e.get("cta", "Lien Etsy en bio"); f = fit(d, cta, W - X0 - 40 - 120, 44, "Bold", 30)
            w = d.textlength(cta, font=f)
            d.rounded_rectangle([X0, y + 60, X0 + w + 120, y + 170], radius=55, fill=BLUE)
            d.text((X0 + 60, y + 86), cta, font=f, fill=WHITE)
        brand(d)
    return im

def music(path, dur):
    SR = 44100; beat = 60 / 104; n = int(SR * dur); out = np.zeros(n)
    def note(m): return 440 * 2 ** ((m - 69) / 12)
    def add(st, s):
        i = int(st * SR)
        if i >= n: return
        j = min(n, i + len(s)); out[i:j] += s[:j - i]
    chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]; bass = [36, 33, 29, 31]; bar = 4 * beat
    for b in range(int(dur / bar) + 1):
        c = chords[b % 4]; s0 = b * bar; L = int(bar * SR); k = np.arange(L) / SR
        pad = sum(np.sin(2 * np.pi * note(m) * k) + 0.3 * np.sin(4 * np.pi * note(m) * k) for m in c)
        add(s0, pad * np.minimum(1, k / 0.4) * np.minimum(1, (bar - k) / 0.4) * 0.05)
        for q in range(4):
            st = s0 + q * beat
            Lb = int(beat * 0.9 * SR); kb = np.arange(Lb) / SR
            add(st, np.sin(2 * np.pi * note(bass[b % 4]) * kb) * np.exp(-kb / 0.25) * np.minimum(1, kb / 0.005) * 0.28)
            if q in (0, 2):
                Lk = int(0.25 * SR); kk = np.arange(Lk) / SR; f = 110 * np.exp(-kk * 18) + 45
                add(st, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-kk * 9) * 0.55)
            if q in (1, 3):
                Lc = int(0.15 * SR)
                add(st, np.random.default_rng(b * 4 + q).standard_normal(Lc) * np.exp(-np.arange(Lc) / SR * 30) * 0.12)
            for e8 in (0, 0.5):
                Lh = int(0.05 * SR); hh = np.random.default_rng(b * 8 + q * 2 + int(e8 * 2) + 99).standard_normal(Lh)
                add(st + e8 * beat, np.diff(hh, prepend=0) * np.exp(-np.arange(Lh) / SR * 80) * 0.05)
            m = c[(q + b) % 3] + 12; La = int(beat * 0.8 * SR); ka = np.arange(La) / SR
            add(st + 0.5 * beat, (np.sin(2 * np.pi * note(m) * ka) + 0.2 * np.sin(6 * np.pi * note(m) * ka)) * np.exp(-ka / 0.18) * 0.09)
    fi, fo = int(0.3 * SR), int(1.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi); out[-fo:] *= np.linspace(1, 0, fo)
    out /= np.max(np.abs(out)) * 1.1
    st = np.stack([out, np.roll(out, 220)], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767 * 0.6).astype(np.int16).tobytes())

def main(cfg_path, out, ffmpeg="ffmpeg"):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    scenes = [("hook", 2.4, 1.0), ("type", 1.1 + 1.3 * len(cfg["table"]["rows"]), 0.85)]
    if cfg["table"].get("more_rows"): scenes.append(("more", 3.0, 1.0))
    scenes.append(("res1", 6.0, 0.8))
    if cfg.get("res2"): scenes.append(("res2", 3.6, 0.75))
    scenes.append(("end", 3.4, 1.0))
    work = os.path.dirname(os.path.abspath(out)); files = []
    for i, (sc, dur, hold) in enumerate(scenes):
        n = int(round(dur * FPS)); f = os.path.join(work, f"_sc{i}.mp4"); tmp = f + ".tmp.mp4"
        p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for k in range(n):
            p.stdin.write(frame(cfg, sc, min(1, (k / (n - 1)) / hold)).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0; os.replace(tmp, f); files.append(f)
    total = sum(s[1] for s in scenes)
    lst = os.path.join(work, "_list.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    silent = os.path.join(work, "_silent.mp4"); wav = os.path.join(work, "_music.wav")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    music(wav, total)
    tmp = out + ".tmp.mp4"
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
    for f in files + [lst, silent, wav]: os.remove(f)
    print("OK", out, round(total, 1), "s")

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3]: FONTDIR = sys.argv[3]
    main(sys.argv[1], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else "ffmpeg")
