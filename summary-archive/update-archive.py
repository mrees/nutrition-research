"""
update-archive.py
-----------------
Run this script whenever a new weekly briefing is added to the site, or a
.docx/.md briefing is added to this folder.
It rebuilds both index.json and the self-contained index.html viewer.

The weekly briefing pages (briefing-YYYY-MM-DD.html) live only in ../web/, the
public site folder. They are indexed from there and the viewer links to them
there, so this folder holds no copies of them. Older .docx and .md briefings
live in this folder.

Usage:
    python3 update-archive.py

Requires:  pip install python-docx --break-system-packages
"""

import json
import os
import re
from datetime import datetime
from html.parser import HTMLParser
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table


ARCHIVE_DIR = os.path.dirname(os.path.abspath(__file__))
# The one copy of each weekly briefing page, and of the sources pages
WEB_DIR = os.path.join(os.path.dirname(ARCHIVE_DIR), "web")
BRIEFING_RE = r"briefing-\d{4}-\d{2}-\d{2}\.html"

# ── Known source URLs keyed by (docx_id, finding_number) ─────────────────────
# Fallback: keyed by finding number only (used when doc-specific key not found)
FINDING_URLS_BY_DOC = {
    # April 1 2026 briefing
    ("Senior_Nutrition_Briefing_April_2026", 1):  "https://www.nature.com/articles/s41591-025-03570-5",
    ("Senior_Nutrition_Briefing_April_2026", 2):  "https://ajcn.nutrition.org/article/S0002-9165(25)00255-2/abstract",
    ("Senior_Nutrition_Briefing_April_2026", 3):  "https://www.frontiersin.org/journals/nutrition/articles/10.3389/fnut.2025.1547325/full",
    ("Senior_Nutrition_Briefing_April_2026", 4):  "https://www.sciencedirect.com/science/article/pii/S2274580724006344",
    ("Senior_Nutrition_Briefing_April_2026", 5):  "https://link.springer.com/article/10.1007/s11357-024-01488-3",
    ("Senior_Nutrition_Briefing_April_2026", 6):  "https://link.springer.com/article/10.1186/s13073-025-01493-x",
    ("Senior_Nutrition_Briefing_April_2026", 7):  "https://www.frontiersin.org/journals/nutrition",
    ("Senior_Nutrition_Briefing_April_2026", 8):  "https://www.jamda.com/article/S1525-8610(25)00293-2/abstract",
    ("Senior_Nutrition_Briefing_April_2026", 9):  "https://www.mdpi.com/1424-8247/18/2/138",
    ("Senior_Nutrition_Briefing_April_2026", 10): "https://www.nmcd-journal.com/article/S0939-4753(25)00286-8/fulltext",
    # April 2 2026 briefing
    ("Senior_Nutrition_Briefing_2_April_2026", 1):  "https://medicalxpress.com/news/2026-03-mind-diet-adherence-linked-slower.html",
    ("Senior_Nutrition_Briefing_2_April_2026", 2):  "https://neurosciencenews.com/green-mediterranean-diet-brain-aging-29688/",
    ("Senior_Nutrition_Briefing_2_April_2026", 3):  "https://www.neurology.org/doi/10.1212/WNL.0000000000214343",
    ("Senior_Nutrition_Briefing_2_April_2026", 4):  "https://immunityageing.biomedcentral.com/articles/10.1186/s12979-025-00511-1",
    ("Senior_Nutrition_Briefing_2_April_2026", 5):  "https://onlinelibrary.wiley.com/doi/full/10.1002/ana.27200",
    ("Senior_Nutrition_Briefing_2_April_2026", 6):  "https://www.nature.com/articles/s41598-025-16129-8",
    ("Senior_Nutrition_Briefing_2_April_2026", 7):  "https://www.tandfonline.com/doi/full/10.1080/15502783.2025.2534130",
    ("Senior_Nutrition_Briefing_2_April_2026", 8):  "https://link.springer.com/article/10.1007/s11357-025-01877-2",
    ("Senior_Nutrition_Briefing_2_April_2026", 9):  "https://www.sciencedirect.com/science/article/pii/S2666667725000522",
    ("Senior_Nutrition_Briefing_2_April_2026", 10): "https://pmc.ncbi.nlm.nih.gov/articles/PMC11817001/",
    # April 5 2026 briefing
    ("Senior_Nutrition_Briefing_5_April_2026", 1):  "https://www.nature.com/articles/s41591-025-03570-5",
    ("Senior_Nutrition_Briefing_5_April_2026", 2):  "https://www.nature.com/articles/s41514-026-00368-8",
    ("Senior_Nutrition_Briefing_5_April_2026", 3):  "https://link.springer.com/article/10.1007/s11357-024-01488-3",
    ("Senior_Nutrition_Briefing_5_April_2026", 4):  "https://www.nature.com/articles/s41598-025-17055-5",
    ("Senior_Nutrition_Briefing_5_April_2026", 5):  "https://link.springer.com/article/10.1007/s11357-025-01877-2",
    ("Senior_Nutrition_Briefing_5_April_2026", 6):  "https://ajcn.nutrition.org/article/S0002-9165(25)00728-2/abstract",
    ("Senior_Nutrition_Briefing_5_April_2026", 7):  "https://link.springer.com/article/10.1186/s12929-025-01179-x",
    ("Senior_Nutrition_Briefing_5_April_2026", 8):  "https://www.thelancet.com/journals/lancet/article/PIIS0140-6736(25)01565-X/abstract",
    ("Senior_Nutrition_Briefing_5_April_2026", 9):  "https://pmc.ncbi.nlm.nih.gov/articles/PMC12943215/",
    ("Senior_Nutrition_Briefing_5_April_2026", 10): "https://link.springer.com/article/10.1007/s00394-025-03690-1",
}

