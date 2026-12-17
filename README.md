# Teams Rooms custom backgrounds

**[English](#english) · [Italiano](#italiano)**

![Front-of-room example](examples/front-of-room.jpg)

---

## English

A Claude skill (plus standalone Python scripts) that generates branded custom backgrounds for
**Microsoft Teams Rooms on Android** (front-of-room display, extended display, touch console)
and **Microsoft Teams panels** (the room panel outside the door).

Give it a customer logo, a colour theme (or the customer's website) and a room name, and it
produces backgrounds that respect the Teams UI layout:

- dark left side so the white clock, room info and tips stay readable;
- soft glowing frames behind the QR/time block and the room calendar;
- a ring hugging each touch-console button and a soft plate under each button label;
- logo and room name aligned to the 5% safe margin, kept out of the reserved UI zones;
- file size kept within Microsoft limits automatically (< 500 KB for Teams Rooms,
  100 KB – 2 MB for panels), optional 4K (3840×2160) output.

| Console 16:10 | Console 16:9 |
|---|---|
| ![](examples/console-16x10.jpg) | ![](examples/console-16x9.jpg) |
| **Door panel 16:10** | **Extended display** |
| ![](examples/panel-16x10.jpg) | ![](examples/extended-display.jpg) |

*Examples use the fictional "Contoso" brand.*

### Device profiles

| Profile | Size | Layout source |
|---|---|---|
| `for_main` | 1920×1080 (+4K) | Microsoft QR-16x9 FoR template |
| `for_extended` | 1920×1080 (+4K) | Microsoft dual FoR template |
| `console_16x10` | 1920×1200 | measured on a Yealink 16:10 console |
| `console_16x9` | 1920×1080 | Microsoft 16:9 touch console diagram |
| `panel_16x10` | 1920×1200 | measured on a Yealink 16:10 room panel |

A 16:9 image on a 16:10 console gets centre-cropped and every highlight ends up in the wrong
place, so always generate in the device's own aspect ratio. Other devices can be added by
photographing the home screen and measuring it with `check_overlay.py` (see below).

### Use as a Claude skill
Download or clone this repository and add the folder as a skill (it contains `SKILL.md`), or
build a package:

```bash
git clone https://github.com/gianmarco112/teams-rooms-custom-background.git
cd teams-rooms-custom-background && zip -r ../teams-rooms-backgrounds.skill . -x '.git/*' 'examples/*'
```

Then ask Claude something like *"Create Teams Rooms backgrounds for this customer"* and attach
the logo. The skill fetches brand colours from the website, re-checks Microsoft's current
requirements, generates the images and verifies them against the official templates or a
photo of the device.

### Use the scripts directly
Requirements: Python 3, `numpy`, `Pillow`, `opencv-python` (checks only), `rsvg-convert`
for SVG logos, optionally `psd-tools` for template checks. The Inter font is used when
installed, DejaVu otherwise.

```bash
python3 scripts/build_backgrounds.py examples/contoso.json --outdir out
```

Config keys (see `assets/example_config.json`):

| Key | Meaning |
|---|---|
| `file_prefix` | output file name prefix |
| `room_name` | shown large on the main display, spaced on the extended display |
| `logo` | SVG or PNG; `logo_make_white: true` recolours a dark logo to white |
| `colors` | `dark`, `mid`, `primary`, `light`, `grey`, `glow` (hex) |
| `devices` | list of profiles to generate |
| `make_4k` | also export 3840×2160 for front-of-room displays |
| `label_pills`, `console_label_lines` | label plates and how many lines each label uses (language dependent) |

### Verify the alignment

```bash
# against Microsoft's official template (download id 106161, PSD files not included here)
python3 scripts/check_overlay.py psd "QR-16x9 FoR Template MTRA.psd" out/Contoso-Right-FoR.jpg check.jpg

# against a photo of the real device: screen corners clockwise from top-left
python3 scripts/check_overlay.py photo photo.jpg out/Contoso-Console.jpg "598,60 2145,68 2132,1027 608,1030" check.jpg --grid
```

`scripts/site_colors.js` can be run in a browser console on the customer's website to list
its brand colour variables and the most used colours.

### Uploading
- **Teams Rooms on Android** (Teams Rooms Pro licence): Teams Pro Management Portal → Rooms →
  room → Settings → Theme → custom wallpaper.
- **Teams panels** (Teams Rooms Pro or Teams Shared Devices licence): Teams admin center →
  Teams devices → Panels → Configuration profiles → Device settings → Background.

Requirements change: check the current Microsoft docs
([Teams Rooms on Android](https://learn.microsoft.com/microsoftteams/rooms/custom-backgrounds-android),
[Teams panels](https://learn.microsoft.com/microsoftteams/devices/custom-background-panels)).

---

## Italiano

Skill per Claude (e script Python utilizzabili anche da soli) che genera sfondi personalizzati
con il brand del cliente per **Microsoft Teams Rooms on Android** (schermo di sala, secondo
schermo, console touch) e **Microsoft Teams panels** (pannello fuori porta).

Le servono il logo, i colori del tema (o il sito del cliente) e il nome della sala. Produce
sfondi che rispettano l'interfaccia Teams:

- lato sinistro scuro, così orologio, informazioni sulla sala e suggerimenti restano leggibili;
- cornici luminose dietro il blocco QR/orario e il calendario della sala;
- un anello aderente a ogni pulsante della console e un riquadro morbido sotto ogni etichetta;
- logo e nome della sala allineati al margine del 5%, fuori dalle zone riservate;
- peso dei file entro i limiti Microsoft in automatico (< 500 KB per Teams Rooms,
  100 KB – 2 MB per i pannelli) e versione 4K (3840×2160) opzionale.

### Profili dei dispositivi
Vedi la tabella nella sezione inglese. Un'immagine 16:9 su una console 16:10 viene tagliata al
centro e le evidenziazioni finiscono fuori posto: generare sempre nel formato del dispositivo.
Per un modello nuovo basta una foto della schermata home, da raddrizzare e misurare con
`check_overlay.py`.

### Uso come skill di Claude
Scaricare o clonare il repository e aggiungere la cartella come skill (contiene `SKILL.md`),
oppure creare il pacchetto con il comando `zip` indicato sopra. Poi chiedere a Claude, ad
esempio, *"Crea gli sfondi Teams Rooms per questo cliente"* allegando il logo. La skill ricava
i colori dal sito, ricontrolla i requisiti Microsoft aggiornati, genera le immagini e le
verifica sui template ufficiali o su una foto del dispositivo.

### Uso diretto degli script

```bash
python3 scripts/build_backgrounds.py examples/contoso.json --outdir out
```

Le chiavi del file di configurazione sono descritte nella tabella della sezione inglese e in
`assets/example_config.json`. Per la verifica usare `scripts/check_overlay.py` (modalità `psd`
con i template Microsoft, id download 106161, non inclusi; modalità `photo` con una foto del
dispositivo).

### Caricamento
- **Teams Rooms on Android** (licenza Teams Rooms Pro): Teams Pro Management Portal → Rooms →
  sala → Settings → Theme → custom wallpaper.
- **Teams panels** (licenza Teams Rooms Pro o Teams Shared Devices): Teams admin center →
  Teams devices → Panels → Configuration profiles → Device settings → Background.

I requisiti possono cambiare: controllare sempre la documentazione Microsoft aggiornata.

---

Not affiliated with or endorsed by Microsoft. Microsoft Teams is a trademark of Microsoft
Corporation. Licensed under the [MIT License](LICENSE).
