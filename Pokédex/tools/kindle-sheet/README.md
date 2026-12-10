# Kindle Pokédex sheet renderer

This draws the expanded Pokédex sheets in `kindle-pw`, `kindle-oasis-pw12` and `kindle-pw2`.
It builds each sheet as an HTML page, draws it in headless Chromium through Playwright, and saves
an 8-bit greyscale PNG.

The Kanto sheets were drawn by an earlier script that was never kept. This one was rebuilt from them
and checked by drawing all 151 again: the layout, panels, badges, stat bars and sprites line up to
the pixel. Text edges differ slightly, because the originals were drawn by a different text engine.
The Johto sheets (#152 to #251) are drawn with this one.

## Setup

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
```

The two fonts are not in this folder. Both are under the SIL Open Font License; get the regular
weight of each as WOFF2 and put it here:

- `fonts/press_start_2p/400.woff2`: [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P)
- `fonts/vt323/400.woff2`: [VT323](https://fonts.google.com/specimen/VT323)

## Use

```sh
.venv/bin/python gen/sheet.py --gen 2 --ids 152-251 --size kindle-pw --out out/kindle-pw
```

- `--gen`: 1 for Kanto, 2 for Johto. It sets the type chart, the types, the dex text, the learnset
  and where evolution chains stop.
- `--ids`: a range such as `152-251`, or a list such as `152,208,251`.
- `--size`: `kindle-pw` (1236×1648), `kindle-oasis-pw12` (1264×1680) or `kindle-pw2` (758×1024).
  The other two sizes are the `kindle-pw` layout drawn again at that scale and centred, not a
  resized picture, so the sprites keep hard edges.
- `--report`: optional, a JSON file noting any text that was cut short or wrapped on each sheet.

Data comes from [PokéAPI](https://pokeapi.co) and its sprites repository. Every answer is kept in
`cache/`, so a second run makes no requests, and the first run waits a quarter of a second between
requests.

## Files

- `gen/sheet.py`: the command, the page template and the check for text that does not fit.
- `gen/data.py`: the rules for each generation: types, type chart, evolution chains, learnset.
- `gen/fetch.py`: cached fetches from PokéAPI and the sprites repository.
- `gen/render.py`: draws a page in Chromium and saves it as greyscale.
- `gen/scale.py`: the scale and offset for the two other sizes.