# Legacy fallback (used when doc-specific key not found)
FINDING_URLS = {
    1:  "https://www.nature.com/articles/s41591-025-03570-5",
    2:  "https://ajcn.nutrition.org/article/S0002-9165(25)00255-2/abstract",
    3:  "https://www.frontiersin.org/journals/nutrition/articles/10.3389/fnut.2025.1547325/full",
    4:  "https://www.sciencedirect.com/science/article/pii/S2274580724006344",
    5:  "https://link.springer.com/article/10.1007/s11357-024-01488-3",
    6:  "https://link.springer.com/article/10.1186/s13073-025-01493-x",
    7:  "https://www.frontiersin.org/journals/nutrition",
    8:  "https://www.jamda.com/article/S1525-8610(25)00293-2/abstract",
    9:  "https://www.mdpi.com/1424-8247/18/2/138",
    10: "https://www.nmcd-journal.com/article/S0939-4753(25)00286-8/fulltext",
}


# ── 1. Parsing helpers ────────────────────────────────────────────────────────

def _is_finding_table(table) -> bool:
    """2-column, single-row table whose first cell is a digit 1–10."""
    if len(table.rows) != 1 or len(table.columns) != 2:
        return False
    first = table.rows[0].cells[0].text.strip()
    return first.isdigit() and 1 <= int(first) <= 10


def _is_summary_table(table) -> bool:
    """Multi-row table whose header row contains 'finding' or 'priority'."""
    if len(table.rows) < 2:
        return False
    header_cells = [c.text.strip().lower() for c in table.rows[0].cells]
    return any("finding" in c or "priority" in c for c in header_cells)


def _parse_finding_cell(num: int, text: str) -> dict:
    """
    Parse the raw text of a finding cell into structured fields:
    title, source, sourceUrl, summary, impact, tips.
    """
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    title = lines[0] if lines else f"Finding {num}"
    source = ""
    summary = ""
    impact = ""
    tips = []
    in_tips = False

    for line in lines[1:]:
        if line.lower().startswith("source:"):
            source = line[len("source:"):].strip()
            in_tips = False
        elif line.lower().startswith("summary:"):
            summary = line[len("summary:"):].strip()
            in_tips = False
        elif re.match(r"impact on seniors", line, re.IGNORECASE):
            colon = line.find(":")
            impact = line[colon + 1:].strip() if colon >= 0 else line
            in_tips = False
        elif re.match(r"practical tips\s*:?\s*$", line, re.IGNORECASE):
            in_tips = True
        elif in_tips:
            tips.append(line)

    return {
        "num":       num,
        "title":     title,
        "source":    source,
        "sourceUrl": FINDING_URLS.get(num, ""),
        "summary":   summary,
        "impact":    impact,
        "tips":      tips,
    }


# ── 2. Main docx extractor ────────────────────────────────────────────────────

def extract_docx(path: str) -> dict:
    """
    Return a dict with:
      title, snippet, fullText   (for search indexing)
      findings                   (structured list of the Top 10)
      summaryTable               (Quick Reference table, if found)
    """
    doc = Document(path)
    doc_id = os.path.basename(path).replace(".docx", "")
    blocks = []
    findings = []
    summary_table = None

    for block in doc.element.body:
        tag = block.tag.split("}")[-1]

        if tag == "p":
            p = Paragraph(block, doc)
            text = p.text.strip()
            if text:
                blocks.append(text)

        elif tag == "tbl":
            table = Table(block, doc)

            if _is_finding_table(table):
                num  = int(table.rows[0].cells[0].text.strip())
                cell = table.rows[0].cells[1].text.strip()
                finding = _parse_finding_cell(num, cell)
                # Use per-document URL if available, else fall back to legacy dict
                doc_url = FINDING_URLS_BY_DOC.get((doc_id, num))
                if doc_url:
                    finding["sourceUrl"] = doc_url
                findings.append(finding)
                blocks.append(cell)   # keep for full-text search

            elif _is_summary_table(table):
                rows = [[c.text.strip() for c in row.cells] for row in table.rows]
                summary_table = {"headers": rows[0], "rows": rows[1:]}
                for row in table.rows:
                    for cell in row.cells:
                        t = cell.text.strip()
                        if t:
                            blocks.append(t)

            else:
                for row in table.rows:
                    for cell in row.cells:
                        t = cell.text.strip()
                        if t:
                            blocks.append(t)

    full_text = "\n\n".join(blocks)
    title   = blocks[0] if blocks else os.path.basename(path)
    snippet = " ".join(blocks[1:3])[:300] if len(blocks) > 1 else ""

    findings.sort(key=lambda f: f["num"])

    return {
        "title":        title,
        "snippet":      snippet,
        "fullText":     full_text,
        "findings":     findings,
        "summaryTable": summary_table,
    }


