# ADLA Studio website

Static site (no build, no dependencies) for GitHub Pages. Dark "spatial glass" design: translucent layers, depth, soft shadows, **no borders or outlines anywhere**.

## Edit
- Copy: `index.html`. Styling: `css/style.css`. Behaviour: `js/main.js`.
- **Rename the game:** change `GAME_NAME` in `js/main.js`, then update the `<title>`, `description` and `og:` tags in `index.html` and the `alt` text of the hero image.
- **Hero image:** replace `assets/vera-hero.jpg` (16:9, ~1600px wide) and `assets/og.jpg` (1200x630). The same image is also used as the blurred backdrop.

## Contact form (keeps the email private)
The form posts to [Web3Forms](https://web3forms.com), which forwards messages to your inbox. The page only contains an access key, never the email address.
1. Enter your email at web3forms.com to get an access key.
2. In `index.html`, replace `YOUR_ACCESS_KEY` in the hidden `access_key` input.
Until then the form shows "isn't switched on yet".

## Run locally
`python3 -m http.server 8000` then open http://localhost:8000

## Deploy
GitHub Pages from the `main` branch, root folder.
