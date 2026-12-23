"""
ingest_briefing.py
------------------
Reads a markdown briefing file and inserts its sources into sources.db.
Also regenerates sources_database.html as a standalone static file.

Usage:
    python3 ingest_briefing.py <path-to-briefing.md>

If no argument is given, it processes the most recently modified .md file
in the SoloNutrition folder.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import sys
from datetime import datetime

from brand_style import BRAND_CSS, HEAD_TAGS, PAGE_INTRO, SITE_FOOTER, site_header
from briefing_links import find_anchor

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DB_PATH   = os.path.join(BASE_DIR, "sources.db")   # persistent location (mounted FS)
TMP_DB    = "/tmp/solonutrition_sources.db"         # writable scratch location
HTML_OUT  = os.path.join(BASE_DIR, "sources_database.html")
# Copy for the public site (nutrition.here.now/nutrition-research), in the site's own layout
WEB_DIR   = os.path.join(os.path.dirname(BASE_DIR), "web")
SITE_OUT  = os.path.join(WEB_DIR, "sources-database.html")


# ── 1. Database setup ─────────────────────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    seq           INTEGER NOT NULL DEFAULT 0,
    briefing_id   TEXT    NOT NULL,
    briefing_date TEXT    NOT NULL,
    source_num   INTEGER NOT NULL DEFAULT 1,
    title         TEXT    NOT NULL,
    source_asa7   TEXT    NOT NULL DEFAULT '',
    source_url    TEXT    NOT NULL DEFAULT '',
    summary       TEXT    NOT NULL DEFAULT '',
    impact        TEXT    NOT NULL DEFAULT '',
    tips          TEXT    NOT NULL DEFAULT '',
    created_at    TEXT    NOT NULL DEFAULT 'now',
    updated_at    TEXT    NOT NULL DEFAULT 'now'
);
"""

def _add_seq_column_if_missing(conn) -> None:
    """Add seq column to existing DB if it was created before this field existed."""
    cols = [r[1] for r in conn.execute("PRAGMA table_info(sources)")]
    if "seq" not in cols:
        conn.execute("ALTER TABLE sources ADD COLUMN seq INTEGER NOT NULL DEFAULT 0")
        rows = conn.execute(
            "SELECT id FROM sources ORDER BY briefing_date ASC, source_num ASC, id ASC"
        ).fetchall()
        for seq_num, (row_id,) in enumerate(rows, start=1):
            conn.execute("UPDATE sources SET seq=? WHERE id=?", (seq_num, row_id))
        conn.commit()

def _prepare_tmp_db() -> None:
    """Copy persistent DB to /tmp so SQLite can open it (mounted FS workaround)."""
    if os.path.exists(DB_PATH) and os.path.getsize(DB_PATH) > 0:
        shutil.copy2(DB_PATH, TMP_DB)
    elif os.path.exists(TMP_DB):
        pass  # already there from a previous run this session


def _persist_db() -> None:
    """Copy updated /tmp DB back to the persistent mounted location."""
    shutil.copy2(TMP_DB, DB_PATH)


def get_db():
    """Open SQLite connection on /tmp copy (mounted FS can't run SQLite directly)."""
    _prepare_tmp_db()
    conn = sqlite3.connect(TMP_DB)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    conn.commit()
    _add_seq_column_if_missing(conn)
    return conn


# ── 2. Markdown parser ────────────────────────────────────────────────────────