# ── 3a. Markdown extractor ────────────────────────────────────────────────────

def extract_md(path: str) -> dict:
    """
    Parse a markdown briefing file into the same structure as extract_docx().
    Sections become individual findings keyed by their ## heading.
    """
    with open(path, encoding="utf-8") as f:
        text = f.read()

    lines = text.splitlines()
    title = ""
    snippet = ""
    findings = []
    full_text = text

    # Extract H1 title
    for line in lines:
        if line.startswith("# "):
            title = line[2:].strip()
            break

    # Split by ## headings to extract sections as findings
    sections = re.split(r'\n## ', text)
    finding_num = 0
    intro_done = False
    for section in sections:
        section = section.strip()
        if not section:
            continue
        sec_lines = section.splitlines()
        heading = sec_lines[0].lstrip("# ").strip()

        # Skip the document title section and metadata sections
        if heading.startswith("# ") or heading in ("Overview", "Summary: Key Actions for Seniors Living Alone"):
            if not intro_done:
                snippet = " ".join(sec_lines[1:3])[:300]
                intro_done = True
            continue

        # Skip the top-level title (first section before any ##)
        if heading == title or heading.startswith("Nutrition Science Briefing"):
            intro_done = True
            snippet = " ".join(sec_lines[1:3])[:300]
            continue

        # Each ## section is a finding
        finding_num += 1
        body_lines = sec_lines[1:]
        body_text  = "\n".join(body_lines).strip()

        # Extract practical tip paragraph
        tip_match = re.search(r'\*\*Practical tip[^\*]*\*\*[:\s]*(.*?)(?=\*\*|$)', body_text, re.DOTALL | re.IGNORECASE)
        tips = []
        if tip_match:
            tip_text = tip_match.group(1).strip().rstrip("*").strip()
            tips = [t.strip() for t in tip_text.split(". ") if t.strip()]

        # Summary = first non-empty paragraph before the practical tip line
        summary_lines = []
        for bl in body_lines:
            bl = bl.strip()
            if not bl or bl.startswith("*Sources") or bl.startswith("*This report"):
                break
            if re.match(r'\*\*Practical tip', bl, re.IGNORECASE):
                break
            # Strip bold markers
            bl_clean = re.sub(r'\*\*[^*]+\*\*\s*', '', bl).strip()
            if bl_clean:
                summary_lines.append(bl_clean)
        summary = " ".join(summary_lines[:3])[:500]

        findings.append({
            "num":       finding_num,
            "title":     heading,
            "source":    "",
            "sourceUrl": "",
            "summary":   summary,
            "impact":    "",
            "tips":      tips,
        })

    if not title:
        title = os.path.basename(path).replace(".md", "").replace("-", " ").title()
    if not snippet:
        snippet = " ".join(lines[1:4])[:300]

    return {
        "title":        title,
        "snippet":      snippet,
        "fullText":     full_text,
        "findings":     findings,
        "summaryTable": None,
    }


# ── 3a-ii. HTML briefing extractor (briefing-YYYY-MM-DD.html) ──────────────────

class _Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent = tag, dict(attrs), parent
        self.children = []  # _Node or str

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def text(self) -> str:
        parts = [c if isinstance(c, str) else c.text() for c in self.children]
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def find_all(self, pred):
        for c in self.children:
            if isinstance(c, _Node):
                if pred(c):
                    yield c
                yield from c.find_all(pred)

    def find(self, pred):
        return next(self.find_all(pred), None)


