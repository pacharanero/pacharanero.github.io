# Presentation redirects

Keeps old `pacharanero.github.io` deck URLs working as decks move to [slides.marcusbaw.com](https://slides.marcusbaw.com/). Never set a custom domain on this user site: that would affect other project Pages sites on this account.

`redirects.json` contains the aliases for decks ready for cutover, taken from the [deck inventory](https://github.com/pacharanero/presentations/blob/live/spec/deck-inventory.md). To regenerate it for named decks, run `s/build --inventory ../presentations/spec/deck-inventory.md 2015-opensourceistheonlyway` (include all decks ready for cutover). Run `s/build` and `reuse lint` before committing. GitHub Actions publishes `_site/` from `live`.

The generated `404.html` redirects known deeper paths in a browser with JavaScript. GitHub Pages still sends an HTTP 404 for those requests, so embedded images and clients that do not run JavaScript must use the new URL directly.

Report broken redirects in [the presentations repository](https://github.com/pacharanero/presentations/issues). Licensed CC BY-SA 4.0, copyright Marcus Baw.
