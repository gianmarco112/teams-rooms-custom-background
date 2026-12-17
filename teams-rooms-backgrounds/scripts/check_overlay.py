#!/usr/bin/env python3
"""
Verifica di allineamento. Due modalità:

1) Foto del dispositivo -> raddrizza lo schermo e lo sovrappone allo sfondo generato
   python3 check_overlay.py photo FOTO.jpg SFONDO.jpg "x1,y1 x2,y2 x3,y3 x4,y4" OUT.jpg [--grid]
   Gli angoli dello schermo nella foto vanno dati in senso orario da alto-sinistra
   (stimali guardando la foto). --grid salva anche la foto raddrizzata con griglia
   ogni 100 px per misurare le posizioni reali degli elementi.

2) Template PSD Microsoft -> estrae il livello delle guide e lo sovrappone
   python3 check_overlay.py psd TEMPLATE.psd SFONDO.jpg OUT.jpg [NOME_LIVELLO]
   Livelli guida noti: QRFoR (FoR 16:9), QRConsole (console 16:9, 1280x720).
   Richiede: pip install --break-system-packages psd-tools
"""
import sys
import numpy as np


def photo_mode(photo, bg, corners, out, grid):
    import cv2
    im = cv2.imread(photo)
    me = cv2.imread(bg)
    H, W = me.shape[:2]
    src = np.float32([[float(v) for v in c.split(",")] for c in corners.split()])
    dst = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    rect = cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_CUBIC)
    cv2.imwrite(out, cv2.addWeighted(me, 0.5, rect, 0.5, 0))
    if grid:
        g = rect.copy()
        for x in range(0, W, 100):
            cv2.line(g, (x, 0), (x, H), (0, 255, 255), 1)
            cv2.putText(g, str(x), (x + 2, 18), 0, 0.5, (0, 255, 255), 1)
        for y in range(0, H, 100):
            cv2.line(g, (0, y), (W, y), (0, 255, 255), 1)
            cv2.putText(g, str(y), (2, y - 3), 0, 0.5, (0, 255, 255), 1)
        gout = out.rsplit(".", 1)[0] + "_grid.jpg"
        cv2.imwrite(gout, g)
        print("griglia:", gout)
    print("sovrapposizione:", out)


def psd_mode(psd, bg, out, layer_name=None):
    from psd_tools import PSDImage
    from PIL import Image
    p = PSDImage.open(psd)
    layers = list(p.descendants())
    if layer_name is None:
        cands = [l for l in layers if l.name in ("QRFoR", "QRConsole", "FoR", "Console")]
        if not cands:
            print("Livelli disponibili:", [l.name for l in layers])
            sys.exit(1)
        lay = cands[0]
    else:
        lay = [l for l in layers if l.name == layer_name][0]
    guide = lay.composite(viewport=(0, 0) + p.size).convert("RGBA")
    me = Image.open(bg).convert("RGBA")
    if me.size != guide.size:
        guide = guide.resize(me.size, Image.LANCZOS)
    Image.alpha_composite(me, guide).convert("RGB").save(out, quality=85)
    print("template", p.size, "livello", lay.name, "->", out)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("photo", "psd"):
        print(__doc__)
        sys.exit(1)
    if sys.argv[1] == "photo":
        photo_mode(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], "--grid" in sys.argv)
    else:
        psd_mode(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
