"""Série anonyme « J'automatise ma boutique Etsy, semaine N » : config JSON -> MP4 1080x1920.
Scènes : accroche, schéma animé de nœuds (style n8n), chiffre clé / courbe, appel « WORKFLOW », fin.
Présentateur (v3, 11/12/2026) : avatar dessiné (clé "avatar" du JSON, chemin relatif au JSON ou absolu) en grand sur
l'accroche (moitié haute, léger zoom), en vignette ronde 240 px en bas à gauche sur le schéma et le chiffre, en grand sur la fin.
Sans "avatar" : ancien rendu (téléphone WhatsApp si "chat" est fourni).
Aucun nom de boutique, de produit ou de niche : tout vient du JSON.
Usage : python serie_render.py config.json sortie.mp4 [dossier_polices] [ffmpeg] [--frames dossier]
"""
import sys, json, os, subprocess
from PIL import Image, ImageDraw, ImageFilter
import reel_render as R
from reel_render import W, H, FPS, NAVY, DEEP, BLUE, SKY, LIGHT, PALE, WHITE, GREY, font, ease, fit, music

def center(d, txt, y, f, fill=WHITE):
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=fill)

def lines_center(d, lines, y, size, weight="Bold", fill=WHITE, gap=18):
    for ln in lines:
        f = fit(d, ln, 900, size, weight, 36); center(d, ln, y, f, fill); y += size + gap
    return y

def tag(d, txt, y):
    f = font("Medium", 30); w = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - w) / 2 - 30, y, (W + w) / 2 + 30, y + 60], radius=30, fill=DEEP)
    center(d, txt, y + 12, f, SKY)

AV = {"img": None}

def load_avatar(c, cfg_path):
    a = c.get("avatar")
    if not a: return
    if not os.path.isabs(a): a = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), a)
    AV["img"] = Image.open(a).convert("RGB")
    AV["focus"] = c.get("avatar_focus", 0.30)  # hauteur relative du visage dans l'image

def crop_cover(img, w, h, zoom=1.0, fy=0.3):
    s = max(w / img.width, h / img.height) * zoom
    im = img.resize((int(img.width * s + 0.5), int(img.height * s + 0.5)), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int(min(max(0, im.height * fy - h * 0.42), im.height - h))
    return im.crop((x, y, x + w, y + h))

def avatar_top(im, t, h=980):
    a = AV["img"]
    if a is None: return
    pic = crop_cover(a, W, h, 1.0 + 0.06 * ease(t), AV["focus"])
    im.paste(pic, (0, 0))
    fade = Image.new("L", (W, h), 0); fd = ImageDraw.Draw(fade)
    for i in range(260): fd.line([(0, h - 260 + i), (W, h - 260 + i)], fill=int(255 * (i / 259) ** 1.4))
    im.paste(Image.new("RGB", (W, h), NAVY), (0, 0), fade)

def avatar_card(im, t, box=(250, 130, 830, 860)):
    a = AV["img"]
    if a is None: return
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    pic = crop_cover(a, w, h, 1.0 + 0.04 * ease(t), AV["focus"])
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=60, fill=255)
    d = ImageDraw.Draw(im); d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], radius=66, fill=SKY)
    im.paste(pic, (x0, y0), m)

def avatar_round(im, x=40, y=1630, s=240):
    a = AV["img"]
    if a is None: return
    pic = crop_cover(a, s, s, 1.35, AV["focus"])
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s - 1, s - 1], fill=255)
    d = ImageDraw.Draw(im); d.ellipse([x - 8, y - 8, x + s + 8, y + s + 8], fill=SKY)
    im.paste(pic, (x, y), m)