class _TreeBuilder(HTMLParser):
    VOID = {"br", "img", "meta", "link", "hr", "input", "source", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = _Node("root", [])

    def handle_starttag(self, tag, attrs):
        node = _Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in self.VOID:
            self.cur = node

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def _existing_snippets() -> dict:
    """Hand-written snippets already in index.json, keyed by filename."""
    try:
        with open(os.path.join(ARCHIVE_DIR, "index.json"), encoding="utf-8") as f:
            return {e["filename"]: e.get("snippet", "") for e in json.load(f).get("entries", [])}
    except (OSError, ValueError):
        return {}


def extract_html(path: str, curated_snippet: str = "") -> dict:
    """
    Parse a published weekly briefing page into the same structure as extract_docx().
    Numbered <h2> headings inside .briefing-body become findings.
    """
    builder = _TreeBuilder()
    with open(path, encoding="utf-8") as f:
        builder.feed(f.read())
    root = builder.root

    date_node = root.find(lambda n: "page-date" in n.classes)
    page_date = date_node.text() if date_node else ""
    title = f"Nutrition Briefing — {page_date}" if page_date else ""

    body = root.find(lambda n: "briefing-body" in n.classes)
    findings, current, in_tips = [], None, False
    for node in (c for c in (body.children if body else []) if isinstance(c, _Node)):
        text = node.text()
        if node.tag == "h2":
            m = re.match(r"(?:Finding\s+)?(\d+)[.:]\s*(.+)", text)  # "1. Title" or "Finding 1: Title"
            in_tips = False
            if m:
                current = {"num": int(m.group(1)), "title": m.group(2), "source": "",
                           "sourceUrl": "", "summary": "", "impact": "", "tips": []}
                findings.append(current)
            else:
                current = None  # Overview / Summary sections are not findings
            continue
        if current is None:
            continue
        if "finding-sources" in node.classes:
            links = list(node.find_all(lambda n: n.tag == "a"))
            current["source"] = "; ".join(a.text() for a in links)
            current["sourceUrl"] = links[0].attrs.get("href", "") if links else ""
        elif node.tag == "p":
            m = re.match(r"Practical tips?:\s*(.*)", text, re.IGNORECASE)
            if m:
                in_tips = True
                if m.group(1):
                    current["tips"].append(m.group(1))
            elif not text.startswith("Sources:"):
                in_tips = False
                current["summary"] = (current["summary"] + " " + text).strip()
        elif node.tag in ("ul", "ol"):
            items = [li.text() for li in node.find_all(lambda n: n.tag == "li")]
            if in_tips:
                current["tips"].extend(items)
            else:
                current["summary"] = (current["summary"] + " " + " ".join(items)).strip()

    summary_table = None
    table = root.find(lambda n: n.tag == "table" and "summary-table" in n.classes)
    if table:
        headers = [th.text() for th in table.find_all(lambda n: n.tag == "th")]
        rows = [[td.text() for td in tr.find_all(lambda n: n.tag == "td")]
                for tr in table.find_all(lambda n: n.tag == "tr")]
        summary_table = {"headers": headers, "rows": [r for r in rows if r]}

    full_text = "\n".join(filter(None, [
        title,
        body.text() if body else "",
        table.text() if table else "",
    ]))
    snippet = curated_snippet or "; ".join(f["title"] for f in findings[:4])

    if not title:
        title = os.path.basename(path).replace(".html", "").replace("-", " ").title()

    return {
        "title":        title,
        "snippet":      snippet,
        "fullText":     full_text,
        "findings":     findings,
        "summaryTable": summary_table,
    }


# ── 3b. Build entry list ──────────────────────────────────────────────────────

def _date_from_filename(fname: str) -> str:
    """Try to extract YYYY-MM-DD from filename, else fall back to mtime."""
    m = re.search(r'(\d{4}-\d{2}-\d{2})', fname)
    if m:
        return m.group(1)
    # e.g. "Senior_Nutrition_Briefing_3_April_2026" or "..._April_2026" (no day → 1st)
    m = re.search(r'(?:(\d{1,2})_)?([A-Za-z]+)_(\d{4})', fname)
    if m:
        try:
            return datetime.strptime(f"{m.group(1) or 1} {m.group(2)} {m.group(3)}", "%d %B %Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def build_entries() -> list:
    entries = []
    # .docx/.md briefings from this folder, weekly HTML briefings from ../web/
    archive_files = sorted(
        (f, os.path.join(ARCHIVE_DIR, f)) for f in os.listdir(ARCHIVE_DIR)
        if (f.endswith(".docx") or f.endswith(".md")) and not f.startswith("~")
    )
    archive_files += sorted(
        (f, os.path.join(WEB_DIR, f)) for f in os.listdir(WEB_DIR)
        if re.fullmatch(BRIEFING_RE, f)
    )
    curated = _existing_snippets()
    for fname, fpath in archive_files:
        mtime = os.path.getmtime(fpath)
        date_from_name = _date_from_filename(fname)
        date_str = date_from_name or datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
        try:
            if fname.endswith(".docx"):
                data = extract_docx(fpath)
                file_id = fname.replace(".docx", "").replace(" ", "_")
            elif fname.endswith(".html"):
                data = extract_html(fpath, curated.get(fname, ""))
                file_id = fname.replace(".html", "")
            else:
                data = extract_md(fpath)
                file_id = fname.replace(".md", "").replace(" ", "_")
            entry = {
                "id":       file_id,
                "filename": fname,
                "date":     date_str,
                **data,
            }
            entries.append(entry)
            print(f"  ✓  {fname}  ({len(data['findings'])} findings)")
        except Exception as exc:
            print(f"  ✗  {fname} — skipped ({exc})")

    entries.sort(key=lambda e: e["date"], reverse=True)
    return entries


# ── 4. Write index.json ───────────────────────────────────────────────────────

def write_index(entries: list) -> None:
    index = {
        "generated": datetime.now().isoformat(),
        "count":     len(entries),
        "entries":   entries,
    }
    with open(os.path.join(ARCHIVE_DIR, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)


# ── 5. HTML template ──────────────────────────────────────────────────────────

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Summary Archive — SoloNutrition</title>
  <link rel="icon" href="brand/favicon.ico" sizes="any" />
  <link rel="icon" href="brand/favicon.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="brand/apple-touch-icon-180.png" />
  <meta name="theme-color" content="#FAF0E0" />
  <meta property="og:image" content="brand/solonutrition-og-share-1200x630.png" />
  <meta property="og:title" content="SoloNutrition — Eating well, just for you" />
  <meta property="og:description" content="Plain-language summaries of the latest nutrition science, for life after 75." />
  <style>
    /* SoloNutrition Brand Kit v2.0 (October 2026) — branding/SoloNutrition-Brand-Kit/06-tokens/tokens.css
       Ten brand colours only (+ White for contained cards/forms). */
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{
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
      --tracking:  0.14em;
      --radius-sm: 8px;
      --radius-md: 14px;
      --radius:    20px;
      --gutter:    clamp(16px, 4vw, 56px);
    }}
    html {{ font-size: 16px; }}
    body {{
      font-family: var(--font);
      font-size: 16px;
      line-height: 1.6;
      color: var(--sn-sienna);
      background: var(--sn-parchment);
      min-height: 100vh;
    }}
    a {{ color: var(--sn-chestnut); text-decoration: none; }}
    a:hover {{ color: var(--sn-terracotta); text-decoration: underline; }}
    a:focus-visible, button:focus-visible, input:focus-visible {{
      outline: 3px solid var(--sn-honey);
      outline-offset: 2px;
    }}

    /* ── Header (Brand Kit 07-components/header.html) ── */
    .site-header {{
      position: sticky; top: 0; z-index: 50;
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
      min-height: 78px;
      padding: 12px var(--gutter);
      background: rgba(250, 240, 224, 0.95);
      backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}
    .brand img {{ display: block; width: 300px; max-width: 100%; height: auto; }}
    .site-header nav {{ display: flex; gap: 6px; }}
    .site-header nav a {{
      color: var(--sn-midnight-oak); border-radius: var(--radius-sm);
      padding: 9px 12px; font-size: 15px; font-weight: 700;
    }}
    .site-header nav a:hover {{ background: var(--sn-warm-cream); color: var(--sn-terracotta); text-decoration: none; }}

    /* ── Layout & page header ── */
    .container {{ max-width: 980px; margin: 0 auto; padding: 44px var(--gutter); }}
    .eyebrow {{
      font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
      text-transform: uppercase; color: var(--sn-terracotta); margin-bottom: 8px;
    }}
    .page-title {{
      font-size: clamp(32px, 4vw, 40px); font-weight: 800; color: var(--sn-sage);
      line-height: 1.15; letter-spacing: -0.02em; margin-bottom: 10px;
    }}
    .page-intro {{ font-size: 17px; color: var(--sn-sienna); }}
    .page-divider {{
      height: 3px; border-radius: 2px; margin: 20px 0 28px;
      background: linear-gradient(90deg, var(--sn-terracotta) 0%, var(--sn-warm-amber) 60%, transparent 100%);
    }}
    .meta {{ font-size: 14px; color: var(--sn-sienna); margin-bottom: 18px; }}

    /* ── Search ── */
    .search-wrap {{
      background: var(--sn-white);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 18px 22px;
      margin-bottom: 24px;
      display: flex; gap: 12px; align-items: center; flex-wrap: wrap;
    }}
    .search-wrap label {{
      font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
      text-transform: uppercase; color: var(--sn-terracotta); white-space: nowrap;
    }}
    #searchInput {{
      flex: 1; min-width: 220px;
      font: 17px var(--font);
      color: var(--sn-midnight-oak);
      padding: 12px 16px;
      background: var(--sn-white);
      border: 1.5px solid var(--border);
      border-radius: var(--radius-md);
      outline: none;
      transition: border-color .15s;
    }}
    #searchInput::placeholder {{ color: var(--sn-sienna); opacity: .8; }}
    #searchInput:focus {{ border-color: var(--sn-warm-amber); }}
    /* Brand Kit secondary button */
    #clearBtn {{
      font: 700 15px/1 var(--font);
      color: var(--sn-terracotta);
      background: transparent;
      border: 1.5px solid var(--sn-warm-amber);
      border-radius: var(--radius-sm);
      padding: 12px 20px;
      cursor: pointer;
    }}
    #clearBtn:hover {{ background: var(--sn-warm-cream); }}
    .stats {{ font-size: 14px; color: var(--sn-sienna); width: 100%; margin-top: 2px; }}

    /* ── Briefing card ── */
    #cardList {{ display: flex; flex-direction: column; gap: 16px; }}
    .card {{
      background: var(--sn-white);
      border: 1px solid var(--border);
      border-left: 4px solid var(--sn-terracotta);
      border-radius: var(--radius-md);
      overflow: hidden;
      transition: box-shadow .15s, border-color .15s;
    }}
    .card:hover {{ box-shadow: 0 4px 16px rgba(44, 26, 10, 0.1); border-color: var(--sn-warm-amber); }}
    .card-header {{
      padding: 20px 22px 10px;
      display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
      cursor: pointer;
    }}
    .card-header h2 {{ font-size: 18px; font-weight: 700; line-height: 1.3; color: var(--sn-midnight-oak); flex: 1; }}
    .card-date {{
      font-size: 13px; font-weight: 700;
      color: var(--sn-midnight-oak);
      background: var(--sn-warm-cream);
      border-radius: 20px;
      padding: 3px 12px;
      white-space: nowrap;
    }}
    .card-snippet {{ font-size: 15px; line-height: 1.55; color: var(--sn-sienna); padding: 0 22px 10px; }}
    .toggle-btn {{
      display: flex; align-items: center; gap: 6px;
      margin: 0 22px 16px;
      font: 700 15px var(--font);
      color: var(--sn-chestnut);
      cursor: pointer; background: none; border: none; padding: 0;
    }}
    .toggle-btn:hover {{ color: var(--sn-terracotta); text-decoration: underline; }}
    .card-body {{ display: none; padding: 0 22px 28px; border-top: 1px solid var(--border); }}
    .card-body.visible {{ display: block; }}

    /* ── Intro prose block (non-finding paragraphs) ── */
    .intro-block {{ font-size: 16px; color: var(--sn-sienna); margin: 18px 0 10px; }}

    /* ── Individual finding ── */
    .finding {{
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      margin-top: 16px;
      overflow: hidden;
    }}
    .finding-header {{
      background: rgba(245, 212, 160, 0.45);
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
    }}
    .finding-title {{ font-size: 17px; font-weight: 700; line-height: 1.3; color: var(--sn-midnight-oak); }}
    .finding-source {{ font-size: 14px; color: var(--sn-sienna); margin-top: 4px; }}
    .finding-source a {{ color: var(--sn-chestnut); font-weight: 700; }}
    .finding-body {{ padding: 14px 16px; }}
    .finding-summary, .finding-impact {{ font-size: 16px; line-height: 1.65; margin-bottom: 12px; }}
    .finding-section-head {{
      font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
      text-transform: uppercase; color: var(--sn-terracotta);
      margin: 14px 0 6px;
    }}
    .finding-tips {{ margin: 0; padding-left: 22px; font-size: 16px; }}
    .finding-tips li {{ margin-bottom: 6px; }}
    .fulltext {{
      white-space: pre-wrap; font: 16px/1.7 var(--font); color: var(--sn-sienna);
      background: var(--sn-parchment); padding: 16px; border-radius: var(--radius-sm);
      margin-top: 14px; max-height: 520px; overflow-y: auto;
    }}

    /* ── Quick Reference Summary table ── */
    .summary-section {{ margin-top: 26px; padding-top: 18px; border-top: 1px solid var(--border); }}
    .summary-section h3 {{ font-size: 18px; font-weight: 700; color: var(--sn-midnight-oak); margin-bottom: 12px; }}
    .summary-table-wrap {{ overflow-x: auto; }}
    .summary-table {{
      width: 100%;
      border-collapse: separate; border-spacing: 0;
      font-size: 15px;
      background: var(--sn-white);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      overflow: hidden;
    }}
    .summary-table th {{
      background: var(--sn-midnight-oak);
      color: var(--sn-parchment);
      padding: 11px 14px;
      text-align: left;
      font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
      white-space: nowrap;
    }}
    .summary-table td {{
      padding: 11px 14px;
      border-bottom: 1px solid var(--border);
      vertical-align: top; line-height: 1.5;
      color: var(--sn-sienna);
    }}
    .summary-table td:first-child {{ font-weight: 700; color: var(--sn-midnight-oak); }}
    .summary-table tr:nth-child(even) td {{ background: rgba(250, 240, 224, 0.6); }}
    .summary-table tr:last-child td {{ border-bottom: none; }}
    /* Priority: Midnight oak text on warm fills keeps AA contrast */
    .priority-veryhigh, .priority-high, .priority-moderate {{ font-weight: 700; color: var(--sn-midnight-oak) !important; }}
    .summary-table tr td.priority-veryhigh {{ background: rgba(232, 168, 90, 0.55); }}
    .summary-table tr td.priority-high     {{ background: rgba(245, 212, 160, 0.75); }}
    .summary-table tr td.priority-moderate {{ background: rgba(245, 212, 160, 0.35); }}

    mark {{ background: var(--sn-honey); color: var(--sn-midnight-oak); border-radius: 2px; padding: 0 2px; }}
    .empty {{ text-align: center; padding: 60px 20px; color: var(--sn-sienna); font-size: 17px; }}
    .archive-note {{ font-size: 14px; color: var(--sn-sienna); margin-top: 32px; }}
    .archive-note code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px;
      background: var(--sn-warm-cream); color: var(--sn-midnight-oak); padding: 1px 6px; border-radius: 4px;
    }}

    /* ── Footer (Brand Kit 07-components/footer.html) ── */
    .solo-footer {{
      display: grid;
      grid-template-columns: minmax(200px, 300px) minmax(200px, 1fr) auto;
      align-items: center; gap: 24px;
      padding: 32px var(--gutter);
      background: var(--sn-parchment);
      color: var(--sn-sienna);
      border-top: 1px solid var(--border);
    }}
    .solo-footer__brand {{ display: block; width: 100%; max-width: 300px; }}
    .solo-footer__brand img {{ display: block; width: 100%; height: auto; }}
    .solo-footer__tagline {{ text-align: center; font-size: 15px; line-height: 1.5; }}
    .solo-footer__contact {{ display: grid; justify-items: end; gap: 6px; font-size: 14px; }}
    .solo-footer__contact a {{ color: var(--sn-chestnut); font-weight: 700; }}
    .solo-footer__legal {{ grid-column: 1 / -1; color: var(--sn-chestnut); font-size: 13px; line-height: 1.5; }}

    @media (max-width: 900px) {{
      .site-header nav {{ display: none; }}
      .brand img {{ width: 240px; }}
      .solo-footer {{ grid-template-columns: 1fr; row-gap: 16px; }}
      .solo-footer__tagline {{ text-align: left; }}
      .solo-footer__contact {{ justify-items: start; }}
      .solo-footer__legal {{ grid-column: auto; }}
    }}
    @media (max-width: 600px) {{
      .container {{ padding: 28px 16px; }}
      .search-wrap {{ padding: 14px; }}
      .card-header {{ flex-direction: column; }}
    }}
  </style>
