#!/usr/bin/env python3
"""
Sfondi personalizzati per Microsoft Teams Rooms on Android e Teams panels.

Scopo principale: produrre immagini alla risoluzione e nel formato giusti per ogni
dispositivo, sapendo esattamente dove stanno gli elementi di sistema (orologio, info sala,
QR, pulsanti, calendario, suggerimenti, aiuto) per non sovrapporci logo e testi.
Le evidenziazioni (cornici, anelli sui pulsanti, riquadri sotto le etichette) sono opzionali.

Uso:
    python3 build_backgrounds.py config.json [--outdir DIR] [--only p1,p2] [--guides]

--guides  salva anche, per ogni profilo:
          <prefix>-<profilo>-guide.png   PNG trasparente con le zone di sistema (da usare
                                         come livello guida in qualsiasi programma grafico)
          <prefix>-<profilo>-preview.jpg sfondo finale con le zone sovrapposte (verifica)

Dipendenze: numpy, Pillow; rsvg-convert (librsvg) se il logo è SVG.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

# ---------------------------------------------------------------- font
FONT_DIRS = ["/usr/share/fonts/opentype/inter/", "/usr/share/fonts/truetype/inter/"]
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf"


def font(weight, size):
    """weight: Light | Regular | SemiBold | Bold. Inter Display se presente, altrimenti DejaVu."""
    for d in FONT_DIRS:
        for fam in ("InterDisplay-", "Inter-"):
            p = d + fam + weight + ".otf"
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.truetype(FALLBACK.format("-Bold" if weight in ("Bold", "SemiBold") else ""), size)


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


# ---------------------------------------------------------------- profili dispositivo
# Coordinate in pixel sul canvas di riferimento; scalate x2 per il 4K.
#   zones      = elementi di sistema da NON coprire con logo/testi (etichetta, box)
#   margins    = margini di sicurezza (sx, alto, dx, basso) in px
#   safe_area  = area consigliata per logo e testo
#   frames/buttons/label_* = posizioni per le evidenziazioni opzionali
# Fonti: template PSD Microsoft (FoR 16:9), schema Microsoft console 16:9,
# foto raddrizzate di dispositivi reali (console e pannello Yealink 16:10).
PROFILES = {
    "for_main": dict(
        title="Schermo di sala principale 16:9", size=(1920, 1080), kind="for_main",
        margins=(96, 108, 96, 108),
        zones=[("Info sala, QR, ora (max 46% x 42%)", (0, 0, 884, 454)),
               ("Suggerimenti (max 46% x 16%)", (0, 907, 884, 1080)),
               ("Calendario (30% x 65% se >=1920x1024)", (1258, 190, 1826, 892)),
               ("Zoom", (1782, 925, 1890, 1035))],
        safe_area=(97, 470, 1200, 890),
        frames=[(77, 78, 652, 437), (1244, 182, 1836, 904)],
        file_name="{prefix}-Right-FoR.jpg", max_bytes=500_000),
    "for_extended": dict(
        title="Secondo schermo (esteso) 16:9", size=(1920, 1080), kind="for_extended",
        margins=(96, 108, 96, 108),
        zones=[],
        safe_area=(96, 108, 1824, 972),
        file_name="{prefix}-Left-FoR.jpg", max_bytes=500_000),
    "console_16x10": dict(
        title="Console touch 16:10 (misurata su Yealink)", size=(1920, 1200), kind="console",
        margins=(48, 53, 48, 53),
        zones=[("Info sala, QR, ora (42% x 32%)", (0, 0, 806, 384)),
               ("Pulsanti azione + etichette", (150, 430, 890, 1020)),
               ("Calendario (44% x 80%)", (1027, 128, 1866, 1075)),
               ("Suggerimenti (42% x 11%)", (0, 1068, 900, 1200)),
               ("Aiuto", (1796, 1105, 1866, 1170))],
        safe_area=None,
        frames=[(40, 48, 290, 382), (310, 48, 790, 382),
                (1015, 116, 1878, 566), (1015, 580, 1878, 1087)],
        buttons_x=(273, 520, 765), buttons_y=(563, 859), button_r=69,
        label_tops=(634, 930), label_line_h=(50, 92),
        file_name="{prefix}-Console.jpg", max_bytes=500_000),
    "console_16x9": dict(
        title="Console touch 16:9 (schema Microsoft)", size=(1920, 1080), kind="console",
        margins=(48, 48, 48, 48),
        zones=[("Info sala, QR, ora (42% x 32%)", (0, 0, 806, 346)),
               ("Pulsanti azione + etichette", (235, 380, 870, 915)),
               ("Calendario (44% x 80%)", (1105, 98, 1870, 980)),
               ("Suggerimenti (42% x 11%)", (0, 961, 806, 1080)),
               ("Aiuto (4% x 7%)", (1786, 990, 1872, 1066))],
        safe_area=None,
        frames=[(44, 44, 284, 334), (338, 44, 800, 334),
                (1094, 88, 1880, 576), (1094, 590, 1880, 990)],
        buttons_x=(312, 551, 791), buttons_y=(460, 745), button_r=66,
        label_tops=(528, 813), label_line_h=(48, 88),
        file_name="{prefix}-Console-16x9.jpg", max_bytes=500_000),
    "panel_16x10": dict(
        title="Pannello fuori porta 16:10 (misurato su Yealink)", size=(1920, 1200), kind="panel",
        margins=(77, 58, 61, 74),
        zones=[("QR, ora, data, nome sala", (0, 0, 902, 540)),
               ("Calendario + Prenota", (931, 85, 1839, 1105)),
               ("Impostazioni", (1838, 1105, 1906, 1172))],
        safe_area=(77, 600, 900, 1140),
        frames=[(77, 58, 889, 542), (914, 62, 1859, 1126)],
        logo_center=(484, 888), logo_w=710,
        file_name="{prefix}-Panel.jpg", min_bytes=100_000, max_bytes=2_000_000),
}


def highlights(cfg):
    """Evidenziazioni opzionali: tutte spente se non richieste."""
    h = cfg.get("highlights", {})
    if isinstance(h, bool):
        h = {"frames": h, "buttons": h, "labels": h}
    return {k: bool(h.get(k, False)) for k in ("frames", "buttons", "labels")}


# ---------------------------------------------------------------- grafica
class Painter:
    def __init__(self, cfg):
        c = cfg["colors"]
        self.dark, self.mid, self.primary = hex2rgb(c["dark"]), hex2rgb(c["mid"]), hex2rgb(c["primary"])
        t = lambda k, d: tuple(int(v) for v in hex2rgb(c.get(k, d)))
        self.glow, self.light, self.grey = t("glow", "#78B4FF"), t("light", "#F2F2F2"), t("grey", "#B2B2B2")
        self.pattern = cfg.get("pattern", "dots")
        self.bg_image = cfg.get("background_image")
        self.darken_left = cfg.get("darken_left", 0.65)

    def background(self, W, H, seed=7):
        if self.bg_image:
            return self.image_background(W, H)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        t = np.clip((x / W) * 0.8 - np.abs(y / H - 0.5) * 0.25 + 0.1, 0, 1)[..., None]
        img = np.where(t < 0.55, self.dark + (self.mid - self.dark) * (t / 0.55),
                       self.mid + (self.primary - self.mid) * ((t - 0.55) / 0.45))
        d = np.sqrt((x - W * 0.8) ** 2 + (y - H * 0.75) ** 2) / W
        img += (np.clip(1 - d * 1.8, 0, 1) ** 2)[..., None] * (self.primary * 0.25 + 10)
        img += np.random.default_rng(seed).normal(0, 1.6, img.shape)
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

    def image_background(self, W, H):
        """Immagine del cliente ritagliata al formato esatto (cover) e scurita a sinistra,
        così orologio, info sala e suggerimenti in bianco restano leggibili."""
        im = ImageOps.fit(Image.open(self.bg_image).convert("RGB"), (W, H), Image.LANCZOS)
        if self.darken_left > 0:
            x = np.linspace(1, 0, W, dtype=np.float32)
            a = (np.clip(x * 1.8 - 0.2, 0, 1) * self.darken_left * 255).astype(np.uint8)
            shade = Image.new("RGBA", (W, H), tuple(int(v) for v in self.dark) + (0,))
            shade.putalpha(Image.fromarray(np.tile(a, (H, 1))))
            im = Image.alpha_composite(im.convert("RGBA"), shade)
        return im.convert("RGBA")

    def dots(self, W, H, x_from=0.45, seed=42):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if self.pattern == "none" or self.bg_image:
            return layer
        dr = ImageDraw.Draw(layer)
        rng = np.random.default_rng(seed)
        step, s = round(W / 40), W / 1920
        pts = []
        for gy in range(step // 2, H, step):
            for gx in range(step // 2, W, step):
                f = np.clip((gx / W - x_from) / (1 - x_from), 0, 1)
                if f <= 0.02:
                    continue
                a = int(25 + 110 * f * rng.uniform(0.5, 1.0))
                r = (1.6 + 1.6 * f) * s
                dr.ellipse([gx - r, gy - r, gx + r, gy + r], fill=self.light + (a,))
                if f > 0.45 and rng.random() < 0.08:
                    pts.append((gx, gy))
        for i, p in enumerate(pts):
            for q in pts[i + 1:]:
                if abs(p[0] - q[0]) + abs(p[1] - q[1]) <= step * 3 and rng.random() < 0.5:
                    dr.line([p, q], fill=self.grey + (70,), width=max(1, round(2 * s)))
        for p in pts:
            r = 5 * s
            dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(255, 255, 255, 190))
        return Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6 * s)), layer)

    def frame(self, img, box, radius, fill_a=22):
        W, H = img.size
        s = W / 1920
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle(box, radius, outline=self.glow + (170,), width=round(10 * s))
        img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(14 * s)))
        S = 2
        ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([v * S for v in box], radius * S, fill=self.light + (fill_a,),
                                             outline=(255, 255, 255, 200), width=round(3 * S * s))
        return Image.alpha_composite(img, ov.resize(img.size, Image.LANCZOS))

    def ring(self, img, cx, cy, r):
        s = img.size[0] / 1920
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        e = 4 * s
        ImageDraw.Draw(g).ellipse([cx - r - e, cy - r - e, cx + r + e, cy + r + e],
                                  outline=self.glow + (200,), width=round(12 * s))
        img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(10 * s)))
        S = 2
        ov = Image.new("RGBA", (img.size[0] * S, img.size[1] * S), (0, 0, 0, 0))
        ImageDraw.Draw(ov).ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                                   outline=(255, 255, 255, 215), width=round(3 * S * s))
        return Image.alpha_composite(img, ov.resize(img.size, Image.LANCZOS))

    def pill(self, img, cx, y0, y1, w):
        s = img.size[0] / 1920
        box = [cx - w / 2, y0, cx + w / 2, y1]
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle(box, 22 * s, fill=self.glow + (60,))
        img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(10 * s)))
        S = 2
        dark = tuple(int(v) for v in self.dark)
        ov = Image.new("RGBA", (img.size[0] * S, img.size[1] * S), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([v * S for v in box], 22 * S * s, fill=dark + (110,),
                                             outline=(255, 255, 255, 110), width=round(2 * S * s))
        return Image.alpha_composite(img, ov.resize(img.size, Image.LANCZOS))


# ---------------------------------------------------------------- logo e testo
def load_logo(cfg, width_hint=2000):
    path = cfg.get("logo")
    if not path:
        return None
    if path.lower().endswith(".svg"):
        out = os.path.join(cfg["_workdir"], "_logo_render.png")
        subprocess.run(["rsvg-convert", "-w", str(width_hint), path, "-o", out], check=True)
        lg = Image.open(out).convert("RGBA")
    else:
        lg = Image.open(path).convert("RGBA")
    if cfg.get("logo_make_white", False):
        a = lg.getchannel("A")
        lg = Image.new("RGBA", lg.size, (255, 255, 255, 0))
        lg.putalpha(a)
    bb = lg.getbbox()
    return lg.crop(bb) if bb else lg


def paste_logo(layer, logo, x, y, w, anchor="lt"):
    lg = logo.resize((round(w), round(logo.height * w / logo.width)), Image.LANCZOS)
    if anchor == "c":
        x, y = x - lg.width / 2, y - lg.height / 2
    layer.alpha_composite(lg, (round(x), round(y)))
    return (round(x), round(y), round(x) + lg.width, round(y) + lg.height)


def split_name(name):
    words = name.split()
    return [name] if len(words) <= 1 else [words[0], " ".join(words[1:])]


def draw_room_name(layer, name, x, top, bottom, max_w, k):
    """Nome sala allineato a sinistra, il più grande possibile entro zona e larghezza."""
    td = ImageDraw.Draw(layer)
    lines = split_name(name)
    weights = ["Light", "Bold"] if len(lines) == 2 else ["Bold"]
    for size in range(200 * k, 40 * k, -2 * k):
        fs = [font(w, size) for w in weights]
        boxes = [td.textbbox((0, 0), t, font=f) for t, f in zip(lines, fs)]
        gap = round(size * 0.12)
        total_h = sum(b[3] - b[1] for b in boxes) + gap * (len(lines) - 1)
        if max(b[2] - b[0] for b in boxes) <= max_w and total_h <= bottom - top:
            break
    y = bottom - total_h
    y0 = y
    for i, (t, f, b) in enumerate(zip(lines, fs, boxes)):
        col = (242, 242, 242, 255) if (i == 0 and len(lines) == 2) else (255, 255, 255, 255)
        td.text((x - b[0], y - b[1]), t, font=f, fill=col)
        y += (b[3] - b[1]) + gap
    return (x, y0, x + max(b[2] - b[0] for b in boxes), y - gap)


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


# ---------------------------------------------------------------- costruzione
def build(key, cfg, painter, logo, k=1):
    """Restituisce (immagine RGB, lista dei box di contenuto posizionati)."""
    P = PROFILES[key]
    W, H = P["size"][0] * k, P["size"][1] * k
    sc = lambda v: v * k
    hl = highlights(cfg)
    placed = []
    img = Image.alpha_composite(painter.background(W, H, 11),
                                painter.dots(W, H, 0.5 if P["kind"] == "console" else 0.45))
    if hl["frames"]:
        for f in P.get("frames", []):
            img = painter.frame(img, [sc(v) for v in f], radius=sc(23), fill_a=24)

    room = cfg.get("room_name", "").strip()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if P["kind"] == "for_main":
        x0, top, x1, bottom = [sc(v) for v in P["safe_area"]]
        max_w = x1 - x0
        if room:
            logo_h = 0
            if logo is not None:
                lw = min(sc(380), max_w)
                placed.append(paste_logo(layer, logo, x0, top, lw))
                logo_h = logo.height * lw / logo.width + sc(40)
            placed.append(draw_room_name(layer, room, x0, top + logo_h, bottom, max_w, k))
        elif logo is not None:
            lw = min(sc(700), max_w)
            placed.append(paste_logo(layer, logo, x0, (top + bottom) / 2 - logo.height * lw / logo.width / 2, lw))
    elif P["kind"] == "for_extended":
        if logo is not None:
            placed.append(paste_logo(layer, logo, W / 2, H * 0.45, W * 0.40, anchor="c"))
        if room:
            td = ImageDraw.Draw(layer)
            f = font("SemiBold", sc(44))
            spaced = "   ".join(" ".join(w) for w in room.upper().split())
            b = td.textbbox((0, 0), spaced, font=f)
            tx = W / 2 - (b[2] - b[0]) / 2 - b[0]
            td.text((tx, H * 0.62), spaced, font=f, fill=painter.light + (235,))
            placed.append((tx, H * 0.62, tx + b[2] - b[0], H * 0.62 + b[3]))
    elif P["kind"] == "console":
        lines = cfg.get("console_label_lines", [[2, 1, 1], [1, 2, 1]])
        for r, cy in enumerate(P["buttons_y"]):
            for c, cx in enumerate(P["buttons_x"]):
                if hl["labels"]:
                    n = lines[r][c]
                    y0 = sc(P["label_tops"][r])
                    img = painter.pill(img, sc(cx), y0, y0 + sc(P["label_line_h"][n - 1]),
                                       sc(200 if n == 1 else 214))
                if hl["buttons"]:
                    img = painter.ring(img, sc(cx), sc(cy), sc(P["button_r"]))
        # la console non ha spazio libero: niente logo né testo
    elif P["kind"] == "panel":
        if logo is not None:
            cx, cy = P["logo_center"]
            placed.append(paste_logo(layer, logo, sc(cx), sc(cy), sc(P["logo_w"]), anchor="c"))
    img = Image.alpha_composite(img, layer)
    return img.convert("RGB"), placed


def check_zones(key, placed, k):
    """Avvisa se logo o testo invadono una zona di sistema o escono dai margini."""
    P = PROFILES[key]
    W, H = P["size"][0] * k, P["size"][1] * k
    ml, mt, mr, mb = [v * k for v in P["margins"]]
    warn = []
    for box in placed:
        for label, z in P["zones"]:
            if overlaps(box, [v * k for v in z]):
                warn.append(f"contenuto {tuple(round(v) for v in box)} sovrapposto a '{label}'")
        if box[0] < ml or box[1] < mt or box[2] > W - mr or box[3] > H - mb:
            warn.append(f"contenuto {tuple(round(v) for v in box)} oltre i margini di sicurezza")
    return warn


WHITE_TEXT_ZONES = ("Info sala", "Suggerimenti", "QR")


def check_contrast(key, img, k):
    """Teams scrive in bianco in queste zone: serve contrasto >= 4.5:1 (testo piccolo)."""
    P = PROFILES[key]
    arr = np.asarray(img, dtype=np.float32) / 255.0
    lin = np.where(arr <= 0.03928, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)
    lum = lin[..., 0] * 0.2126 + lin[..., 1] * 0.7152 + lin[..., 2] * 0.0722
    warn = []
    for label, z in P["zones"]:
        if not label.startswith(WHITE_TEXT_ZONES):
            continue
        x0, y0, x1, y1 = [int(v * k) for v in z]
        L = float(np.percentile(lum[y0:y1, x0:x1], 90))     # le parti più chiare della zona
        ratio = 1.05 / (L + 0.05)
        if ratio < 4.5:
            warn.append(f"contrasto con il testo bianco in '{label}' = {ratio:.1f}:1 (< 4.5:1): "
                        f"scurire lo sfondo (darken_left) o usare colori più scuri")
    return warn


def guide_layer(key, k=1):
    """PNG trasparente con zone di sistema (rosso), margini (linee) e area consigliata (verde)."""
    P = PROFILES[key]
    W, H = P["size"][0] * k, P["size"][1] * k
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    f = font("SemiBold", 22 * k)
    ml, mt, mr, mb = [v * k for v in P["margins"]]
    for xx in (ml, W - mr):
        d.line([(xx, 0), (xx, H)], fill=(255, 200, 0, 220), width=2 * k)
    for yy in (mt, H - mb):
        d.line([(0, yy), (W, yy)], fill=(255, 200, 0, 220), width=2 * k)
    if P.get("safe_area"):
        sa = [v * k for v in P["safe_area"]]
        d.rectangle(sa, fill=(0, 200, 90, 45), outline=(0, 230, 110, 230), width=3 * k)
        d.text((sa[0] + 10 * k, sa[1] + 8 * k), "Area per logo e testo", font=f, fill=(180, 255, 200, 255))
    for label, z in P["zones"]:
        z = [v * k for v in z]
        d.rectangle(z, fill=(230, 40, 60, 80), outline=(255, 70, 90, 235), width=3 * k)
        d.text((z[0] + 10 * k, z[1] + 8 * k), label, font=f, fill=(255, 255, 255, 255),
               stroke_width=2 * k, stroke_fill=(120, 0, 20, 255))
    d.text((ml + 10 * k, H - mb + 8 * k), f"{P['title']} - {W}x{H}", font=f, fill=(255, 220, 80, 255),
           stroke_width=2 * k, stroke_fill=(0, 0, 0, 255))
    return g


def save_within(img, path, max_bytes, min_bytes=0):
    for q, sub in ((90, 0), (88, 0), (84, 0), (80, 2), (75, 2), (70, 2), (62, 2)):
        img.save(path, "JPEG", quality=q, subsampling=sub)
        size = os.path.getsize(path)
        if size <= max_bytes:
            break
    if size < min_bytes:
        img.save(path, "JPEG", quality=97, subsampling=0)
        size = os.path.getsize(path)
    return size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--only", default="")
    ap.add_argument("--guides", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    os.makedirs(a.outdir, exist_ok=True)
    cfg["_workdir"] = a.outdir
    painter = Painter(cfg)
    logo = load_logo(cfg)
    prefix = cfg.get("file_prefix", "Background")
    wanted = a.only.split(",") if a.only else cfg.get("devices", list(PROFILES))
    for key in wanted:
        if key not in PROFILES:
            print("profilo sconosciuto:", key, file=sys.stderr)
            continue
        P = PROFILES[key]
        for k in [1] + ([2] if cfg.get("make_4k") and P["kind"].startswith("for") else []):
            img, placed = build(key, cfg, painter, logo, k)
            name = P["file_name"].format(prefix=prefix)
            if k == 2:
                name = name.replace(".jpg", "-4K.jpg")
            out = os.path.join(a.outdir, name)
            size = save_within(img, out, P.get("max_bytes", 500_000), P.get("min_bytes", 0))
            print(f"{out}\t{img.size[0]}x{img.size[1]}\t{size // 1024} KB")
            for w in check_zones(key, placed, k) + check_contrast(key, img, k):
                print("  ATTENZIONE:", w)
            if a.guides and k == 1:
                g = guide_layer(key)
                base = os.path.join(a.outdir, f"{prefix}-{key}")
                g.save(base + "-guide.png")
                Image.alpha_composite(img.convert("RGBA"), g).convert("RGB").save(base + "-preview.jpg", quality=85)
                print(f"  guida: {base}-guide.png  anteprima: {base}-preview.jpg")


if __name__ == "__main__":
    main()