def parse_md_briefing(path: str) -> tuple[str, str, list[dict]]:
    """
    Returns (briefing_id, briefing_date, sources_list).
    Each source dict has: num, title, source_asa7, source_url, summary, impact, tips.
    """
    with open(path, encoding="utf-8") as f:
        text = f.read()

    fname = os.path.basename(path)
    briefing_id = fname.replace(".md", "")

    # Extract date from filename (YYYY-MM-DD) or fall back to today
    m = re.search(r'(\d{4}-\d{2}-\d{2})', fname)
    briefing_date = m.group(1) if m else datetime.now().strftime("%Y-%m-%d")

    sources = []
    # Split on ## headings
    sections = re.split(r'\n## ', "\n" + text)
    source_num = 0

    SKIP_HEADINGS = {
        "overview",
        "summary: key actions for seniors living alone",
        "key actions for seniors living alone",
    }

    for section in sections:
        section = section.strip()
        if not section:
            continue
        sec_lines = section.splitlines()
        raw_heading = sec_lines[0].lstrip("# ").strip()
        heading_lower = raw_heading.lower()

        # Skip doc title and meta sections
        if raw_heading.startswith("Nutrition Science Briefing"):
            continue
        if heading_lower in SKIP_HEADINGS:
            continue

        source_num += 1
        body_lines = sec_lines[1:]
        body_text  = "\n".join(body_lines).strip()

        # --- Extract source citation (lines starting with *Sources:)
        source_asa7 = ""
        source_url  = ""
        source_match = re.search(
            r'\*Sources?[:\s]+([^\n\*]+)',
            body_text, re.IGNORECASE
        )
        if source_match:
            raw_src = source_match.group(1).strip()
            # Extract URL only from markdown link syntax [text](https://...) — never bare years
            url_match = re.search(r'\((https?://[^)]+)\)', raw_src)
            if url_match:
                source_url = url_match.group(1).rstrip('.')
            else:
                # Also accept bare https:// URLs in the text
                bare_url = re.search(r'https?://\S+', raw_src)
                if bare_url:
                    source_url = bare_url.group(0).rstrip('.,)')
            # Clean markdown link syntax for ASA7 display text
            source_asa7 = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', raw_src).strip()
            # Remove any trailing bare URL from asa7 text
            source_asa7 = re.sub(r'\s*https?://\S+', '', source_asa7).strip()

        # --- Practical tip
        tips = []
        tip_match = re.search(
            r'\*\*Practical tip[^*]*\*\*[:\s]*(.*?)(?=\n\n|\*Sources|\Z)',
            body_text, re.DOTALL | re.IGNORECASE
        )
        if tip_match:
            tip_raw = tip_match.group(1).strip()
            tip_raw = re.sub(r'\*+', '', tip_raw).strip()
            # Split on sentence boundaries for multiple tips
            sentences = re.split(r'(?<=[.!?])\s+', tip_raw)
            tips = [s.strip() for s in sentences if s.strip()]

        # --- Impact sentence (look for phrases about seniors)
        impact = ""
        impact_match = re.search(
            r'(?:This higher intake|This shift|The research|Recent evidence|Evidence shows|'
            r'Research shows|Studies show|These findings)[^.]+\.',
            body_text
        )
        if impact_match:
            impact = impact_match.group(0).strip()

        # --- Summary: first substantive paragraph after the heading
        summary_lines = []
        in_practical = False
        for bl in body_lines:
            bl_s = bl.strip()
            if not bl_s:
                if summary_lines:
                    break  # end of first paragraph
                continue
            if re.match(r'\*\*Practical tip', bl_s, re.IGNORECASE):
                break
            if bl_s.startswith("*Sources") or bl_s.startswith("*This report"):
                break
            # Strip bold markers and leading asterisks
            clean = re.sub(r'\*\*([^*]+)\*\*', r'\1', bl_s)
            clean = clean.lstrip("*").strip()
            if clean:
                summary_lines.append(clean)
        summary = " ".join(summary_lines)[:600]

        sources.append({
            "num":        source_num,
            "title":      raw_heading,
            "source_asa7": source_asa7,
            "source_url":  source_url,
            "summary":     summary,
            "impact":      impact,
            "tips":        tips,
        })

    return briefing_id, briefing_date, sources


# ── 3. Ingest into DB ─────────────────────────────────────────────────────────

