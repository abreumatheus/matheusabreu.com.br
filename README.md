# matheusabreu.com.br

My personal site: a memory card with my projects and links on it. Plain HTML, CSS and a little JavaScript, with nothing to build. Vercel serves the `public` folder.

To see it on your computer:

```bash
python3 -m http.server -d public
```

To add a project:

1. In `public/index.html`, turn an empty slot into a save, and add an `article` with the same name.
2. Draw its icon in `tools/icons.py` (three frames of 16x16) and run it.

`tests/check.mjs` checks the page in Chrome, WebKit and Firefox. It needs [Playwright](https://playwright.dev).

The letters are from [font8x8](https://github.com/dhepper/font8x8) by Daniel Hepper.
