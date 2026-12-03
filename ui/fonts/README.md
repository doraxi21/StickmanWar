# Vendored fonts

| Font | Family | Subsets | License | Source |
|---|---|---|---|---|
| VT323 | `VT323` | `latin`, `latin-ext`, `vietnamese` | `VT323-OFL.txt` | https://fonts.google.com/specimen/VT323 |
| Tiny5 | `Tiny5` | `latin`, `latin-ext`, `vietnamese` | `Tiny5-OFL.txt` | https://fonts.google.com/specimen/Tiny5 |

Files were downloaded from Google Fonts `fonts.gstatic.com` on 2026-12-03 and are committed as local WOFF2 so the offline game does not depend on a CDN.

- Body and numeric HUD: VT323, minimum 16px.
- Heading: Tiny5, minimum 24px, use 32px for screen titles.
- Both fonts are under the SIL Open Font License; full license texts are stored beside the font files.

Use `ui/fonts.css` from the game and from `ui/font-spike.html`. Do not fetch fonts at runtime.
