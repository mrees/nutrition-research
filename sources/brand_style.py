"""
brand_style.py
--------------
Shared SoloNutrition branding for the Sources Database pages:
the static sources_database.html (built by ingest_briefing.py) and the
Flask editing app (sources_app.py).

Follows the SoloNutrition Brand Kit v2.0 (October 2026):
Wave3/branding/SoloNutrition-Brand-Kit (06-tokens/tokens.css, 07-components).
Ten brand colours only, plus White for contained cards and forms.
Logos and favicons live in sources/brand/ (copied from the kit's 01-logos) and are
embedded as data URIs, so the generated page stays a single self-contained file.
"""

import base64
import os

BRAND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand")


def _data_uri(filename: str, mime: str) -> str:
    with open(os.path.join(BRAND_DIR, filename), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


LOGO_URI = _data_uri("solonutrition-header-logo.svg", "image/svg+xml")   # light lockup
FAVICON_URI = _data_uri("favicon.svg", "image/svg+xml")

HEAD_TAGS = f"""\
<link rel="icon" href="{FAVICON_URI}" type="image/svg+xml">
<meta name="theme-color" content="#FAF0E0">"""

BRAND_CSS = """\
/* SoloNutrition Brand Kit v2.0 (October 2026) — branding/SoloNutrition-Brand-Kit/06-tokens/tokens.css
   Ten brand colours only (+ White for contained cards/forms). */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
:root {
  --sn-midnight-oak: #2C1A0A;
  --sn-dark-walnut:  #5C3418;
  --sn-chestnut:     #8B4E22;
  --sn-terracotta:   #B8652A;
  --sn-warm-amber:   #D4843C;
  --sn-honey:        #E8A85A;
  --sn-warm-cream:   #F5D4A0;
  --sn-parchment:    #FAF0E0;
  --sn-sienna:       #96583A;
  --sn-sage:         #4A8A60;
  --sn-white:        #FFFFFF;
  --border:    rgba(44, 26, 10, 0.12);
  --font:      -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
  --mono:      ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --tracking:  0.14em;
  --radius-sm: 8px;
  --radius-md: 14px;
  --radius:    20px;
  --gutter:    clamp(16px, 4vw, 56px);
}
html { font-size: 16px; }
body {
  font-family: var(--font);
  font-size: 16px;
  line-height: 1.6;
  color: var(--sn-sienna);
  background: var(--sn-parchment);
  min-height: 100vh;
}
a { color: var(--sn-chestnut); text-decoration: none; }
a:hover { color: var(--sn-terracotta); text-decoration: underline; }
a:focus-visible, button:focus-visible, input:focus-visible, textarea:focus-visible {
  outline: 3px solid var(--sn-honey);
  outline-offset: 2px;
}

/* ── Header (Brand Kit 07-components/header.html) ── */
.site-header {
  position: sticky; top: 0; z-index: 50;
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  min-height: 78px;
  padding: 12px var(--gutter);
  background: rgba(250, 240, 224, 0.95);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}
.brand img { display: block; width: 300px; max-width: 100%; height: auto; }
.header-actions { display: flex; gap: 10px; align-items: center; }

/* ── Buttons (Brand Kit 07-components/buttons.css; Midnight oak on Warm amber for AA) ── */
.btn {
  display: inline-flex; align-items: center; gap: 8px;
  font: 700 15px/1 var(--font);
  padding: 12px 20px;
  border-radius: var(--radius-sm);
  border: 1.5px solid transparent;
  cursor: pointer;
  transition: background .15s, border-color .15s;
}
.btn-primary { background: var(--sn-warm-amber); border-color: var(--sn-warm-amber); color: var(--sn-midnight-oak); }
.btn-primary:hover { background: var(--sn-honey); border-color: var(--sn-honey); }
.btn-secondary { background: transparent; border-color: var(--sn-warm-amber); color: var(--sn-terracotta); }
.btn-secondary:hover { background: var(--sn-warm-cream); }
.btn-small { font-size: 14px; padding: 8px 14px; }
.btn-quiet { background: transparent; border-color: var(--border); color: var(--sn-dark-walnut); }
.btn-quiet:hover { background: var(--sn-warm-cream); border-color: var(--sn-chestnut); }

/* ── Layout & page header ── */
.container { max-width: 980px; margin: 0 auto; padding: 44px var(--gutter); }
.eyebrow {
  font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
  text-transform: uppercase; color: var(--sn-terracotta); margin-bottom: 8px;
}
.page-title {
  font-size: clamp(32px, 4vw, 40px); font-weight: 800; color: var(--sn-sage);
  line-height: 1.15; letter-spacing: -0.02em; margin-bottom: 10px;
}
.page-intro { font-size: 17px; color: var(--sn-sienna); max-width: 720px; }
.page-divider {
  height: 3px; border-radius: 2px; margin: 20px 0 28px;
  background: linear-gradient(90deg, var(--sn-terracotta) 0%, var(--sn-warm-amber) 60%, transparent 100%);
}

/* ── Search panel ── */
.search-panel {
  background: var(--sn-white);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 18px 22px;
  margin-bottom: 20px;
  display: flex; gap: 12px; align-items: center; flex-wrap: wrap;
}
.search-panel label {
  font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
  text-transform: uppercase; color: var(--sn-terracotta); white-space: nowrap;
}
#search {
  flex: 1; min-width: 220px;
  font: 17px var(--font);
  color: var(--sn-midnight-oak);
  padding: 12px 16px;
  background: var(--sn-white);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-md);
  outline: none;
  transition: border-color .15s;
}
#search::placeholder { color: var(--sn-sienna); opacity: .8; }
#search:focus { border-color: var(--sn-warm-amber); }
#stats { font-size: 14px; color: var(--sn-sienna); width: 100%; margin-top: 2px; }

/* ── Date filter pills: Warm amber = active, Honey = hover, Midnight oak text (AA) ── */
.filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 24px; }
.chip {
  font: 700 14px/1.2 var(--font);
  padding: 7px 15px;
  border-radius: 20px;
  border: 1.5px solid var(--sn-warm-amber);
  background: var(--sn-white);
  color: var(--sn-midnight-oak);
  cursor: pointer;
  transition: background .15s, border-color .15s;
}
.chip:hover { background: var(--sn-honey); border-color: var(--sn-honey); }
.chip.active { background: var(--sn-warm-amber); border-color: var(--sn-warm-amber); }

/* ── Source cards ── */
#sources-list { display: flex; flex-direction: column; gap: 16px; }
.card {
  background: var(--sn-white);
  border: 1px solid var(--border);
  border-left: 4px solid var(--sn-terracotta);
  border-radius: var(--radius-md);
  padding: 20px 22px;
  transition: box-shadow .15s, border-color .15s;
}
.card:hover { box-shadow: 0 4px 16px rgba(44, 26, 10, 0.1); border-color: var(--sn-warm-amber); }
.card-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 10px; }
.card-header h2 { font-size: 18px; font-weight: 700; line-height: 1.3; color: var(--sn-midnight-oak); flex: 1; }
.card-actions { display: flex; gap: 8px; flex-shrink: 0; }
.card-meta { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
.badge {
  display: inline-block; font-size: 13px; font-weight: 700; line-height: 1.4;
  padding: 2px 11px; border-radius: 20px; white-space: nowrap;
}
.badge-seq  { background: var(--sn-dark-walnut); color: var(--sn-parchment); }
.badge-date { background: var(--sn-warm-cream); color: var(--sn-midnight-oak); }
.badge-num  { background: var(--sn-white); color: var(--sn-chestnut); border: 1.5px solid var(--sn-warm-amber); padding: 1px 10px; }
.card-source { font-size: 15px; line-height: 1.5; color: var(--sn-sienna); margin-bottom: 4px; }
.source-link { color: var(--sn-chestnut); font-weight: 700; word-break: break-word; }
.toggle-btn {
  font: 700 15px var(--font);
  color: var(--sn-chestnut);
  cursor: pointer; background: none; border: none; padding: 0; margin-top: 8px;
}
.toggle-btn:hover { color: var(--sn-terracotta); text-decoration: underline; }
.details-body { display: none; margin-top: 14px; padding-top: 4px; border-top: 1px solid var(--border); }
.section-label {
  font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
  text-transform: uppercase; color: var(--sn-terracotta);
  margin: 14px 0 6px;
}
.summary-text { font-size: 16px; line-height: 1.65; color: var(--sn-sienna); }
/* Nutrition callout (Brand Kit): Sage rule; Midnight oak text keeps AA at body size */
.impact-text {
  font-size: 16px; line-height: 1.65; color: var(--sn-midnight-oak);
  border-left: 4px solid var(--sn-sage);
  background: var(--sn-parchment);
  padding: 10px 14px; border-radius: var(--radius-sm);
}
.tips-list { list-style: none; }
.tips-list li { font-size: 16px; line-height: 1.6; color: var(--sn-sienna); padding: 3px 0 3px 22px; position: relative; }
.tips-list li::before {
  content: ''; position: absolute; left: 4px; top: 0.75em;
  width: 8px; height: 8px; border-radius: 50%; background: var(--sn-sage);
}
.no-results { text-align: center; padding: 60px 20px; color: var(--sn-sienna); font-size: 17px; }
mark { background: var(--sn-honey); color: var(--sn-midnight-oak); border-radius: 2px; padding: 0 2px; }

.db-note { font-size: 14px; color: var(--sn-sienna); margin-top: 32px; }
.db-note code {
  font-family: var(--mono); font-size: 13px;
  background: var(--sn-warm-cream); color: var(--sn-midnight-oak); padding: 1px 6px; border-radius: 4px;
}

/* ── Footer (Brand Kit 07-components/footer.html) ── */
.solo-footer {
  display: grid;
  grid-template-columns: minmax(200px, 300px) minmax(200px, 1fr) auto;
  align-items: center; gap: 24px;
  padding: 32px var(--gutter);
  background: var(--sn-parchment);
  color: var(--sn-sienna);
  border-top: 1px solid var(--border);
}
.solo-footer__brand { display: block; width: 100%; max-width: 300px; }
.solo-footer__brand img { display: block; width: 100%; height: auto; }
.solo-footer__tagline { text-align: center; font-size: 15px; line-height: 1.5; }
.solo-footer__contact { display: grid; justify-items: end; gap: 6px; font-size: 14px; }
.solo-footer__contact a { color: var(--sn-chestnut); font-weight: 700; }
.solo-footer__legal { grid-column: 1 / -1; color: var(--sn-chestnut); font-size: 13px; line-height: 1.5; }

@media (max-width: 900px) {
  .brand img { width: 240px; }
  .solo-footer { grid-template-columns: 1fr; row-gap: 16px; }
  .solo-footer__tagline { text-align: left; }
  .solo-footer__contact { justify-items: start; }
  .solo-footer__legal { grid-column: auto; }
}
@media (max-width: 600px) {
  .site-header { flex-wrap: wrap; }
  .brand img { width: 200px; }
  .container { padding: 28px 16px; }
  .search-panel { padding: 14px; }
  .card { padding: 16px; }
  .card-header { flex-direction: column; }
}"""

PAGE_INTRO = """\
  <div class="eyebrow">Sources database</div>
  <h1 class="page-title">The research behind every briefing</h1>
  <p class="page-intro">Every study and review summarised in our weekly briefings, with what it found,
    why it matters after 75 and what you can do. Search by keyword or choose a briefing date.</p>
  <div class="page-divider"></div>"""


def site_header(actions_html: str = "") -> str:
    """Brand header with the light lockup and optional buttons on the right."""
    return f"""<header class="site-header">
  <a class="brand" href="#top" aria-label="SoloNutrition — Sources Database">
    <img id="brand-logo" src="{LOGO_URI}" alt="SoloNutrition — Eating well, just for you" width="300" height="64">
  </a>
  <div class="header-actions">{actions_html}</div>
</header>"""


# The footer uses the same light lockup as the header; it copies the header's
# embedded image at load time so the logo is only stored once in the page.
SITE_FOOTER = """\
<footer class="solo-footer">
  <a class="solo-footer__brand" href="#top" aria-label="Back to top">
    <img id="footer-logo" alt="SoloNutrition — Eating well, just for you" width="300" height="64">
  </a>
  <p class="solo-footer__tagline">Warm, practical nutrition guidance for living well after 75.</p>
  <div class="solo-footer__contact">
    <a href="mailto:solon@dosolonutrition.com">solon@dosolonutrition.com</a>
  </div>
  <small class="solo-footer__legal">© 2026 SoloNutrition. Educational information only and is not a substitute for professional medical advice.</small>
</footer>
<script>document.getElementById('footer-logo').src = document.getElementById('brand-logo').src;</script>"""
