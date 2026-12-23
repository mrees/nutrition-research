# Typography

SoloNutrition uses the **system font stack only** — no custom fonts are required and no font files are shipped. This ensures consistent rendering across all platforms and devices, fast load times, and no licence cost.

```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
```

| Platform | Renders as |
|---|---|
| macOS / iOS | San Francisco (SF Pro) |
| Windows | Segoe UI |
| Android / ChromeOS | Roboto (via sans-serif) |
| Fallback | Arial |

## Type scale

| Style | Size | Weight | Colour | Example |
|---|---|---|---|---|
| Display | 32px | 800 | Midnight oak | Solonutrition |
| Heading 1 | 22px | 700 | Midnight oak | Eating well for one |
| Heading 2 | 17px | 700 | Midnight oak | The solo plate series |
| Body | 14px | 400 | Sienna | Practical recipes and clear nutrition, designed for life after 75. |
| Label | 10px | 700 | Terracotta | THE SOLO PLATE · PILLAR 1 |
| Nutrition | 12px | 600 | Sage | High protein · bone density · easy digestion |

Label style is **uppercase with wide letter-spacing** (≈0.14em). Nutrition style is only for nutrient facts and benefits (e.g. "High protein · bone density · easy digestion").

## Practice
- On Midnight oak backgrounds, headings and body switch to Parchment / Warm cream; labels to Honey.
- **Hero headline:** the Display style may be set in **Sage** (or Midnight oak) for the page's main hero headline, ≥32px. Sage and Terracotta are the two primary brand colours; H1/H2 headings remain Midnight oak.
- Body line-height 1.6; headings 1.15–1.25.
- The scale above is the brand minimum for documents and graphics. On the web, scale up responsively for a 75+ audience: body copy should render at **16px or more**, and hero headlines may go well beyond 32px (the live site uses large Display headlines with tight tracking).
- Never set body copy below 14px. Labels at 10px are for short category tags only — never for sentences.
- Wordmark: "Solo" in Terracotta + "Nutrition" in Sage, weight 800, tracking −0.4 (at 17px). In running text write **SoloNutrition** (one word, capital S and N).

Files: `type-scale.css` (drop-in classes), `type-specimen.html` (visual specimen).
