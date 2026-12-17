#!/usr/bin/env python3
"""
Genera sfondi personalizzati per Microsoft Teams Rooms on Android e Teams panels.

Uso:
    python3 build_backgrounds.py config.json [--outdir DIR] [--only profilo1,profilo2]

Il config JSON (vedi ../assets/example_config.json) indica colori, logo,
nome della sala e dispositivi. Le geometrie dei profili sono in pixel di riferimento
(1920 di larghezza) e vengono scalate per il 4K.

Dipendenze: numpy, Pillow; rsvg-convert (librsvg) se il logo è SVG.
"""
import argparse, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---------------------------------------------------------------- font
FONT_DIRS = ["/usr/share/fonts/opentype/inter/", "/usr/share/fonts/truetype/inter/"]
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf"


def font(weight, size):
    """weight: Light | Regular | SemiBold | Bold. Usa Inter Display se c'è, altrimenti DejaVu."""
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
# Coordinate in pixel sul canvas di riferimento (W0 x H0). Valori verificati con:
#  - template PSD ufficiali Microsoft (FoR 16:9),
#  - foto raddrizzate di dispositivi reali (console Yealink 16:10, pannello Yealink 16:10).
PROFILES = {
    # Schermo principale di sala (front-of-room), 16:9. Template: QR-16x9 FoR Template MTRA.psd
    "for_main": dict(
        size=(1920, 1080), kind="for_main",
        frames=[(77, 78, 652, 437), (1244, 182, 1836, 904)],     # blocco QR+ora, calendario
        text_x=97,                       # margine sinistro 5% = bordo riquadro QR
        text_zone=(482, 880),            # tra fine "Room information" (42%) e inizio "Tips" (~900)
        text_max_w=1080,                 # resta a sinistra della cornice calendario
        file_name="{prefix}-Right-FoR.jpg", max_bytes=500_000),
    # Secondo schermo (extended/left) 16:9: niente UI fissa a parte i suggerimenti
    "for_extended": dict(
        size=(1920, 1080), kind="for_extended",
        file_name="{prefix}-Left-FoR.jpg", max_bytes=500_000),
    # Console touch 16:10 (es. Yealink): misure prese dal dispositivo reale
    "console_16x10": dict(
        size=(1920, 1200), kind="console",
        frames=[(40, 48, 290, 382), (310, 48, 790, 382),           # QR, data/ora/sala
                (1015, 116, 1878, 566), (1015, 580, 1878, 1087)],  # stato+Prenota, elenco riunioni
        buttons_x=(273, 520, 765), buttons_y=(563, 859), button_r=69,
        label_tops=(634, 930), label_line_h=(50, 92),
        file_name="{prefix}-Console.jpg", max_bytes=500_000),
    # Console touch 16:9: misure dallo schema Microsoft "16:9 - Touch console dimensions"
    "console_16x9": dict(
        size=(1920, 1080), kind="console",
        frames=[(44, 44, 284, 334), (338, 44, 800, 334),
                (1094, 88, 1880, 576), (1094, 590, 1880, 990)],
        buttons_x=(312, 551, 791), buttons_y=(460, 745), button_r=66,
        label_tops=(528, 813), label_line_h=(48, 88),
        file_name="{prefix}-Console-16x9.jpg", max_bytes=500_000),
    # Pannello fuori porta (Teams panel) 16:10, es. Yealink RoomPanel: misure dal dispositivo
    "panel_16x10": dict(
        size=(1920, 1200), kind="panel",
        frames=[(77, 58, 889, 542), (914, 62, 1859, 1126)],        # QR+ora+nome sala, calendario
        logo_center=(484, 888), logo_w=710,
        file_name="{prefix}-Panel.jpg", min_bytes=100_000, max_bytes=2_000_000),
}


