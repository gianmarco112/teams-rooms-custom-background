---
name: teams-rooms-backgrounds
description: Crea sfondi personalizzati per Microsoft Teams Rooms on Android (schermo di sala, console touch) e Teams panels (pannello fuori porta) con colori, logo e nome sala del cliente, allineati alle zone dell'interfaccia e verificati su template Microsoft e foto.
---

# Sfondi Teams Rooms e Teams panels per un cliente

Produce sfondi che rispettano le zone dell'interfaccia Microsoft: lato sinistro scuro per
i testi bianchi, cornici luminose dietro i riquadri (QR/ora, calendario), anelli sui pulsanti
della console, riquadri morbidi sotto le etichette, logo e nome sala allineati al margine.

Script in `scripts/`, requisiti e geometrie in `references/requirements-and-layouts.md`
(leggerlo prima di iniziare), config di esempio in `assets/example_config.json`.

## 1. Raccogliere gli input
Chiedere solo ciò che manca:
- **Logo**: meglio SVG bianco; va bene anche PNG/SVG colorato (`"logo_make_white": true`).
- **Tema**: colori del brand o sito web del cliente (vedi passo 2).
- **Nome sala** (es. "Sala Riunioni"): compare in grande sullo schermo di sala. Sul pannello
  no, perché l'interfaccia lo mostra già.
- **Dispositivi**, uno o più fra: schermo principale (`for_main`), secondo schermo
  (`for_extended`), console 16:10 (`console_16x10`, es. Yealink) o 16:9 (`console_16x9`),
  pannello fuori porta 16:10 (`panel_16x10`). Se non si sa il rapporto della console,
  chiedere modello o foto: un 16:9 su schermo 16:10 viene tagliato e tutto si sposta.
- Schermo 4K? → `"make_4k": true` (genera anche 3840×2160).
- Lingua dell'interfaccia della console (cambia le righe delle etichette).

## 2. Ricavare i colori dal sito
Se è disponibile un browser, aprire la home ed eseguire `scripts/site_colors.js` con lo
strumento JavaScript. Usare le variabili globali del brand (es. `--e-global-color-*`) e i
colori più presenti; ignorare i default del tema (Elementor #6EC1E4/#61CE70/#54595F/#7A7A7A).
Se lo shell non raggiunge il sito, usare il browser e non insistere con curl.
Mappare così: `primary` = blu/colore principale, `mid` = variante scura,
`dark` = ancora più scuro (~50% di `mid`, per l'angolo in alto a sx),
`light`/`grey` = neutri del sito, `glow` = tinta chiara del primario.

## 3. Verificare i requisiti online
Rileggere le due pagine Microsoft indicate nel riferimento: limiti di peso, risoluzioni e
percorsi di caricamento possono cambiare. Segnalare all'utente le contraddizioni (es. 20 MB
contro 500 KB).

## 4. Generare
```bash
cp assets/example_config.json /lavoro/cliente.json   # modificare logo, colori, nome, dispositivi
python3 scripts/build_backgrounds.py /lavoro/cliente.json --outdir /lavoro/out
```
Lo script stampa file, risoluzione e peso. Rispetta già 500 KB (Rooms) e 100 KB–2 MB (panels).
Dipendenze: numpy, Pillow, rsvg-convert, font Inter (altrimenti usa DejaVu).

## 5. Verificare prima di consegnare (obbligatorio)
- **Template Microsoft** (se l'utente fornisce lo zip dei PSD):
  `python3 scripts/check_overlay.py psd "QR-16x9 FoR Template MTRA.psd" out/…-Right-FoR.jpg chk.jpg`
  (serve `pip install --break-system-packages psd-tools`). Controllare che nulla entri nelle
  zone rosse e che le cornici abbraccino QR/ora e calendario.
- **Foto del dispositivo** (la prova migliore): raddrizzare e sovrapporre
  `python3 scripts/check_overlay.py photo foto.jpg out/…-Console.jpg "x1,y1 x2,y2 x3,y3 x4,y4" chk.jpg --grid`
  con gli angoli dello schermo in senso orario da alto-sx. Per i pulsanti, ingrandire ogni
  pulsante e confrontare centro e raggio: l'anello deve coincidere con il bordo del disco.
- Guardare ogni immagine finale da sola.

Se un dispositivo ha una disposizione diversa, misurare sulla griglia della foto
raddrizzata e aggiungere o correggere il profilo in `PROFILES` dentro `build_backgrounds.py`.

## 6. Consegnare
Inviare i JPG con nomi chiari e, in breve: dove caricarli (Pro Management Portal → Theme
per Rooms; Teams admin center → Panels → Configuration profiles per i pannelli), licenze
richieste e l'invito a mandare una foto dopo il caricamento per ritoccare le posizioni.
