# ADLA Studio website

Static site (no build, no dependencies) for GitHub Pages. White page, soft Vera palette (Ice, PeachLight, Lilac, Mint, Orange for the one button), Jost upright type, low-poly art from the game.

**Rule: one flat background colour, solid fills only.** No gradients, shadows, glows, fades on buttons, borders or hairlines. (The only outline is the keyboard focus ring.) Render sky and rock colours are single flat colours too.

## Edit
- Copy: `index.html`. Styling: `css/style.css`. Behaviour: `js/main.js`.
- **Rename the game:** change `GAME_NAME` in `js/main.js`, then the `<title>`, `description` and `og:` tags and the Vera card `alt` text in `index.html`.
- Fonts: Jost 400/500 (SIL OFL, see `assets/fonts/LICENSE-Jost-OFL.txt`), self-hosted.
- Palette tokens are at the top of `css/style.css` (from `adla_environments/City/palette.json`).

## Art (`assets/art/`)
| File | What | How it was made |
| --- | --- | --- |
| `island.webp`, `frags.webp` | hero island (City cut into a floating island) and its floating rocks, same canvas so they parallax separately | `tools/render/island.py` |
| `vera.webp`, `taro.webp` | the two characters, posed, transparent, tight to the silhouette | `tools/render/characters.py` + `pose.py` (Vera from `adla/tools/blender/vera_hood_work.blend`, Taro from `City.blend`) |
| `city-wide.webp` | wide dusk view of the City | `tools/render/city_wide.py` |
| `../og.jpg` | share image, screenshot of the hero at 1200x630 | browser screenshot |

Re-render after the art changes (needs Blender 4.2+ on macOS path below; the scripts never save the source file):
```
B=/Applications/Blender.app/Contents/MacOS/blender
CITY=~/Documents/Github/adla_environments/City/City.blend
for s in island city_wide; do $B -b $CITY --python tools/render/$s.py -- assets/art 1.0; done
$B -b $CITY --python tools/render/characters.py -- assets/art 1.0 taro
$B -b ~/Documents/Github/adla/tools/blender/vera_hood_work.blend --python tools/render/characters.py -- assets/art 1.0 vera
```

## Contact form (keeps the email private)
The form posts to [Web3Forms](https://web3forms.com), which forwards messages to your inbox. The page only contains an access key, never the email address.
1. Enter your email at web3forms.com to get an access key.
2. In `index.html`, replace `YOUR_ACCESS_KEY` in the hidden `access_key` input.
Until then the form shows "isn't switched on yet".

## Run locally
`python3 -m http.server 8000` then open http://localhost:8000

## Deploy
GitHub Pages from the `main` branch, root folder.
