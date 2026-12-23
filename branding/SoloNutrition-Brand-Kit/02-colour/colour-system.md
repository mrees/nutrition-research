# Colour system

All ten colours are defined below. **Do not introduce new colours without explicit approval.**

| Colour | Hex | RGB | Use |
|---|---|---|---|
| Midnight oak | `#2C1A0A` | 44, 26, 10 | Headlines, navigation, wordmark on light backgrounds |
| Dark walnut | `#5C3418` | 92, 52, 24 | Dark surfaces, secondary backgrounds |
| Chestnut | `#8B4E22` | 139, 78, 34 | Supporting UI elements |
| Terracotta | `#B8652A` | 184, 101, 42 | Primary brand colour (with Sage) — logo tile, “Solo” in wordmark, key UI elements |
| Warm amber | `#D4843C` | 212, 132, 60 | CTAs, buttons, active states, accent dot in mark |
| Honey | `#E8A85A` | 232, 168, 90 | Highlights, hover states |
| Warm cream | `#F5D4A0` | 245, 212, 160 | Card backgrounds, warm fills |
| Parchment | `#FAF0E0` | 250, 240, 224 | Page background, logo fill on dark surfaces |
| Sienna | `#96583A` | 150, 88, 58 | Body copy, captions, secondary labels |
| Sage | `#4A8A60` | 74, 138, 96 | Primary brand colour (with Terracotta) — hero headlines, “Nutrition” in wordmark, nutrition callouts, success states |

## Rules
- **Parchment** is the default page background. Cards sit on it in White or Warm cream. See **Backgrounds** below.
- **Terracotta and Sage are the two primary brand colours** — together they form the wordmark (**Solo** Terracotta + **Nutrition** Sage) and are the colours most associated with SoloNutrition. **Warm amber** is for things you can press (CTAs, buttons, active states); **Honey** is its hover state.
- **Sage** may be used for **hero headlines** (the large Display headline at the top of a page, ≥32px, weight 700–800, e.g. "Eating well, just for you." on the homepage), for nutrition callouts and for success states. Other headings (H1, H2) stay Midnight oak; never use Sage for body copy or decoration.
- Use one hero colour per page — a Sage or a Midnight oak hero headline, not both. Sage on Parchment is 3.65:1, which meets WCAG AA for large text, so keep Sage headlines at hero size.
- **Sienna** is the body copy colour; **Midnight oak** is for headlines and navigation.
- Dark sections use Midnight oak (or Dark walnut) with Parchment text and Honey/Warm amber accents.

## Backgrounds

| Background | Status | Use it for | Avoid |
|---|---|---|---|
| **Parchment** `#FAF0E0` | Default | Page background, header, footer, large areas | — |
| **Warm cream** `#F5D4A0` | Approved | Cards, warm fills, highlight bands (e.g. the "thoughtful starting point" band) | Whole pages |
| **Dark walnut** `#5C3418` | Approved | Dark surfaces, secondary backgrounds | Long reading passages |
| **Midnight oak** `#2C1A0A` | Approved where sensible (Oct 2026) | One dark feature section per page (e.g. "Small, realistic choices add up"), dark logo variant, video/social end cards | Whole pages, body-heavy articles, more than one dark band in a row |
| **White** `#FFFFFF` | Approved where sensible (Oct 2026) | Contained surfaces on Parchment: content cards, tables, forms, input fields, nutrition callouts, modals | **Large areas** — full-page or full-width section backgrounds. White loses the brand's warmth; use Parchment instead. |

White is a neutral surface, not an eleventh brand colour — it is never used for text, icons or accents.

**On Midnight oak:** text in Parchment or Warm cream; accents, labels and links in Honey or Warm amber; logo only as the approved dark logo (mark on a Parchment tile, “Solo” Honey + “Nutrition” Parchment). Do not set Sienna, Chestnut or Sage body text on it.

**On White:** the same text rules as Parchment (Midnight oak headings, Sienna body). Sage text reads slightly better on White (4.12:1) than on Parchment (3.65:1).


## Contrast reference (WCAG 2.1)
The audience is 75+; prefer the AA "all text" pairings for anything people need to read.

| Pairing | Hex | Ratio | Verdict |
|---|---|---|---|
| sienna on parchment | #96583A / #FAF0E0 | 4.96:1 | AA (all text) |
| sienna on white | #96583A / #FFFFFF | 5.59:1 | AA (all text) |
| midnight-oak on parchment | #2C1A0A / #FAF0E0 | 14.77:1 | AA (all text) |
| terracotta on parchment | #B8652A / #FAF0E0 | 3.77:1 | AA large text only (≥18.66px bold / 24px) |
| sage on parchment | #4A8A60 / #FAF0E0 | 3.65:1 | AA large text only (≥18.66px bold / 24px) |
| sage on white | #4A8A60 / #FFFFFF | 4.12:1 | AA large text only (≥18.66px bold / 24px) |
| warm-amber on parchment | #D4843C / #FAF0E0 | 2.60:1 | Fail — decorative only |
| parchment on midnight-oak | #FAF0E0 / #2C1A0A | 14.77:1 | AA (all text) |
| honey on midnight-oak | #E8A85A / #2C1A0A | 8.08:1 | AA (all text) |
| warm-cream on midnight-oak | #F5D4A0 / #2C1A0A | 11.76:1 | AA (all text) |
| parchment on terracotta | #FAF0E0 / #B8652A | 3.77:1 | AA large text only (≥18.66px bold / 24px) |
| parchment on warm-amber | #FAF0E0 / #D4843C | 2.60:1 | Fail — decorative only |
| midnight-oak on warm-amber | #2C1A0A / #D4843C | 5.69:1 | AA (all text) |
| midnight-oak on warm-cream | #2C1A0A / #F5D4A0 | 11.76:1 | AA (all text) |

Files: `palette.json` (dev), `palette.gpl` (GIMP/Inkscape/Affinity import), `palette-swatches.svg` (visual strip). Tokens live in `../06-tokens/`.

## Accessibility notes on the brand defaults
- **Label** (10px Terracotta) and **Nutrition** (12px Sage) styles are below 4.5:1 on Parchment. Keep them short, never use them for sentences, and on the web prefer them on white cards (Sage 4.12:1) or bump sizes up.
- **Warm amber** must not carry text in Parchment/white. Buttons on the live site use a Terracotta fill with Parchment text (3.77:1) — set button text at ≥19px bold, or use Midnight oak text on Warm amber, to meet AA.