def ingest(path: str) -> int:
    briefing_id, briefing_date, sources = parse_md_briefing(path)
    conn = get_db()

    # Skip if this briefing is already loaded
    existing = conn.execute(
        "SELECT COUNT(*) FROM sources WHERE briefing_id=?", (briefing_id,)
    ).fetchone()[0]
    if existing:
        print(f"  ℹ  {briefing_id} already in DB ({existing} sources) — skipping insert.")
        conn.close()
        return existing

    # Find next seq number
    next_seq = (conn.execute("SELECT MAX(seq) FROM sources").fetchone()[0] or 0) + 1

    inserted = 0
    for f in sources:
        tips_text = "\n".join(f"• {t}" for t in f["tips"])
        conn.execute(
            """INSERT INTO sources
               (seq, briefing_id, briefing_date, source_num, title,
                source_asa7, source_url, summary, impact, tips)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (
                next_seq,
                briefing_id,
                briefing_date,
                f["num"],
                f["title"],
                f["source_asa7"],
                f["source_url"],
                f["summary"],
                f["impact"],
                tips_text,
            )
        )
        next_seq += 1
        inserted += 1
    conn.commit()
    conn.close()
    _persist_db()
    print(f"  ✓  Inserted {inserted} sources from {briefing_id} ({briefing_date})")
    return inserted


# ── 4. Regenerate standalone sources_database.html ──────────────────────────

def row_to_dict(row) -> dict:
    d = dict(row)
    tips_raw = d.get("tips", "")
    d["tips"] = [t.lstrip("• ").strip() for t in tips_raw.splitlines() if t.strip()]
    return d


def build_static_html(all_sources: list[dict]) -> str:
    """Build a fully self-contained HTML file with sources data baked in."""
    data_json = json.dumps(all_sources, ensure_ascii=False, indent=2)
    generated = datetime.now().strftime("%d %B %Y, %H:%M")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sources Database — SoloNutrition</title>
{HEAD_TAGS}
<style>
{BRAND_CSS}
</style>
</head>
<body id="top">

{site_header('<button class="btn btn-secondary" onclick="exportCSV()">Export CSV</button>')}

<main class="container">
{PAGE_INTRO}

  <div class="search-panel">
    <label for="search">Search</label>
    <input type="text" id="search" placeholder="Search by keyword, e.g. protein, vitamin D, falls" autocomplete="off">
    <button class="btn btn-secondary" id="clear-search">Clear</button>
    <div id="stats"></div>
  </div>

  <div class="filters" id="date-filters" aria-label="Filter by briefing date"></div>
  <div id="sources-list"></div>

  <p class="db-note">
    Database last updated: <strong>{generated}</strong>.
    To add a briefing, run <code>python3 ingest_briefing.py &lt;briefing.md&gt;</code> in the <code>sources/</code> folder.
  </p>
</main>

{SITE_FOOTER}

<script>
const ALL_SOURCES = {data_json};

let activeDate = '';
let searchTerm = '';

function buildDateFilters() {{
  const dates = [...new Set(ALL_SOURCES.map(f => f.briefing_date))].sort().reverse();
  const wrap = document.getElementById('date-filters');
  wrap.innerHTML = '';
  const all = makeChip('All dates', '', true);
  wrap.appendChild(all);
  dates.forEach(d => wrap.appendChild(makeChip(fmtDate(d), d, false)));
}}

function makeChip(label, date, active) {{
  const b = document.createElement('button');
  b.className = 'chip' + (active ? ' active' : '');
  b.textContent = label;
  b.dataset.date = date;
  b.onclick = () => {{
    activeDate = date;
    document.querySelectorAll('.chip').forEach(c =>
      c.classList.toggle('active', c.dataset.date === date));
    render();
  }};
  return b;
}}

function fmtDate(s) {{
  if (!s) return s;
  const [y,m,d] = s.split('-');
  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  return `${{d}} ${{months[parseInt(m)-1]}} ${{y}}`;
}}

function esc(s) {{
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}}
function hi(text) {{
  if (!searchTerm) return esc(text);
  let r = esc(text);
  searchTerm.split(/\\s+/).filter(Boolean).forEach(w => {{
    const re = new RegExp(`(${{w.replace(/[.*+?^${{}}()|[\\]\\\\]/g,'\\\\$&')}})`, 'gi');
    r = r.replace(re, '<mark>$1</mark>');
  }});
  return r;
}}

function render() {{
  searchTerm = document.getElementById('search').value.trim().toLowerCase();
  const filtered = ALL_SOURCES.filter(f => {{
    if (activeDate && f.briefing_date !== activeDate) return false;
    if (!searchTerm) return true;
    // Include seq as searchable "rec #N" text so users can search e.g. "rec #50" or just "50"
    const recTag = 'rec #' + (f.seq || f.id);
    const hay = [recTag, f.title, f.source_asa7, f.summary, f.impact,
                 (f.tips||[]).join(' ')].join(' ').toLowerCase();
    return searchTerm.split(/\\s+/).every(w => hay.includes(w));
  }});

  document.getElementById('stats').textContent =
    `Showing ${{filtered.length}} of ${{ALL_SOURCES.length}} sources`;

  const list = document.getElementById('sources-list');
  if (!filtered.length) {{
    list.innerHTML = '<div class="no-results">No sources match your search.</div>';
    return;
  }}

  list.innerHTML = filtered.map(f => {{
    const tips = (f.tips||[]).map(t => `<li>${{hi(t)}}</li>`).join('');
    const srcLink = f.source_url
      ? `<a class="source-link" href="${{esc(f.source_url)}}" target="_blank" rel="noopener noreferrer">
           ${{hi(f.source_asa7 || f.source_url)}} &#8599;
         </a>`
      : (f.source_asa7 ? `<span>${{hi(f.source_asa7)}}</span>` : '');
    return `
    <div class="card" id="card-${{f.id}}">
      <div class="card-header">
        <h2>${{hi(f.title)}}</h2>
      </div>
      <div class="card-meta">
        <span class="badge badge-seq" title="Record number">Rec #${{esc(String(f.seq || f.id))}}</span>
        <span class="badge badge-date">${{esc(fmtDate(f.briefing_date))}}</span>
        <span class="badge badge-num">Source #${{esc(String(f.source_num))}}</span>
      </div>
      <div class="card-source">${{srcLink}}</div>
      <button class="toggle-btn" aria-expanded="false" onclick="toggleDetails(this)">Show details ▾</button>
      <div class="details-body">
        ${{f.summary ? `<div class="section-label">Summary</div>
          <p class="summary-text">${{hi(f.summary)}}</p>` : ''}}
        ${{f.impact ? `<div class="section-label">Why it matters after 75</div>
          <p class="impact-text">${{hi(f.impact)}}</p>` : ''}}
        ${{tips ? `<div class="section-label">What you can do</div>
          <ul class="tips-list">${{tips}}</ul>` : ''}}
      </div>
    </div>`;
  }}).join('');
}}

function toggleDetails(btn) {{
  const body = btn.nextElementSibling;
  const open = body.style.display === 'block';
  body.style.display = open ? 'none' : 'block';
  btn.textContent = open ? 'Show details ▾' : 'Hide details ▴';
  btn.setAttribute('aria-expanded', String(!open));
}}

function exportCSV() {{
  const rows = [['ID','Date','Source #','Title','Source','Summary','Impact','Tips']];
  ALL_SOURCES.forEach(f => rows.push([
    f.id, f.briefing_date, f.source_num, f.title, f.source_asa7,
    f.summary, f.impact, (f.tips||[]).join('; ')
  ]));
  const csv = rows.map(r => r.map(v => `"${{String(v||'').replace(/"/g,'""')}}"`)
    .join(',')).join('\\n');
  const a = document.createElement('a');
  a.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csv);
  a.download = 'solonutrition-sources.csv';
  a.click();
}}

document.getElementById('search').addEventListener('input', render);
document.getElementById('clear-search').addEventListener('click', () => {{
  document.getElementById('search').value = '';
  render();
}});

buildDateFilters();
render();
</script>
</body>
</html>"""


# ── 4b. Site page for web/ (sidebar layout, shared style.css and nav.js) ─────

SITE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Full Sources List — SoloNutrition</title>
  <link rel="stylesheet" href="style.css?v=20261220"/>
  <link rel="icon" href="brand/favicon.ico" sizes="any"/>
  <link rel="icon" href="brand/favicon.svg" type="image/svg+xml"/>
  <link rel="apple-touch-icon" href="brand/apple-touch-icon-180.png"/>
  <meta name="theme-color" content="#FAF0E0"/>
  <meta property="og:image" content="brand/solonutrition-og-share-1200x630.png"/>
  <meta property="og:title" content="SoloNutrition — Eating well, just for you"/>
  <meta property="og:description" content="Plain-language summaries of the latest nutrition science, for life after 75."/>
</head>
<body>
<!-- Generated by sources/ingest_briefing.py from sources/sources.db — do not edit by hand. -->
<div class="layout">
  <aside class="sidebar" id="sidebar"></aside>

  <div class="main">
    <div class="topbar">
      <div class="breadcrumb">
        <a href="index.html">Home</a>
        <span>/</span>
        <span>Full Sources List</span>
      </div>
    </div>
    <div class="content">
      <div class="page-header">
        <div class="eyebrow">Research Sources</div>
        <h1 class="page-title">The research behind every briefing</h1>
        <p class="page-date">Every study and review summarised in our briefings, with what it found,
          why it matters after 75 and what you can do. Updated %%UPDATED%%.</p>
      </div>
      <div class="page-divider"></div>

      <div class="search-wrap">
        <span class="search-icon">🔍</span>
        <input type="search" id="dbSearch" placeholder="Search by keyword, e.g. protein, vitamin D, falls" autocomplete="off" aria-label="Search sources"/>
      </div>
      <p class="search-count" id="dbCount"></p>

      <div class="sources-filters" id="dbDates" aria-label="Filter by briefing date"></div>

      <div id="dbList"></div>
      <p class="no-results" id="dbNoResults">No sources match your search.</p>
    </div>
  </div>
</div>

<script src="nav.js?v=20261220"></script>
<script>
  SN_NAV.render('sidebar', 'sources-database.html');

  const DB_SOURCES = %%DATA%%;
  const BRIEFING_PAGES = %%PAGES%%;

  const MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const fmtDate = s => {
    const [y, m, d] = s.split('-');
    return `${parseInt(d)} ${MONTHS[parseInt(m) - 1]} ${y}`;
  };
  const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');

  let activeDate = '';
  let query = '';

  function hi(text) {
    let r = esc(text);
    if (!query) return r;
    query.split(/\s+/).filter(w => w.length > 1).forEach(w => {
      const re = new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      r = r.replace(re, '<mark>$1</mark>');
    });
    return r;
  }

  function buildDates() {
    const wrap = document.getElementById('dbDates');
    const dates = [...new Set(DB_SOURCES.map(s => s.briefing_date))].sort().reverse();
    const make = (label, date) => {
      const b = document.createElement('button');
      b.className = 'filter-btn' + (date === activeDate ? ' active' : '');
      b.textContent = label;
      b.dataset.date = date;
      b.addEventListener('click', () => {
        activeDate = date;
        wrap.querySelectorAll('.filter-btn').forEach(x => x.classList.toggle('active', x.dataset.date === date));
        render();
      });
      wrap.appendChild(b);
    };
    make('All dates', '');
    dates.forEach(d => make(fmtDate(d), d));
  }

  function render() {
    const shown = DB_SOURCES.filter(s => {
      if (activeDate && s.briefing_date !== activeDate) return false;
      if (!query) return true;
      const hay = [s.title, s.source_asa7, s.summary, s.impact, (s.tips || []).join(' ')].join(' ').toLowerCase();
      return query.split(/\s+/).every(w => hay.includes(w));
    });
    document.getElementById('dbCount').textContent = `Showing ${shown.length} of ${DB_SOURCES.length} sources`;
    document.getElementById('dbNoResults').style.display = shown.length ? 'none' : 'block';
    document.getElementById('dbList').innerHTML = shown.map(s => {
      const source = s.source_url
        ? `<a href="${esc(s.source_url)}" target="_blank" rel="noopener noreferrer">${hi(s.source_asa7 || s.source_url)} ↗</a>`
        : hi(s.source_asa7 || '');
      const page = BRIEFING_PAGES[s.briefing_date];
      const tips = (s.tips || []).map(t => `<li>${hi(t)}</li>`).join('');
      return `
      <div class="source-card db-card">
        <div class="source-title">${hi(s.title)}</div>
        <div class="source-meta">
          <span class="db-badge">${esc(fmtDate(s.briefing_date))}</span>
          <span>${source}</span>
        </div>
        <button class="db-toggle" aria-expanded="false">Show details ▾</button>
        <div class="db-details">
          ${s.summary ? `<div class="db-label">Summary</div><p class="source-summary">${hi(s.summary)}</p>` : ''}
          ${s.impact ? `<div class="db-label">Why it matters after 75</div><p class="db-impact">${hi(s.impact)}</p>` : ''}
          ${tips ? `<div class="db-label">What you can do</div><ul class="db-tips">${tips}</ul>` : ''}
        </div>
        ${page ? `<a class="source-briefing-link" href="${page}${s.anchor ? '#' + s.anchor : ''}">Read the ${esc(fmtDate(s.briefing_date))} briefing →</a>` : ''}
      </div>`;
    }).join('');
  }

  document.getElementById('dbList').addEventListener('click', e => {
    const btn = e.target.closest('.db-toggle');
    if (!btn) return;
    const open = btn.getAttribute('aria-expanded') === 'true';
    btn.setAttribute('aria-expanded', String(!open));
    btn.textContent = open ? 'Show details ▾' : 'Hide details ▴';
    btn.nextElementSibling.classList.toggle('open', !open);
  });
  document.getElementById('dbSearch').addEventListener('input', function () {
    query = this.value.toLowerCase().trim();
    render();
  });

  buildDates();
  render();
</script>
</body>
</html>
"""


def build_site_html(all_sources: list[dict]) -> str:
    """Build the public site's copy of the database page (web/sources-database.html)."""
    # Only the fields visitors need (no internal ids or timestamps)
    keep = ("briefing_date", "title", "source_asa7", "source_url", "summary", "impact", "tips")
    data = [{k: s.get(k) for k in keep} for s in all_sources]
    # Link each record to its briefing page when the site has one
    pages = {}
    for d in sorted({s["briefing_date"] for s in all_sources}):
        name = f"briefing-{d}.html"
        if os.path.exists(os.path.join(WEB_DIR, name)):
            pages[d] = name
    # ...and to its entry on that page (an <h2 id> added by briefing_links.py)
    for rec in data:
        page = pages.get(rec["briefing_date"])
        anchor = page and find_anchor(os.path.join(WEB_DIR, page),
                                      title=rec["title"], url=rec["source_url"])
        if anchor:
            rec["anchor"] = anchor
    # "</" is escaped so text in the data can never close the <script> element
    data_json = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return (SITE_TEMPLATE
            .replace("%%UPDATED%%", datetime.now().strftime("%-d %B %Y"))
            .replace("%%PAGES%%", json.dumps(pages))
            .replace("%%DATA%%", data_json))


def regenerate_html():
    _prepare_tmp_db()
    conn = sqlite3.connect(TMP_DB)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    rows = conn.execute(
        "SELECT * FROM sources ORDER BY briefing_date DESC, source_num ASC, id ASC"  # newest briefing first
    ).fetchall()
    conn.close()
    all_sources = [row_to_dict(r) for r in rows]
    html = build_static_html(all_sources)
    with open(HTML_OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  ✓  sources_database.html regenerated ({len(all_sources)} total sources)")
    if os.path.isdir(WEB_DIR):
        with open(SITE_OUT, "w", encoding="utf-8") as f:
            f.write(build_site_html(all_sources))
        print(f"  ✓  web/sources-database.html regenerated for the site")


# ── 5. Main ───────────────────────────────────────────────────────────────────

def find_latest_md() -> str | None:
    """Find the most recently modified .md briefing in BASE_DIR."""
    candidates = [
        os.path.join(BASE_DIR, f)
        for f in os.listdir(BASE_DIR)
        if f.endswith(".md") and not f.startswith(".")
    ]
    if not candidates:
        return None
    return max(candidates, key=os.path.getmtime)


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        path = find_latest_md()
        if not path:
            print("No .md briefing file found. Pass the path as an argument.")
            sys.exit(1)
        print(f"Auto-detected: {os.path.basename(path)}")

    if not os.path.isfile(path):
        print(f"File not found: {path}")
        sys.exit(1)

    print(f"\nIngesting: {os.path.basename(path)}")
    ingest(path)

    print("\nRegenerating sources_database.html…")
    regenerate_html()

    print("\nDone.")


if __name__ == "__main__":
    main()