# ---------------------------------------------------------------- elementi grafici
class Painter:
    def __init__(self, cfg):
        c = cfg["colors"]
        self.dark = hex2rgb(c["dark"])
        self.mid = hex2rgb(c["mid"])
        self.primary = hex2rgb(c["primary"])
        self.glow = tuple(int(v) for v in hex2rgb(c.get("glow", "#78B4FF")))
        self.light = tuple(int(v) for v in hex2rgb(c.get("light", "#F2F2F2")))
        self.grey = tuple(int(v) for v in hex2rgb(c.get("grey", "#B2B2B2")))
        self.pattern = cfg.get("pattern", "dots")

    def background(self, W, H, seed=7):
        """Sfumatura: lato sinistro scuro (orologio, info sala, suggerimenti in bianco)."""
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        t = np.clip((x / W) * 0.8 - np.abs(y / H - 0.5) * 0.25 + 0.1, 0, 1)[..., None]
        img = np.where(t < 0.55, self.dark + (self.mid - self.dark) * (t / 0.55),
                       self.mid + (self.primary - self.mid) * ((t - 0.55) / 0.45))
        d = np.sqrt((x - W * 0.8) ** 2 + (y - H * 0.75) ** 2) / W
        img += (np.clip(1 - d * 1.8, 0, 1) ** 2)[..., None] * (self.primary * 0.25 + 10)
        img += np.random.default_rng(seed).normal(0, 1.6, img.shape)   # evita banding
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

    def dots(self, W, H, x_from=0.45, seed=42):
        """Griglia di punti collegati che compare verso destra."""
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if self.pattern == "none":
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
        """Cornice arrotondata con alone, disegnata a 2x per bordi morbidi."""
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
        """Anello aderente al bordo del pulsante (raggio = raggio del pulsante)."""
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
        """Riquadro morbido dietro l'etichetta di un pulsante."""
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


# ---------------------------------------------------------------- logo
def load_logo(cfg, width_hint=2000):
    """Restituisce il logo RGBA ritagliato al contenuto. SVG -> rsvg-convert. Opzionale ricolorazione bianca."""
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


def paste_logo(img, logo, x, y, w, anchor="lt"):
    lg = logo.resize((round(w), round(logo.height * w / logo.width)), Image.LANCZOS)
    if anchor == "c":
        x, y = x - lg.width / 2, y - lg.height / 2
    img.alpha_composite(lg, (round(x), round(y)))
    return lg.size


# ---------------------------------------------------------------- testo sala
def split_name(name):
    """'Sala Riunioni' -> ['Sala', 'Riunioni'] (prima riga sottile, seconda in grassetto)."""
    words = name.split()
    if len(words) <= 1:
        return [name]
    return [words[0], " ".join(words[1:])]


def draw_room_name(img, name, x, top, bottom, max_w, k):
    """Disegna il nome sala allineato a sinistra, il più grande possibile entro zona e larghezza."""
    td = ImageDraw.Draw(img)
    lines = split_name(name)
    weights = ["Light", "Bold"] if len(lines) == 2 else ["Bold"]
    avail_h = bottom - top
    for size in range(200 * k, 40 * k, -2 * k):
        fs = [font(w, size) for w in weights]
        boxes = [td.textbbox((0, 0), t, font=f) for t, f in zip(lines, fs)]
        widths = [b[2] - b[0] for b in boxes]
        gap = round(size * 0.12)
        cap = [b[3] - b[1] for b in boxes]
        total_h = sum(cap) + gap * (len(lines) - 1)
        if max(widths) <= max_w and total_h <= avail_h:
            break
    y = bottom - total_h          # testo appoggiato al fondo della zona, logo sopra
    for t, f, b in zip(lines, fs, boxes):
        col = (242, 242, 242, 255) if f is fs[0] and len(lines) == 2 else (255, 255, 255, 255)
        td.text((x - b[0], y - b[1]), t, font=f, fill=col)
        y += (b[3] - b[1]) + gap
    return bottom - total_h       # y dove inizia il testo


