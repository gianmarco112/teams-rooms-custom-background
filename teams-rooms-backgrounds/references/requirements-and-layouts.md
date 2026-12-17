# Requisiti Microsoft e geometrie validate

Verificare sempre online prima di consegnare (Microsoft aggiorna le pagine):
- Teams Rooms on Android: https://learn.microsoft.com/en-us/microsoftteams/rooms/custom-backgrounds-android
- Teams panels: https://learn.microsoft.com/en-us/microsoftteams/devices/custom-background-panels
- Template PSD: Android download id=106161 (FoR, extended, console, touchboard); panels id=106223.

## Teams Rooms on Android (schermo di sala + console)
- Licenza **Teams Rooms Pro**; app ≥ 1449/1.0.96.2024070201.
- Formati JPG/JPEG/PNG. Peso: la pagina dice "sotto 20 MB" ma una nota nel caricamento dice
  "sotto 500 KB" → stare **sotto 500 KB** (lo script lo fa da solo).
- Minimo FoR 1920×1080; consigliato 1920×1080 (1080p) o 3840×2160 (4K), solo 16:9.
- Console: minimo 1280×720; consigliato 1920×1080 (16:9) o 1280×800 (16:10).
- Oltre il consigliato → center crop. **Un 16:9 su console 16:10 viene tagliato ai lati
  e tutto si sposta**: generare sempre nel rapporto del dispositivo.
- Nomi file suggeriti: `<Cliente>-Right-FoR.jpg` (principale), `-Left-FoR.jpg` (esteso),
  `-Console.jpg`.
- Caricamento (doc): Teams Pro Management Portal → Rooms → sala → Settings → Theme →
  custom wallpaper. Le immagini finiscono nel profilo di configurazione.

### Zone da lasciare libere (percentuali "fino a")
FoR 16:9 — margini 5% sx/dx, 10% alto/basso:
- in alto a sx (ora + info sala, QR): 46% L × 42% A
- in basso a sx (suggerimenti): 46% L × 16% A
- a destra (calendario): 30% L se schermo ≥1920 px (33% sotto), 65% A se ≥1024 px (72% sotto)
- Testi, loghi e icone: al centro o nella fascia sinistra tra 42% e ~84% di altezza.

Console 16:9 — margini 2,5% sx/dx, 4,4% alto/basso:
- in alto a sx 42% × 32%; in basso a sx 42% × 11%; calendario 44% × 80%; aiuto 4% × 7%
- pulsanti: centrati in verticale tra info sala e suggerimenti, in orizzontale tra bordo
  sinistro e calendario; spazio orizzontale tra pulsanti 5,6% L, verticale 8,6% A.
- Diametro pulsante ≈ passo tra i centri − 5,6% L (≈ 132–138 px a 1920).

## Teams panels (pannello fuori porta)
- Licenza Teams Rooms Pro o Teams Shared Devices; app ≥ 1449/1.0.96.2024081207.
- Minimo 1280×720; JPG/PNG; **100 KB – 2 MB**; un'immagine.
- Angolo in alto scuro per orologio bianco; contrasto 4,5:1 testo piccolo, 3:1 grande.
- Caricamento: Teams admin center → Teams devices → Panels → Configuration profiles →
  Device settings → Background → Use a custom background.
- Il pannello mostra già il nome della sala: **non** ripeterlo nello sfondo.

## Zone di sistema e geometrie dei profili (canvas di riferimento, px)
Le zone esatte di ogni profilo sono in `PROFILES[...]["zones"]` dentro
`scripts/build_backgrounds.py`; `--guides` le disegna (rosso = elementi di sistema,
giallo = margini, verde = area per logo e testo). Lo script segnala con `ATTENZIONE` logo o
testo che invadono una zona o i margini, e un contrasto con il testo bianco < 4,5:1 nelle zone
di info sala e suggerimenti. Le coordinate qui sotto sono quelle delle evidenziazioni opzionali.

| Profilo | Canvas | Fonte | Elementi |
|---|---|---|---|
| for_main | 1920×1080 | template QR-16x9 FoR | cornice QR+ora (77,78)-(652,437); calendario (1244,182)-(1836,904); testo da x=97, zona y 482–880 |
| for_extended | 1920×1080 | template Dual FoR | nessuna UI fissa: logo grande centrato + nome sala |
| console_16x10 | 1920×1200 | foto Yealink raddrizzata | QR (40,48)-(290,382); info (310,48)-(790,382); pulsanti x 273/520/765, y 563/859, r 69; calendario (1015,116)-(1878,566) + (1015,580)-(1878,1087) |
| console_16x9 | 1920×1080 | schema Microsoft console | QR (44,44)-(284,334); info (338,44)-(800,334); pulsanti x 312/551/791, y 460/745, r 66; calendario (1094,88)-(1880,576) + (1094,590)-(1880,990) |
| panel_16x10 | 1920×1200 | foto Yealink RoomPanel | blocco QR+ora+nome (77,58)-(889,542); calendario (914,62)-(1859,1126); logo centro (484,888) largo 710 |

Per un dispositivo nuovo: fotografare la schermata home con lo sfondo attuale, raddrizzare con
`check_overlay.py photo ... --grid`, misurare sulla griglia e aggiungere un profilo.

## Lezioni apprese (da non ripetere)
- Lo scopo principale sono le misure e le zone; cornici, anelli e riquadri sono un extra
  opzionale (spenti di default) da attivare solo se il cliente li vuole.
- Anello attorno al pulsante con raggio maggiore del pulsante = "doppio cerchio" visibile.
  Raggio anello = raggio pulsante, alone solo all'esterno.
- Le etichette dei pulsanti sono allineate in alto: il riquadro sotto deve avere l'altezza
  di 1 o 2 righe a seconda della lingua (`console_label_lines`). Italiano:
  Riunione immediata (2), Chiama (1), Condividi (1) / Lavagna (1), Partecipa con un ID (2), Altro (1).
  Inglese: Meet now (1), Call (1), Share (1) / Whiteboard (1), Join with an ID (2), More (1).
- Il testo grande sullo schermo di sala non deve entrare nella fascia suggerimenti (~y 900)
  e va allineato al margine 5% (= bordo del riquadro QR), non "a occhio".
- Logo scuro su fondo scuro non si legge: usare la versione bianca o `logo_make_white`.
- Grana leggera nello sfondo evita il banding ma gonfia i PNG: consegnare JPG.