def note_side(d, txt, y, size):
    # note placée à droite de la vignette ronde quand l'avatar est présent
    if AV["img"] is None: return lines_center(d, [txt], y, size, "Light", LIGHT)
    x0, x1 = 320, W - 50; f = fit(d, txt, x1 - x0, size, "Light", 22)
    d.text((x0 + (x1 - x0 - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=LIGHT)

WA = (37, 211, 102); WA_DARK = (7, 94, 84); WA_BG = (236, 229, 221); WA_OUT = (220, 248, 198)

def check(d, x, y, s, col):
    d.line([(x, y + s * 0.5), (x + s * 0.38, y + s * 0.85), (x + s, y)], fill=col, width=max(4, int(s / 6)))

def bubble(d, txt, y, out, t, sub=None, tick=False):
    if t <= 0: return y
    a = ease(min(1, t / 0.5)); f = font("Medium", 44); fs = font("Light", 30)
    w = max(d.textlength(txt, font=f), d.textlength(sub, font=fs) if sub else 0) + 60 + (50 if tick else 0)
    h = 96 + (44 if sub else 0)
    px0, px1 = 200, W - 200
    x = px1 - 30 - w if out else px0 + 30
    dy = int(30 * (1 - a))
    d.rounded_rectangle([x, y + dy, x + w, y + h + dy], radius=22, fill=WA_OUT if out else WHITE)
    tx = x + 30
    if tick: check(d, tx, y + dy + 30, 34, WA_DARK); tx += 54
    d.text((tx, y + dy + 22), txt, font=f, fill=(30, 34, 45))
    if sub: d.text((x + 30, y + dy + 80), sub, font=fs, fill=(110, 118, 128))
    return y + h + 34

def phone(d, c, t, y0=760):
    px0, px1, py1 = 200, W - 200, y0 + 820
    d.rounded_rectangle([px0 - 14, y0 - 14, px1 + 14, py1 + 14], radius=70, fill=(4, 14, 36))
    d.rounded_rectangle([px0, y0, px1, py1], radius=58, fill=WA_BG)
    d.rounded_rectangle([px0, y0, px1, y0 + 130], radius=58, fill=WA_DARK); d.rectangle([px0, y0 + 70, px1, y0 + 130], fill=WA_DARK)
    d.ellipse([px0 + 40, y0 + 40, px0 + 100, y0 + 100], fill=SKY)
    d.text((px0 + 125, y0 + 48), c.get("phone_title", "Mon assistant"), font=font("SemiBold", 36), fill=WHITE)
    y = y0 + 190
    for i, m in enumerate(c["chat"]):
        y = bubble(d, m["text"], y, m.get("out", False), (t - m["at"]) / 0.25, m.get("sub"), m.get("tick", False))

def hook(d, c, t):
    if AV["img"] is not None and not c.get("chat"):
        tag(d, c["badge"], 990)
        a = ease(t / 0.35)
        f = fit(d, c["hook_lines"][0], 960, 88, "Bold", 50); center(d, c["hook_lines"][0], 1090 + int(50 * (1 - a)), f, WHITE)
        if len(c["hook_lines"]) > 1:
            f2 = fit(d, c["hook_lines"][1], 960, 88, "Bold", 50); center(d, c["hook_lines"][1], 1200 + int(50 * (1 - a)), f2, SKY)
        if c.get("hook_sub") and t > 0.3: lines_center(d, [c["hook_sub"]], 1360, 40, "Light", LIGHT)
        return
    tag(d, c["badge"], 140)
    a = ease(t / 0.35)
    f = fit(d, c["hook_lines"][0], 920, 92, "Bold", 50); center(d, c["hook_lines"][0], 260 + int(60 * (1 - a)), f, WHITE)
    if len(c["hook_lines"]) > 1:
        f2 = fit(d, c["hook_lines"][1], 920, 92, "Bold", 50); center(d, c["hook_lines"][1], 380 + int(60 * (1 - a)), f2, SKY)
    if c.get("hook_sub"): lines_center(d, [c["hook_sub"]], 530, 38, "Light", LIGHT)
    phone(d, c, t, 660)

def node(d, x, y, w, h, title, sub, icon, state):
    # state 0 = éteint, 0..1 = allumage, 1 = allumé
    on = state >= 1
    border = SKY if state > 0 else (45, 70, 115)
    fill = (22, 52, 100) if state > 0 else (16, 40, 82)
    d.rounded_rectangle([x, y, x + w, y + h], radius=26, fill=fill, outline=border, width=6 if state > 0 else 3)
    cx, cy, r = x + 70, y + h / 2, 38
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLUE if state > 0 else DEEP)
    fi = font("Bold", 34); d.text((cx - d.textlength(icon, font=fi) / 2, cy - 24), icon, font=fi, fill=WHITE)
    d.text((x + 135, y + (22 if sub else 40)), title, font=fit(d, title, w - 160, 40, "SemiBold", 28), fill=WHITE if state > 0 else LIGHT)
    if sub: d.text((x + 135, y + 78), sub, font=fit(d, sub, w - 160, 28, "Light", 22), fill=LIGHT if state > 0 else GREY)
    if on:
        d.ellipse([x + w - 52, y + 18, x + w - 22, y + 48], fill=(92, 200, 120))

def arrow(d, x, y0, y1, p):
    d.line([x, y0, x, y1], fill=(45, 70, 115), width=8)
    if p > 0:
        ye = y0 + (y1 - y0) * min(1, p)
        d.line([x, y0, x, ye], fill=SKY, width=8)
    col = SKY if p >= 1 else (45, 70, 115)
    d.polygon([(x - 18, y1 - 6), (x + 18, y1 - 6), (x, y1 + 16)], fill=col)

def schema(d, c, t):
    lines_center(d, [c["schema_title"]], 150, 56)
    nodes = c["nodes"][:5]; n = len(nodes)
    nh, gap = 150, 78; total = n * nh + (n - 1) * gap
    y0 = 330 + (1180 - total) / 2; x, w = 110, W - 220
    seg = 1.0 / n
    for i, nd in enumerate(nodes):
        st = (t - i * seg) / (seg * 0.45)
        st = max(0.0, min(1.0, st)) if t >= i * seg else 0.0
        y = y0 + i * (nh + gap)
        node(d, x, y, w, nh, nd["title"], nd.get("sub", ""), nd.get("icon", "•"), st)
        if i < n - 1:
            p = (t - i * seg - seg * 0.45) / (seg * 0.55)
            arrow(d, W / 2, y + nh + 6, y + nh + gap - 14, max(0, p))
    if c.get("schema_note"):
        note_side(d, c["schema_note"], 1720, 32)

def result(d, c, t):
    rs = c["result"]
    lines_center(d, [rs["title"]], 230, 56)
    v = rs["value"]; shown = int(round(v * ease(t / 0.6)))
    f = font("Bold", 300); center(d, f"{shown}", 420, f, WHITE)
    lines_center(d, rs["label_lines"], 800, 48, "Medium", SKY)
    y = 1010
    for i, s in enumerate(rs.get("secondary", [])[:3]):
        if t > 0.35 + i * 0.12:
            d.rounded_rectangle([110, y, W - 110, y + 120], radius=22, fill=DEEP)
            d.text((150, y + 36), s["label"], font=fit(d, s["label"], 560, 34, "Medium", 24), fill=PALE)
            vv = s["value"]; fv = fit(d, vv, 260, 52, "Bold", 30)
            d.text((W - 150 - d.textlength(vv, font=fv), y + 28), vv, font=fv, fill=WHITE)
        y += 140
    curve = rs.get("curve") or []
    if len(curve) >= 2:
        cx0 = 340 if AV["img"] is not None else 150; cy0, cw, ch = y + 30, W - cx0 - 150, 260
        mx = max(p[1] for p in curve) or 1; k = len(curve)
        pts = [(cx0 + i * cw / (k - 1), cy0 + ch - p[1] / mx * ch) for i, p in enumerate(curve)]
        upto = ease(t / 0.8) * (k - 1)
        for i in range(k - 1):
            if upto <= i: break
            a, b = pts[i], pts[i + 1]; q = min(1, upto - i)
            d.line([a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=SKY, width=8)
        for i, (px, py) in enumerate(pts):
            if i <= upto:
                d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=WHITE)
                lb = curve[i][0]; fl = font("Light", 26); d.text((px - d.textlength(lb, font=fl) / 2, cy0 + ch + 20), lb, font=fl, fill=LIGHT)
    if rs.get("note"):
        note_side(d, rs["note"], 1740, 30)

def cta(d, c, t):
    if AV["img"] is not None:
        y = lines_center(d, c["cta_lines"], 930, 66)
        if t > 0.15:
            word = c.get("cta_word", "WORKFLOW"); f = font("Bold", 92); w = d.textlength(word, font=f)
            s = 0.9 + 0.1 * ease((t - 0.15) / 0.3); bw, bh = (w + 140) * s, 170 * s
            d.rounded_rectangle([(W - bw) / 2, y + 20, (W + bw) / 2, y + 20 + bh], radius=int(bh / 2), fill=BLUE)
            center(d, word, y + 20 + (bh - 125) / 2, f, WHITE)
        if c.get("cta_sub"): lines_center(d, [c["cta_sub"]], y + 230, 38, "Light", LIGHT)
        return
    lines_center(d, c["cta_lines"], 640, 66)
    if t > 0.15:
        word = c.get("cta_word", "WORKFLOW"); f = font("Bold", 92); w = d.textlength(word, font=f)
        s = 0.9 + 0.1 * ease((t - 0.15) / 0.3)
        bw, bh = (w + 140) * s, 170 * s
        d.rounded_rectangle([(W - bw) / 2, 900, (W + bw) / 2, 900 + bh], radius=int(bh / 2), fill=BLUE)
        center(d, word, 900 + (bh - 125) / 2, f, WHITE)
    if c.get("cta_sub"): lines_center(d, [c["cta_sub"]], 1150, 38, "Light", LIGHT)

def end(d, c, t):
    if AV["img"] is not None:
        y = lines_center(d, c["end_lines"], 950, 78)
        d.rectangle([W / 2 - 60, y + 10, W / 2 + 60, y + 18], fill=BLUE)
        if c.get("end_sub"): lines_center(d, [c["end_sub"]], y + 50, 40, "Light", LIGHT)
        return
    lines_center(d, c["end_lines"], 760, 78)
    d.rectangle([W / 2 - 60, 960, W / 2 + 60, 968], fill=BLUE)
    if c.get("end_sub"): lines_center(d, [c["end_sub"]], 1010, 40, "Light", LIGHT)

SCENES = {"hook": hook, "schema": schema, "result": result, "cta": cta, "end": end}
DUR = [("hook", 3.2, 1.0), ("schema", 9.2, 0.88), ("result", 6.0, 0.85), ("cta", 2.8, 1.0), ("end", 2.2, 1.0)]

def frame(c, sc, t, g=None):
    im = Image.new("RGB", (W, H), NAVY)
    if AV["img"] is not None:
        if sc == "hook" and not c.get("chat"): avatar_top(im, t)
        elif sc in ("cta", "end"): avatar_card(im, t if sc == "cta" else 1)
    d = ImageDraw.Draw(im); SCENES[sc](d, c, t)
    if AV["img"] is not None and sc in ("schema", "result"): avatar_round(im); d = ImageDraw.Draw(im)
    if g is not None:
        d.rectangle([0, 0, W, 10], fill=DEEP); d.rectangle([0, 0, int(W * g), 10], fill=SKY)
    return im

def render(cfg_path, out, ffmpeg="ffmpeg", silent_out=None):
    c = json.load(open(cfg_path, encoding="utf-8")); load_avatar(c, cfg_path)
    work = os.path.dirname(os.path.abspath(out)); files = []
    TOT = sum(x[1] for x in DUR); acc = 0.0
    for i, (sc, dur, hold) in enumerate(DUR):
        n = int(round(dur * FPS)); f = os.path.join(work, f"_s{i}.mp4")
        p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p", f],
                             stdin=subprocess.PIPE)
        for k in range(n): p.stdin.write(frame(c, sc, min(1, (k / (n - 1)) / hold), (acc + k / FPS) / TOT).tobytes())
        p.stdin.close(); p.wait(); assert p.returncode == 0; files.append(f); acc += dur
    total = sum(s[1] for s in DUR)
    lst = os.path.join(work, "_l.txt"); open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    sil = silent_out or os.path.join(work, "_silent.mp4"); wav = os.path.join(work, "_m.wav")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-an", "-movflags", "+faststart", sil], check=True)
    music(wav, total)
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", sil, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
    for f in files + [lst, wav]: os.remove(f)
    if not silent_out: os.remove(sil)
    print("OK", out, total, "s")

def preview(cfg_path, out_png, sc, t):
    c = json.load(open(cfg_path, encoding="utf-8")); load_avatar(c, cfg_path)
    frame(c, sc, t, 0.5).save(out_png)

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3]: R.FONTDIR = sys.argv[3]
    if "--preview" in sys.argv:
        i = sys.argv.index("--preview"); preview(sys.argv[1], sys.argv[2], sys.argv[i + 1], float(sys.argv[i + 2])); sys.exit()
    render(sys.argv[1], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else "ffmpeg", sys.argv[5] if len(sys.argv) > 5 else None)
