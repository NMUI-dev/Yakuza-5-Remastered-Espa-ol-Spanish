# Yakuza 5 Remastered — Spanish translation (source)

## Para jugar / To play

**No descargues el código (botón verde «Code»): no trae la traducción lista.** Descarga el zip de la última versión en **[Releases](https://github.com/NMUI-dev/Yakuza-5-Remastered-Espa-ol-Spanish/releases/latest)** (`Yakuza.5.-.Traduccion.al.espanol.v1.0.3.zip`), descomprímelo en una carpeta, haz doble clic en **`INSTALAR o QUITAR.bat`** y escribe `1` (instalar). El instalador encuentra el juego de Steam solo y guarda una copia de los archivos originales para poder quitarla. Lee el `LEEME.txt` del zip.

*Do not download the source (green «Code» button): it does not contain the ready translation.* Get the zip from **[Releases](https://github.com/NMUI-dev/Yakuza-5-Remastered-Espa-ol-Spanish/releases/latest)**, unzip it into a folder, double-click **`INSTALAR o QUITAR.bat`** and type `1` (install). The installer finds the Steam game by itself and backs up the original files so it can be removed.

**¿Quieres corregir esta traducción, pasarla a otro idioma o traducir otro Yakuza?** Usa las **[herramientas y la guía paso a paso](https://github.com/NMUI-dev/Yakuza-5-Herramientas-de-traduccion)**, con todos los `.exe`: dónde guarda texto el juego, las trampas que encontramos y cómo sacar los términos oficiales en español latino de Kiwami, Kiwami 2, Kiwami 3 y Yakuza 0 Director's Cut.

**Para compilarla tú mismo:** guía paso a paso en español en **[COMPILAR.md](COMPILAR.md)**. **`PREPARAR TODO.bat`** descarga de una vez todo lo necesario (Python, ParTool, reARMP, texconv y las fuentes), comprobando cada archivo.

The rest of this page is the source code, for people who want to rebuild or check the mod.

Source code and translation data for the fan-made Spanish (Latin American neutral) translation of
*Yakuza 5 Remastered* (Steam, PC). Release v1.0.11.

**This repository contains no game files.** Everything here is our own scripts, the translated text and the
specifications used to redraw in-image text. To build the mod you need your own copy of the game from Steam.

## What the released mod contains

The release zip only replaces files inside the game's `main/data` folder: `.par` archives (SEGA's container format)
and a few `.bin` tables, rebuilt with the Spanish text, fixed font cells and redrawn textures. No executable is
modified and no `.exe`/`.dll` is shipped.

| Part | Built by | From |
|---|---|---|
| Dialogue `.msg`, subtitles, tables, menus, mails, scripts | `herramientas/aplicar.py` | `trabajo/lotes/lote_NNN_es.json` |
| System messages (`db.devil/en/msg.bin`, ARMP) | `herramientas/devil.py aplicar` | translation in `datos/devil.json` of the [translation tools](https://github.com/NMUI-dev/Yakuza-5-Herramientas-de-traduccion) |
| Font (`fontpar/font_hd_en.par`) | `herramientas/aplicar.py`, `letra_i.py` | game font + redrawn `¿ ¡ í Í` cells |
| Textures with text (`pausepar/*.par`, `2dpar/*.par`, ...) | `herramientas/imagenes_*.py`, `atlas_*.py`, `paginas_*.py`, `*_v101.py` | specs in `trabajo/imagenes/` |

The installer (`entrega/instalar.ps1`, started by `entrega/INSTALAR o QUITAR.bat`) is a plain PowerShell script: it
finds the game through Steam's `libraryfolders.vdf`, backs up the original files and copies the translated ones;
option 2 restores the backup. It downloads nothing and runs nothing else.

The translation tools and the step-by-step guide are in a [separate repository](https://github.com/NMUI-dev/Yakuza-5-Herramientas-de-traduccion), which includes ParTool and texconv.

## Repository layout

```
herramientas/                 our build scripts (Python 3 + a few bash scripts)
LECCIONES_PARA_TRADUCTORES.md lessons for other translators (Spanish)
trabajo/lotes/                the translation: lote_NNN.json (English) + lote_NNN_es.json (Spanish), indice.json
                              (where every text lives in the game files), GUIA_TRADUCCION.md, glosario_vivo.md
trabajo/habilidades_clases.json
trabajo/imagenes/*.json       texture specs: OCR boxes, translations, fonts, sizes (atlas_fuentes.json, cortos.json, ...)
trabajo/imagenes/atlas_hechos/   per-texture specs for menu atlases (box, English, Spanish, font, effect)
trabajo/imagenes/GUIA_ATLAS.md   how the texture kit works
trabajo/imagenes/revision_v101/  v1.0.1 review lists (which textures were redone and why)
trabajo/extra/textos.json     v1.0.2: speaker names / answer options, two-line subtitles and msg_replacer strings
trabajo/telop/                v1.0.2: OCR of the textures the v1.0.1 review did not cover, and their text blocks
entrega/                      installer, as shipped
terceros/reARMP/              reARMP (Ret-HZ, GPL-2.0), copied to herramientas/reARMP by PREPARAR TODO.bat
trabajo/datos/traducciones.json   all translations, used by herramientas/paginas_v101.py
```

## Requirements

- Windows 10/11, *Yakuza 5 Remastered* from Steam (English, current Steam build).
- Python 3.12 with: `pip install numpy pillow opencv-python rapidocr-onnxruntime simple-lama-inpainting`
  (OCR and LaMa are only needed to regenerate textures).
- Git Bash (for the `.sh` scripts).
- Third-party tools (not included, download them into these folders):
  - **ParTool** (ParManager by Kaplas80) — `herramientas/partool/ParTool.exe`
    <https://github.com/Kaplas80/ParManager/releases/download/v1.3.4/v1.3.4-windows-x64.zip>
    (SHA-256 of ParTool.exe: `b798027a243229c04741e491abb1f92ae4cc7a379c0cba31b81446f9be4e5b3f`)
  - **reARMP** (Ret-HZ, GPL-2.0) — `herramientas/reARMP/reARMP.py` <https://github.com/Ret-HZ/reARMP>
    (a copy with its LICENSE is in `terceros/reARMP/`)
  - **texconv** (Microsoft DirectXTex, MIT, for BC7 textures) — `herramientas/texconv/texconv.exe`
    <https://github.com/microsoft/DirectXTex/releases>
  - Fonts for redrawn textures (Google Fonts, OFL/Apache) — `herramientas/fuentes_img/`:
    Bangers, Caveat Brush, Fjalla One, Gochi Hand, Kalam Bold, Knewave, Lilita One, Marck Script, Nanum Brush Script,
    Oswald, Permanent Marker, Rock Salt, Rubik Dirt, Sedgwick Ave Display, Shojumaru, Yuji Syuku
    (<https://fonts.google.com>). Some specs also use standard Windows fonts from `C:\Windows\Fonts` (e.g. Georgia).

## How to build

Clone the repository to `C:\Mods\yakuza5` (several scripts have that working folder hard-coded) and run everything
from there in Git Bash. The game's `main/data` folder is read from the environment variable `Y5_JUEGO`
(e.g. `export Y5_JUEGO="C:/Program Files (x86)/Steam/steamapps/common/Yakuza 5/main/data"`). The game must be the **original** (uninstall the translation first:
`aplicar.py` refuses to run if it finds it installed).

### 1. Unpack the original files

Unpack every archive listed in `ARCHIVOS` at the top of `herramientas/aplicar.py` into `trabajo/extraido/<name>`
(e.g. `wdr_par_en/wdr.par` → `trabajo/extraido/wdr_par_en_wdr`), plus the loose folders `scenario_en` and
`minigame_en`, and `fontpar/font_hd_en.par` → `trabajo/extraido/font_font_hd_en`:

```bash
J="/d/SteamLibrary/steamapps/common/Yakuza 5/main/data"
herramientas/partool/ParTool.exe extract "$(cygpath -w "$J/wdr_par_en/wdr.par")" "$(cygpath -w trabajo/extraido/wdr_par_en_wdr)" < /dev/null
# ... same for each entry of ARCHIVOS
python herramientas/extraer.py      # -> trabajo/textos_en.jsonl + trabajo/unicos_en.json (all English text with its location)
python herramientas/devil.py extraer
```

(`extraer.py`, `preparar_lotes.py` and `traductor_gemini.py` are how the English text was extracted, split into the
batches in `trabajo/lotes` and translated; the batches are already in the repo. `validar_lote.py` checks each batch:
tags, line breaks, length limits, characters the font can draw.)

### 2. Textures

```bash
# v1.0 textures -> trabajo/imagenes/es
python herramientas/atlas_probar.py aplicar        # menu atlases from trabajo/imagenes/atlas_hechos/*.json
python herramientas/imagenes_es.py                 # "page" textures (rules, chapters, items) from the OCR specs
python herramientas/paginas_es.py
python herramientas/acciones_es.py; python herramientas/habilidades_es.py; python herramientas/firstload_es.py
python herramientas/takara_es.py; python herramientas/textos_menu_es.py
# v1.0.1 fixes -> trabajo/imagenes/es_v101
bash herramientas/regenerar_v101.sh
python herramientas/mgs_v101.py; python herramientas/bacara_v101.py
```

Each spec lists the English text box, the Spanish text, font, size and effect. The scripts erase the English text
(transparent pixels, or LaMa inpainting on opaque backgrounds), draw the Spanish text copying the original height,
colour, gradient, outline and glow, and save the DDS with the original header and mipmaps (`v101_bloques.py` keeps the
original DXT blocks outside the edited boxes). Details: `trabajo/imagenes/GUIA_ATLAS.md`.

### 3. Text, font and packing

```bash
python herramientas/aplicar.py          # text + font + textures -> trabajo/salida/data (empties trabajo/salida first)
python herramientas/devil.py aplicar    # system messages (must run after aplicar.py)
python herramientas/armar_v101.py       # merges v1.0 + v1.0.1 textures, rebuilds the .par files -> entrega_v101/archivos/data
python herramientas/verificar_v101.py   # unpacks the result again and compares every texture/table
```

`aplicar.py` writes each Spanish text in place (dialogue `.msg` records are rebuilt with new lengths and offsets;
fixed-size slots never overflow — if a line does not fit it uses the short version from `cortas.json`) and repacks the
`.par` archives with `ParTool add`. The folder `entrega_v101/archivos/data` plus the files in `entrega/` is the
released mod.

### 4. v1.0.2 (on top of v1.0.1)

```bash
python herramientas/barrido.py extraer <game data> trabajo/barrido_3110   # unpack the installed v1.0.1 (read only)
python herramientas/barrido.py buscar trabajo/barrido_3110; python herramientas/barrido_msg.py trabajo/barrido_3110/x
python herramientas/extraer_extra.py      # names/options, 2-line subtitles, msg_replacer -> trabajo/extra/textos.json + lots 326-367
python -u herramientas/ocr_sin_revisar.py; python herramientas/imagenes_extra.py   # textures left in English -> lots 368-369
python herramientas/extraer_extra2.py     # final sweep: quiz questions, options, multi-line db.devil strings -> lot 370
python herramientas/aplicar_extra.py entrega_v101/archivos/data trabajo/salida_v102/data   # the new text
python herramientas/telops_es.py; python herramientas/karaoke_letras_es.py          # scene captions, karaoke lyrics
python herramientas/imagenes_extra_es.py; python herramientas/capitulos_v102.py      # darts, chapter subtitles
python herramientas/armar_v102.py         # packs the textures -> trabajo/salida_v102/data
python herramientas/comparar_original.py # vs the ORIGINAL game: same files in every .par, same texture sizes,
                                         # same .msg name tables and subtitle rows (0 failures in 35 files)
```

The v1.0.2 mod is `entrega_v101/archivos/data` with `trabajo/salida_v102/data` copied over it, plus `entrega/`.
`aplicar_extra.py` only redirects a `msg_replacer.bin` pointer when the text changes and the slot is part of a pointer
table (one header value happened to equal the offset of the string «Po»; changing it crashed the game at startup).
Exact English matches are used first; the fuzzy match (tags and spaces ignored) no longer adds colour tags or
spaces the original line does not have. The [translation tools](https://github.com/NMUI-dev/Yakuza-5-Herramientas-de-traduccion) now extract
and apply these texts too (`datos/textos_extra.json`); with no edits they reproduce the release text exactly
(`herramientas/comparar_textos.py`: 0 differences in 187,523 texts).

### 5. v1.0.3: official Latin American Spanish terms

```bash
python herramientas/glosario_saga.py kiwami2 | kiwami | kiwami3 | yakuza0   # read-only: EN <-> official LATAM pairs
python herramientas/terminos_v103.py     # texts we left in English that the series translates -> trabajo/saga/cambios_v103.json
python herramientas/aplicar_v103.py      # applies the chosen ones to the lots (31 texts)
```

The game files since v1.0.3 are built with the [translation tools](https://github.com/NMUI-dev/Yakuza-5-Herramientas-de-traduccion) themselves (
`herramienta_traduccion.py extraer` + `aplicar --a-archivos`) from the original English files; then
`comparar_original.py <data>` (0 failures in 35 files). Heat, DEALER and HOME RUN stay as the user decided.

### 13. v1.0.11: gender by who really speaks

Reports from Facebook and Steam. Each line of a .msg stores who says it (function type 2 / sub 7, bytes 8-9 = index
in the name table), so every Spanish word that changes with gender ("estoy seguro/segura") was checked against the
speaker or listener (3D model of the scene, F_/M_ line animation, Japanese, the user's glossary with photos).
219 fixes: 13 in cutscenes, 131 in conversations, 5 speaker names per scene, 16 cutscene subtitles split in two lines,
2 images (Watase), 52 lines made gender-neutral for characters the game never sexes (user rule), plus the one
subtitle the game cut at 128 bytes. Data and notes: trabajo/revision_v1011; tools: herramientas/genero_dialogos.py,
aplicar_arreglos_csv.py, neutras_pendientes.py, comprobar_v111.py.

### 12. v1.0.10: menus checked in game

Menu texts measured in pixels with the game font and checked in the game: in Items, the "Gun" label image ("Pistola")
was covered by the Blade number, now "Bala" in all 7 copies of the texture (herramientas/imagenes_v110.py); the ability
category "Entrenamiento/Revelaciones" overflowed its box, now "Entreno/Revelaciones".

### 11. v1.0.9: punctuation outside quotes

151 texts: the closing period or comma now goes outside the quotation marks, as the RAE asks. Final round of
questions to the free AIs: nothing else to fix. Data: trabajo/revision_v109/correcciones.json; tools: separate
repository (programas/revision_v109).

### 10. v1.0.8: reading speed, one term one translation, variable order

166 texts: 26 cutscene subtitles that asked for more than 20 characters per second (and 1.25 times the English) were
shortened; "health" is always "salud" (as in the official saga translations) and "hostess club" always "club de
anfitrionas"; the fishing message in string_tbl.bin had %s and %d swapped compared with the English format string (it could
print garbage or crash when catching a fish); 10 false friends (eventualmente, asumir, simpatía), a character profile
missing a sentence and 11 more line breaks by meaning. Data: trabajo/revision_v108/correcciones.json;
tools: separate repository (programas/revision_v108).

### 9. v1.0.7: professional rules and "never censor"

Rules from the user: never censor ("keep the essence of the work": swearing keeps the strength of the original), ask the
free AIs one after another what is still missing, and follow the real rules of professional translators (Netflix Latin
American Spanish, Microsoft's neutral Spanish guide, RAE). 2,010 texts fixed: lines broken in the wrong place ("de la /
Familia", 1,015; only a word moved, never longer), missing or unpaired ¿? ¡! (666), softened swearing raised back to the
original's strength (113), meaning (64: lost halves of sentences, a wrong name, 7 shifted lines in the achievements e-mail
and 13 e-mail endings that the tool kept in English), grammar (60: le/les, quiénes, item gender and number), Spain-only or
single-country words (36), "Haha/Hehe" laughs (36), typos (16) and tú/usted (4). Data:
trabajo/revision_v107/correcciones.json; tools: separate repository (programas/revision_v107).

### 8. v1.0.6: scene-by-scene review

Rule from the user: understand the whole conversation before translating or touching a single line. Programs scanned the
whole game (106,814 lines in 3,311 scenes) and every flagged case was read with its scene: 1,153 texts fixed — formal/informal
"you" (tú/usted) switching inside one conversation (219), meaning errors such as missing halves of sentences, lost
negations or wrong numbers (99), item/technique/dish names that differed between menus and dialogue (295), proper names
unified (83: Morning Glory, Empresas Ousaka, Pequeña Asia, Tienda M, "viejo Kaz"...), Spain-only expressions changed to
Latin American Spanish (22), broken ¿? ¡! punctuation (388), gender (17) and typos (30). Data:
trabajo/revision_v106/correcciones.json; tools: separate repository (programas/revision_v106).

### 7. v1.0.5: review after a Steam comment

589 texts fixed: wrong grammatical gender (24), English left inside Spanish lines (132), typos and non-words (227), "Uncle Kaz" written as "Soberano Kaz"/"Kaz-nee" (112) and a block of 94 hostess-date lines shifted by one row. 7 images with English leftovers redrawn. Data: trabajo/revision_v105/correcciones.json; tools: separate repository Yakuza-5-Herramientas-de-traduccion (programas/revision_v105).

### 6. v1.0.4: last short sentences

`trabajo/lotes/lote_371*` translates «I'm...» and «I...» (6 texts). The tool accepts them through `CORTAS_SI`.

## Testing

We tested in a separate copy of the game so the Steam install was never modified until the end, then installed with
the installer on the Steam copy and played. That test setup is not part of this repository.

## Credits and licenses

- Our scripts, installer and translation data: MIT (see `LICENSE`). The game, its text and its assets belong to SEGA;
  this is an unofficial fan translation and is not affiliated with SEGA.
- ParTool / ParManager — Kaplas80 (see its repository for the license). reARMP — Ret-HZ (GPL-2.0). texconv —
  Microsoft (MIT). Fonts — their authors (SIL OFL / Apache 2.0).
- Translation made with AI assistance (Claude by Anthropic, Google Gemini and free OpenRouter models) and reviewed.
