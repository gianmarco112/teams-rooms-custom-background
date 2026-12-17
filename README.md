# 🖼️ Teams Rooms Custom Backgrounds: a Claude Skill

**[English](#english) · [Italiano](#italiano)**

> **This repository is an [Agent Skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) for Claude.**
> Install it in Claude, give it a logo, a theme and a room name, and Claude designs, generates
> and checks branded backgrounds for Microsoft Teams Rooms and Teams panels for you.
> The Python scripts inside the skill also work on their own.

![Front-of-room example](examples/front-of-room.jpg)

---

## English

### What the skill does
When you ask Claude something like *"Create Teams Rooms backgrounds for this customer"* and
attach the logo, the skill guides Claude through the whole job:

1. collects the inputs (logo, colours or website, room name, which devices);
2. pulls the brand colours from the customer's website;
3. re-checks Microsoft's current requirements online;
4. generates the backgrounds with `scripts/build_backgrounds.py`;
5. verifies alignment against Microsoft's official PSD templates or a photo of the device;
6. delivers the files with upload instructions.

The backgrounds respect the Teams UI layout:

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

### Install the skill

The skill is the [`teams-rooms-backgrounds/`](teams-rooms-backgrounds) folder (it contains
`SKILL.md`). The rest of the repository (README, examples) is not part of the skill.

**Claude app (claude.ai, desktop, mobile)**: custom skills need a paid plan.
1. Download `teams-rooms-backgrounds.zip` from the
   [latest release](https://github.com/gianmarco112/teams-rooms-custom-background/releases/latest),
   or build it yourself:
   ```bash
   git clone https://github.com/gianmarco112/teams-rooms-custom-background.git
   cd teams-rooms-custom-background
   zip -r teams-rooms-backgrounds.zip teams-rooms-backgrounds
   ```
   The ZIP must contain the `teams-rooms-backgrounds/` folder at its top level.
2. In Claude go to **Customize → Skills**, click **+**, and upload the ZIP.

**Claude Code**
```bash
git clone https://github.com/gianmarco112/teams-rooms-custom-background.git
cp -r teams-rooms-custom-background/teams-rooms-backgrounds ~/.claude/skills/
```
(or into `.claude/skills/` of a project).

**Claude API**: upload the folder through the Skills API (`/v1/skills`) and enable code execution.

### Use it
Just ask, for example:

- *"Create Teams Rooms backgrounds for Contoso, here's the logo, the website is contoso.com,
  the room is called 'Aula Formazione Nord'. They have a 4K screen, a 16:10 Yealink console
  and a door panel."*
- *"Here's a photo of the console with the new background, the rings are off, fix them."*

### Device profiles

| Profile | Size | Layout source |
|---|---|---|
| `for_main` | 1920×1080 (+4K) | Microsoft QR-16x9 FoR template |
| `for_extended` | 1920×1080 (+4K) | Microsoft dual FoR template |
| `console_16x10` | 1920×1200 | measured on a Yealink 16:10 console |
| `console_16x9` | 1920×1080 | Microsoft 16:9 touch console diagram |
| `panel_16x10` | 1920×1200 | measured on a Yealink 16:10 room panel |

A 16:9 image on a 16:10 console gets centre-cropped and every highlight ends up in the wrong
place, so the skill always generates in the device's own aspect ratio. New devices can be
added from a photo of their home screen (the skill explains how).

### Use the scripts without Claude
Requirements: Python 3, `numpy`, `Pillow`, `opencv-python` (checks only), `rsvg-convert`
for SVG logos, optionally `psd-tools` for template checks. Inter font if installed,
DejaVu otherwise.

```bash
python3 teams-rooms-backgrounds/scripts/build_backgrounds.py examples/contoso.json --outdir out
```

| Config key | Meaning |
|---|---|
| `file_prefix` | output file name prefix |
| `room_name` | shown large on the main display, spaced on the extended display |
| `logo` | SVG or PNG; `logo_make_white: true` recolours a dark logo to white |
| `colors` | `dark`, `mid`, `primary`, `light`, `grey`, `glow` (hex) |
| `devices` | list of profiles to generate |
| `make_4k` | also export 3840×2160 for front-of-room displays |
| `label_pills`, `console_label_lines` | label plates and how many lines each label uses (depends on language) |

Alignment checks:
```bash
# against Microsoft's template (download id 106161; PSD files are not included here)
python3 teams-rooms-backgrounds/scripts/check_overlay.py psd "QR-16x9 FoR Template MTRA.psd" out/Contoso-Right-FoR.jpg check.jpg
# against a photo of the real device: screen corners clockwise from top-left
python3 teams-rooms-backgrounds/scripts/check_overlay.py photo photo.jpg out/Contoso-Console.jpg "598,60 2145,68 2132,1027 608,1030" check.jpg --grid
```

### Uploading the backgrounds
- **Teams Rooms on Android** (Teams Rooms Pro licence): Teams Pro Management Portal → Rooms →
  room → Settings → Theme → custom wallpaper.
- **Teams panels** (Teams Rooms Pro or Teams Shared Devices licence): Teams admin center →
  Teams devices → Panels → Configuration profiles → Device settings → Background.

Microsoft's requirements change over time: see
[Teams Rooms on Android](https://learn.microsoft.com/microsoftteams/rooms/custom-backgrounds-android)
and [Teams panels](https://learn.microsoft.com/microsoftteams/devices/custom-background-panels).

---

## Italiano

> **Questo repository è una skill per Claude.** Si installa in Claude e, dandogli logo, tema
> e nome della sala, Claude progetta, genera e verifica gli sfondi brandizzati per Microsoft
> Teams Rooms e Teams panels. Gli script Python contenuti nella skill funzionano anche da soli.

### Cosa fa la skill
Chiedendo a Claude, ad esempio, *"Crea gli sfondi Teams Rooms per questo cliente"* e
allegando il logo, la skill guida Claude in tutto il lavoro:

1. raccoglie i dati (logo, colori o sito web, nome della sala, dispositivi);
2. ricava i colori del brand dal sito del cliente;
3. ricontrolla online i requisiti Microsoft aggiornati;
4. genera gli sfondi con `scripts/build_backgrounds.py`;
5. verifica l'allineamento sui template PSD ufficiali Microsoft o su una foto del dispositivo;
6. consegna i file con le istruzioni di caricamento.

Gli sfondi hanno il lato sinistro scuro per i testi bianchi, cornici luminose dietro QR/orario
e calendario, un anello su ogni pulsante della console con un riquadro sotto l'etichetta, logo
e nome sala allineati al margine del 5%, peso entro i limiti Microsoft e versione 4K opzionale.

### Installare la skill
La skill è la cartella [`teams-rooms-backgrounds/`](teams-rooms-backgrounds), che contiene
`SKILL.md`. Il resto del repository (README, esempi) non fa parte della skill.

- **App Claude (claude.ai, desktop, mobile)**: le skill personalizzate richiedono un piano a
  pagamento. Scaricare `teams-rooms-backgrounds.zip` dall'[ultima release](https://github.com/gianmarco112/teams-rooms-custom-background/releases/latest)
  (o crearlo con il comando `zip` qui sopra: lo zip deve contenere la cartella
  `teams-rooms-backgrounds/` al primo livello), poi in Claude **Personalizza → Skill → +** e
  caricare lo zip.
- **Claude Code**: copiare la cartella `teams-rooms-backgrounds` in `~/.claude/skills/`
  (o in `.claude/skills/` di un progetto).
- **API Claude**: caricare la cartella tramite la Skills API (`/v1/skills`) con l'esecuzione
  del codice attiva.

### Usarla
Basta chiedere, ad esempio: *"Crea gli sfondi Teams Rooms per Contoso, ecco il logo, il sito è
contoso.com, la sala si chiama 'Aula Formazione Nord'. Hanno uno schermo 4K, una console
Yealink 16:10 e un pannello fuori porta."* Dopo il caricamento si può mandare una foto del
dispositivo e chiedere di correggere le posizioni.

Profili dei dispositivi, uso degli script senza Claude, verifiche e percorsi di caricamento
sono descritti nella sezione inglese.

---

Not affiliated with or endorsed by Microsoft or Anthropic. Microsoft Teams is a trademark of
Microsoft Corporation; Claude is a trademark of Anthropic. Licensed under the [MIT License](LICENSE).
