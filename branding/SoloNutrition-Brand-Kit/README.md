# SoloNutrition Brand Kit — v2.0 (October 2026)

**Eating well, just for you.** Warm, practical nutrition guidance for people living independently after 75.

Derived from the SoloNutrition brand guide (colour, type, voice, audience) and the live site at <https://nutrition.here.now/> (logos, header, footer, layout). Open **`09-guidelines/brand-guidelines.html`** for the visual overview (PDF alongside).

## Folder map

```
SoloNutrition-Brand-Kit/
├── 00-reference/         Source material: brand-guide screenshots + live-site capture (2026-10-05)
├── 01-logos/
│   ├── master/           Hi-res master mark (1254px) + the 512px file as deployed on the site
│   ├── mark/             Main logo (mark only): transparent + parchment PNGs, 64–1024px
│   ├── header/           Header lockup SVG + PNG @1x/@2x (396px desktop, 331px mobile)
│   ├── footer/           Footer lockup SVG + PNG (378px), light + approved dark logo
│   ├── lockups/          Light / transparent / dark lockups — SVG + 280/560/1120px PNG
│   │                     (+ the original 1.3 MB as-deployed SVG for reference)
│   ├── favicon/          favicon.ico, favicon.svg, 16–64px, apple-touch 180, android 192/512
│   └── social/           Circle avatars (88–800px), Open Graph share image 1200×630
├── 02-colour/            colour-system.md (+ WCAG contrast table), palette.json, .gpl, swatches.svg
├── 03-typography/        typography.md, type-scale.css, type-specimen.html (system fonts — no font files)
├── 04-voice-and-tone/    voice-and-tone.md, key-copy-lines.txt
├── 05-audience/          audience-and-content-strategy.md (persona, pillars, unique mechanism)
├── 06-tokens/            tokens.css, tokens.json (W3C), tailwind.theme.js
├── 07-components/        header.html, footer.html, header-footer.css, buttons.css, html-head-snippet.html
├── 08-imagery/           On-brand photography from the live site
└── 09-guidelines/        brand-guidelines.html + SoloNutrition-Brand-Guidelines.pdf
```

## At a glance

| | |
|---|---|
| Colours | Midnight oak `#2C1A0A` · Dark walnut `#5C3418` · Chestnut `#8B4E22` · **Terracotta `#B8652A`** (primary) · Warm amber `#D4843C` · Honey `#E8A85A` · Warm cream `#F5D4A0` · Parchment `#FAF0E0` · Sienna `#96583A` · **Sage `#4A8A60`** (primary) |
| Font | `-apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif` |
| Type scale | Display 32/800 · H1 22/700 · H2 17/700 · Body 14/400 · Label 10/700 caps · Nutrition 12/600 Sage |
| Backgrounds | Parchment (default) · Warm cream · Dark walnut · Midnight oak and White where sensible — White for contained cards/forms only, never large areas |
| Logos | Light lockup (Parchment/White backgrounds) · approved dark logo (Midnight oak/Dark walnut) — see `01-logos/logo-usage.md` |
| Primary colours | Terracotta + Sage (Sage approved for hero headlines, Oct 2026) |
| Wordmark | **Solo** (Terracotta) **Nutrition** (Sage), 800 weight |
| Tagline | "Eating well, just for you." |
| Positioning | "Eating well for one is not a compromise — it's a skill." |
| Persona | Margaret, 78 — lives alone, wants simple, inexpensive, convenient food |
| Content test | "Would a 78-year-old cooking alone actually find this useful?" |

## Notes from the live-site review
- The site uses the concentric "plate" mark and two-tone wordmark; the older house/apple logo (`logo.png` in the previous kit) and the earlier geometric terracotta tile are **superseded** and not included.
- The deployed lockup SVGs embed a 1254px PNG (≈1.3 MB each). The kit's SVGs embed a 256px version (~40 KB) at identical display quality — a drop-in replacement.
- The deployed lockup shows a faint square behind the mark (the PNG's off-parchment background, `#FDF3E2`). Kit lockups use a transparent mark, so this disappears.
- Label (10px Terracotta) and Nutrition (12px Sage) text fall below WCAG AA 4.5:1 on Parchment — see `02-colour/colour-system.md`.
