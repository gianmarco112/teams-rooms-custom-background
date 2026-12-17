---
name: teams-rooms-backgrounds
description: Crea sfondi per Microsoft Teams Rooms (schermo di sala, console) e Teams panels alla misura giusta, evitando le zone dell'interfaccia; logo, colori e nome sala del cliente.
---

# Sfondi Teams Rooms e Teams panels per un cliente

Obiettivo principale: **misure giuste e niente sovrapposizioni con gli elementi di sistema**
(orologio, info sala, QR, pulsanti, calendario, suggerimenti, aiuto). Ogni dispositivo ha il
suo formato; ogni profilo in `scripts/build_backgrounds.py` conosce risoluzione, margini,
zone di sistema e area libera per logo e testo, e lo script avvisa se qualcosa le invade o
se il contrasto con i testi bianchi di Teams è insufficiente.

Le **evidenziazioni** (cornici dietro QR/calendario, anelli sui pulsanti della console,
riquadri sotto le etichette) sono **opzionali e spente per impostazione predefinita**:
attivarle solo se il cliente le vuole.

Leggere prima `references/requirements-and-layouts.md` (requisiti Microsoft, zone, lezioni
apprese). Config di esempio: `assets/example_config.json`.

## 1. Raccogliere gli input
Chiedere solo ciò che manca:
- **Dispositivi**: schermo principale (`for_main`), secondo schermo (`for_extended`), console
  16:10 (`console_16x10`, es. Yealink) o 16:9 (`console_16x9`), pannello fuori porta 16:10
  (`panel_16x10`). Se il rapporto della console non è noto chiedere modello o foto: un 16:9
  su schermo 16:10 viene tagliato ai lati e tutto si sposta. Schermo 4K → `"make_4k": true`.
- **Logo**: meglio SVG bianco; un logo scuro si rende bianco con `"logo_make_white": true`.
- **Tema**: colori del brand o sito del cliente (passo 2), oppure un'immagine del cliente
  (`"background_image"`), che viene ritagliata al formato esatto e scurita a sinistra
  (`"darken_left"`, 0–1).
- **Nome sala**: in grande sullo schermo principale. Sul pannello no (lo mostra già Teams).
- **Evidenziazioni**: `"highlights": {"frames": …, "buttons": …, "labels": …}` (default tutte false).
  Con `labels` serve la lingua della console (`console_label_lines`).

## 2. Ricavare i colori dal sito
Con un browser, aprire la home ed eseguire `scripts/site_colors.js` nello strumento
JavaScript. Usare le variabili globali del brand e i colori più presenti; ignorare i default
del tema (Elementor #6EC1E4/#61CE70/#54595F/#7A7A7A). Se lo shell non raggiunge il sito,
usare il browser senza insistere con curl.
Mappatura: `primary` = colore principale, `mid` = variante scura, `dark` = ancora più scuro
(lato sinistro), `light`/`grey` = neutri, `glow` = tinta chiara del primario.

## 3. Verificare i requisiti online
Rileggere le due pagine Microsoft del riferimento (limiti di peso, risoluzioni, percorsi di
caricamento cambiano). Segnalare le contraddizioni (es. 20 MB contro 500 KB).

## 4. Generare
```bash
python3 scripts/build_backgrounds.py cliente.json --outdir out --guides
```
Per ogni file stampa risoluzione e peso (già entro 500 KB per Rooms, 100 KB–2 MB per i
pannelli) e le eventuali righe `ATTENZIONE` (sovrapposizioni, margini, contrasto): vanno
risolte prima di consegnare. Con `--guides` salva anche, per profilo:
- `*-guide.png`: livello trasparente con zone di sistema (rosso), margini (giallo) e area
  consigliata (verde), da usare come guida in qualsiasi programma grafico;
- `*-preview.jpg`: lo sfondo con le zone sovrapposte, da guardare e mostrare al cliente.

## 5. Verificare l'allineamento (obbligatorio)
- **Template Microsoft** (zip PSD, se fornito):
  `python3 scripts/check_overlay.py psd "QR-16x9 FoR Template MTRA.psd" out/…-Right-FoR.jpg chk.jpg`
  (richiede `pip install --break-system-packages psd-tools`).
- **Foto del dispositivo** (la prova migliore):
  `python3 scripts/check_overlay.py photo foto.jpg out/…-Console.jpg "x1,y1 x2,y2 x3,y3 x4,y4" chk.jpg --grid`
  con gli angoli dello schermo in senso orario da alto-sinistra. Con le evidenziazioni
  attive, ingrandire ogni pulsante: l'anello deve coincidere con il bordo del disco.
- Guardare ogni immagine finale da sola e le anteprime con le zone.

Dispositivo nuovo o disposizione diversa: raddrizzare una foto della schermata home con
`--grid`, misurare elementi e zone e aggiungere un profilo in `PROFILES`.

## 6. Consegnare
Inviare i JPG con nomi chiari (e le guide se servono a un grafico), con dove caricarli
(Teams Pro Management Portal → Rooms → Settings → Theme per Rooms; Teams admin center →
Panels → Configuration profiles per i pannelli), licenze richieste e l'invito a mandare una
foto dopo il caricamento per ritoccare le posizioni.