</head>
<body>

<header class="site-header">
  <a class="brand" href="index.html" aria-label="SoloNutrition — Summary Archive">
    <img src="brand/solonutrition-header-logo.svg" alt="SoloNutrition — Eating well, just for you" width="396" height="85" />
  </a>
  <nav aria-label="Archive navigation">
    <a href="../web/briefing-{latest}.html">Latest briefing</a>
    <a href="../web/sources.html">Sources Summaries</a>
    <a href="../web/sources-database.html">Full Sources List</a>
  </nav>
</header>

<main class="container">
  <div class="eyebrow">Summary Archive</div>
  <h1 class="page-title">Every briefing, in one place</h1>
  <p class="page-intro">Nutrition research briefings for people living independently after 75 — search by keyword, topic or date.</p>
  <div class="page-divider"></div>

  <p class="meta">Archive last updated: {generated} &nbsp;|&nbsp; {count} briefing(s)</p>

  <div class="search-wrap">
    <label for="searchInput">Search</label>
    <input type="text" id="searchInput" placeholder="Search by keyword, topic, or date&#8230;" autocomplete="off" />
    <button id="clearBtn">Clear</button>
    <div class="stats" id="stats"></div>
  </div>

  <div id="cardList"></div>

  <p class="archive-note">
    Weekly briefings are read from the site folder (<code>web/briefing-YYYY-MM-DD.html</code>); older <code>.docx</code> and <code>.md</code> briefings live in the <code>summary-archive</code> folder.
    After adding a briefing, run <code>python3 update-archive.py</code> to update this page.
  </p>