# ---------------------------------------------------------------- costruzione per profilo
def build(profile_key, cfg, painter, logo, k=1):
    P = PROFILES[profile_key]
    W0, H0 = P["size"]
    W, H = W0 * k, H0 * k
    sc = lambda v: v * k
    img = Image.alpha_composite(painter.background(W, H, 11), painter.dots(W, H, 0.45 if P["kind"] != "console" else 0.5))
    for f in P.get("frames", []):
        img = painter.frame(img, [sc(v) for v in f], radius=sc(23), fill_a=24)

    room = cfg.get("room_name", "").strip()
    if P["kind"] == "for_main":
        x = sc(P["text_x"])
        top, bottom = sc(P["text_zone"][0]), sc(P["text_zone"][1])
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if room:
            # logo sopra (fascia alta della zona), nome sala sotto, tutto allineato a sinistra
            logo_h = 0
            if logo is not None:
                lw = min(sc(380), sc(P["text_max_w"]))
                lh = logo.height * lw / logo.width
                paste_logo(layer, logo, x, top, lw)
                logo_h = lh + sc(40)
            draw_room_name(layer, room, x, top + logo_h, bottom, sc(P["text_max_w"]), k)
        elif logo is not None:
            lw = sc(min(700, P["text_max_w"]))
            paste_logo(layer, logo, x, (top + bottom) / 2 - logo.height * lw / logo.width / 2, lw)
        img = Image.alpha_composite(img, layer)

    elif P["kind"] == "for_extended":
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if logo is not None:
            paste_logo(layer, logo, W / 2, H * 0.45, W * 0.40, anchor="c")
        if room:
            td = ImageDraw.Draw(layer)
            f = font("SemiBold", sc(44))
            spaced = "   ".join(" ".join(w) for w in room.upper().split())   # S A L A   R I U N I O N I
            b = td.textbbox((0, 0), spaced, font=f)
            td.text((W / 2 - (b[2] - b[0]) / 2 - b[0], H * 0.62), spaced, font=f, fill=painter.light + (235,))
        img = Image.alpha_composite(img, layer)

    elif P["kind"] == "console":
        lines = cfg.get("console_label_lines", [[2, 1, 1], [1, 2, 1]])   # default: etichette in italiano
        for r, cy in enumerate(P["buttons_y"]):
            for c, cx in enumerate(P["buttons_x"]):
                if cfg.get("label_pills", True):
                    n = lines[r][c]
                    y0 = sc(P["label_tops"][r])
                    img = painter.pill(img, sc(cx), y0, y0 + sc(P["label_line_h"][n - 1]), sc(200 if n == 1 else 214))
                img = painter.ring(img, sc(cx), sc(cy), sc(P["button_r"]))

    elif P["kind"] == "panel":
        if logo is not None:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            cx, cy = P["logo_center"]
            paste_logo(layer, logo, sc(cx), sc(cy), sc(P["logo_w"]), anchor="c")
            img = Image.alpha_composite(img, layer)
    return img.convert("RGB")


def save_within(img, path, max_bytes, min_bytes=0):
    """JPG: riduce la qualità finché il file sta sotto max_bytes."""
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
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    os.makedirs(a.outdir, exist_ok=True)
    cfg["_workdir"] = a.outdir
    painter = Painter(cfg)
    logo = load_logo(cfg)
    prefix = cfg.get("file_prefix", "Background")
    wanted = [p for p in (a.only.split(",") if a.only else cfg.get("devices", list(PROFILES)))]
    for key in wanted:
        if key not in PROFILES:
            print("profilo sconosciuto:", key, file=sys.stderr)
            continue
        P = PROFILES[key]
        scales = [1] + ([2] if cfg.get("make_4k") and P["kind"].startswith("for") else [])
        for k in scales:
            img = build(key, cfg, painter, logo, k)
            name = P["file_name"].format(prefix=prefix)
            if k == 2:
                name = name.replace(".jpg", "-4K.jpg")
            out = os.path.join(a.outdir, name)
            size = save_within(img, out, P.get("max_bytes", 500_000), P.get("min_bytes", 0))
            print(f"{out}\t{img.size[0]}x{img.size[1]}\t{size // 1024} KB")


if __name__ == "__main__":
    main()
