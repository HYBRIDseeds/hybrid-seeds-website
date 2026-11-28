# Fotos y Palabras · Ultimate

Fluent-Forever-style Spanish app: pronunciation first, then verb tenses, then ~1,000 picture words
(Briston 600 + Fluent Forever 625, merged and de-duplicated), with Anki-style spaced repetition.

## Use it
* **Folder / website version:** `app/index.html` plus `app/media/`. Open `index.html` in a browser, or upload the
  whole `app/` folder to any static host (GitHub Pages, Netlify…). `FotosYPalabras-app.zip` is the same folder zipped.
* **Single file:** `Fotos-y-Palabras-ULTIMATE.html`. Everything (photos + audio) is embedded; works offline as one file.
* Progress is saved in the browser (localStorage) with real dates. Use **Progreso → Copia de seguridad** to
  download/import a backup (also how you move progress between the file version, the hosted version and devices).

## Daily flow
Picture only → say the word out loud → **Mostrar** → word with article (blue = masculine, pink/red = feminine),
the word plays, then one of its 3 example sentences (a different one from last time) → grade Otra vez / Difícil / Bien / Fácil.
Keyboard: space = show, 1-4 = grade, r = replay.

## Adding more Briston cards (or fixing one)
1. Add lines to `data/briston_c.txt` (or a new `data/briston_d.txt`):
   * nouns: `number|el/la word|m or f|n|english gloss|photo search query|example sentence`
   * other: `number|word|v/a/p/x|english gloss|photo search query|example sentence`
2. Add 2 more sentences per card in `data/sentences/sNN.txt`: `b<number>|sentence 2|sentence 3`
3. Rebuild (from `src/`, using the venv):
   ```
   ../venv/bin/python words.py          # merge lists, order the learning path
   ../venv/bin/python fetch_images.py   # photo candidates (resumable; only new cards are fetched)
   ../venv/bin/python rank.py           # CLIP picks the best photo per card
   ../venv/bin/python make_audio.py     # neural TTS for new words/sentences (resumable)
   ../venv/bin/python build.py && ../venv/bin/python build.py --single
   python3 test_ultimate.py             # triple-check
   ```
   Card order inside each topic follows the Briston numbers, so new cards slot into place.

## Swapping a photo
`app/image_sources.csv` lists every card's photo, source page, author and license.
To change one, add a line to `data/image_overrides.txt` and rebuild:
* `b17|3` — use candidate #3 (see `work/cands/b17.json`, images in `work/img/b17_3.jpg`)
* `b17|https://upload.wikimedia.org/…jpg|CC BY-SA 4.0|Author|https://commons.wikimedia.org/wiki/File:…|title`
* `b17|emoji` — use the icon instead of a photo

## Credits
See `app/LICENSES.txt` (per-photo attribution). Photos: Wikimedia Commons / Openverse (CC0, public domain, CC BY,
CC BY-SA). Icons: OpenMoji (CC BY-SA 4.0). Audio: Microsoft Edge neural voices via edge-tts.
No images from the Briston cards were used.