</main>

<footer class="solo-footer">
  <a class="solo-footer__brand" href="index.html" aria-label="SoloNutrition — Summary Archive">
    <img src="brand/solonutrition-footer-logo.svg" alt="SoloNutrition — Eating well, just for you" width="300" height="64" />
  </a>
  <p class="solo-footer__tagline">Warm, practical nutrition guidance for living well after 75.</p>
  <div class="solo-footer__contact">
    <a href="mailto:solon@dosolonutrition.com">solon@dosolonutrition.com</a>
  </div>
  <small class="solo-footer__legal">© 2026 SoloNutrition. Educational information only and is not a substitute for professional medical advice.</small>
</footer>

<script>
  const ALL_ENTRIES = {entries_json};

  // ── Helpers ──────────────────────────────────────────────────────────────
  function esc(s) {{
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  }}
  function hi(text, q) {{
    if (!q) return esc(text);
    const re = new RegExp(q.replace(/[.*+?^${{}}()|[\\]\\\\]/g,'\\\\$&'), 'gi');
    return esc(text).replace(re, m => '<mark>'+m+'</mark>');
  }}

  // ── Priority colouring ────────────────────────────────────────────────────
  function priorityClass(text) {{
    const t = text.toLowerCase();
    if (t.includes('very high')) return 'priority-veryhigh';
    if (t.includes('high'))      return 'priority-high';
    if (t.includes('moderate'))  return 'priority-moderate';
    return '';
  }}

  // ── Render one finding block ──────────────────────────────────────────────
  function buildFinding(f, q) {{
    const sourceLink = f.sourceUrl
      ? `<a href="${{esc(f.sourceUrl)}}" target="_blank" rel="noopener">${{hi(f.source, q)}}</a>`
      : hi(f.source, q);

    const tipsHtml = f.tips && f.tips.length
      ? `<p class="finding-section-head">Practical Tips</p>
         <ul class="finding-tips">${{f.tips.map(t => `<li>${{hi(t,q)}}</li>`).join('')}}</ul>`
      : '';

    return `
      <div class="finding">
        <div class="finding-header">
          <div class="finding-title">${{hi(f.num + '. ' + f.title, q)}}</div>
          ${{f.source ? `<div class="finding-source">Source: ${{sourceLink}}</div>` : ''}}
        </div>
        <div class="finding-body">
          ${{f.summary ? `<p class="finding-summary">${{hi(f.summary, q)}}</p>` : ''}}
          ${{f.impact  ? `<p class="finding-section-head">Impact on Seniors 75+</p>
                          <p class="finding-impact">${{hi(f.impact, q)}}</p>` : ''}}
          ${{tipsHtml}}
        </div>
      </div>`;
  }}

  // ── Quick Reference Summary table ─────────────────────────────────────────
  function buildSummaryTable(st, q) {{
    if (!st || !st.rows.length) return '';
    const ths = st.headers.map(h => `<th>${{hi(h,q)}}</th>`).join('');
    const trs = st.rows.map(row => {{
      const tds = row.map((cell, i) => {{
        const cls = (i === st.headers.length - 1) ? priorityClass(cell) : '';
        return `<td${{cls ? ` class="${{cls}}"`:''}}>${{hi(cell,q)}}</td>`;
      }}).join('');
      return `<tr>${{tds}}</tr>`;
    }}).join('');
    return `
      <div class="summary-section">
        <h3>Quick Reference Summary</h3>
        <div class="summary-table-wrap">
          <table class="summary-table">
            <thead><tr>${{ths}}</tr></thead>
            <tbody>${{trs}}</tbody>
          </table>
        </div>
      </div>`;
  }}

  // ── Full card ─────────────────────────────────────────────────────────────
  function buildCard(e, q) {{
    const cid = 'card-' + e.id;
    const findingsHtml = e.findings && e.findings.length
      ? e.findings.map(f => buildFinding(f, q)).join('')
      : `<pre class="fulltext">${{hi(e.fullText,q)}}</pre>`;

    return `
      <div class="card" id="${{cid}}">
        <div class="card-header" onclick="toggleBody('${{cid}}')">
          <h2>${{hi(e.title,q)}}</h2>
          <span class="card-date">${{e.date}}</span>
        </div>
        <div class="card-snippet">${{hi(e.snippet,q)}}</div>
        <button class="toggle-btn" id="btn-${{cid}}" onclick="toggleBody('${{cid}}')">
          <span class="arrow">&#9658;</span> <span class="toggle-label">Read full briefing</span>
        </button>
        <div class="card-body" id="body-${{cid}}">
          ${{findingsHtml}}
          ${{buildSummaryTable(e.summaryTable, q)}}
        </div>
      </div>`;
  }}

  function toggleBody(cid) {{
    const body = document.getElementById('body-' + cid);
    const btn  = document.getElementById('btn-'  + cid);
    if (!body) return;
    body.classList.toggle('visible');
    const open = body.classList.contains('visible');
    btn.querySelector('.arrow').innerHTML = open ? '&#9660;' : '&#9658;';
    btn.querySelector('.toggle-label').textContent = open ? 'Collapse briefing' : 'Read full briefing';
  }}

  // ── Render list ───────────────────────────────────────────────────────────
  function render(entries, q) {{
    const list = document.getElementById('cardList');
    if (!entries.length) {{
      list.innerHTML = `<div class="empty">No briefings match "<strong>${{esc(q||'')}}</strong>".<br/>Try a different keyword.</div>`;
      return;
    }}
    list.innerHTML = entries.map(e => buildCard(e, q)).join('');
  }}

  function updateStats(shown, total) {{
    document.getElementById('stats').textContent =
      shown === total
        ? `${{total}} briefing${{total!==1?'s':''}} in archive`
        : `Showing ${{shown}} of ${{total}} briefing${{total!==1?'s':''}}`;
  }}

  // ── Search ────────────────────────────────────────────────────────────────
  let timer;
  document.getElementById('searchInput').addEventListener('input', function () {{
    clearTimeout(timer);
    timer = setTimeout(() => {{
      const q = this.value.trim();
      if (!q) {{
        render(ALL_ENTRIES); updateStats(ALL_ENTRIES.length, ALL_ENTRIES.length); return;
      }}
      const ql = q.toLowerCase();
      const filtered = ALL_ENTRIES.filter(e =>
        e.title.toLowerCase().includes(ql) ||
        e.fullText.toLowerCase().includes(ql) ||
        e.date.includes(ql)
      );
      render(filtered, q);
      updateStats(filtered.length, ALL_ENTRIES.length);
    }}, 200);
  }});

  document.getElementById('clearBtn').addEventListener('click', () => {{
    document.getElementById('searchInput').value = '';
    render(ALL_ENTRIES);
    updateStats(ALL_ENTRIES.length, ALL_ENTRIES.length);
  }});

  render(ALL_ENTRIES);
  updateStats(ALL_ENTRIES.length, ALL_ENTRIES.length);
</script>
</body>
</html>
"""


def write_html(entries: list) -> None:
    entries_json = json.dumps(entries, ensure_ascii=False, indent=2)
    generated    = datetime.now().strftime("%d %B %Y, %H:%M")
    count        = len(entries)
    briefing_pages = sorted(f for f in os.listdir(WEB_DIR) if re.fullmatch(BRIEFING_RE, f))
    latest       = briefing_pages[-1][len("briefing-"):-len(".html")] if briefing_pages else ""
    html = HTML_TEMPLATE.format(
        entries_json=entries_json,
        generated=generated,
        count=count,
        latest=latest,
    )
    with open(os.path.join(ARCHIVE_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("Scanning for .docx, .md and briefing .html files…")
    entries = build_entries()

    if not entries:
        print("No briefing files found. Add briefing files to this folder and try again.")
        return

    write_index(entries)
    write_html(entries)

    print(f"\nDone — {len(entries)} document(s) indexed.")
    print("  • index.json  updated")
    print("  • index.html  updated (open in any browser)")


if __name__ == "__main__":
    main()
