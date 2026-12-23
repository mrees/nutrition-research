"""
SoloNutrition Sources Database — CRUD Web App
Flask application providing a full CRUD interface with keyword search
for the SoloNutrition sources SQLite database.
"""

import sqlite3
import os
import re
from flask import Flask, request, jsonify, abort

from brand_style import BRAND_CSS, HEAD_TAGS, PAGE_INTRO, SITE_FOOTER, site_header

DB_PATH = os.path.join(os.path.dirname(__file__), 'sources.db')

app = Flask(__name__)


# ─── Database helpers ────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Default rollback journal (no WAL): sources.db lives in OneDrive, and WAL's
    # side files could sync out of step with the main database file.
    return conn


def row_to_dict(row):
    d = dict(row)
    # Convert tips text (bullet lines) to a list for JSON
    tips_raw = d.get('tips', '')
    d['tips'] = [t.lstrip('• ').strip() for t in tips_raw.splitlines() if t.strip()]
    return d


# ─── HTML Template ───────────────────────────────────────────────────────────

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sources Database (editor) — SoloNutrition</title>
%%HEAD_TAGS%%
<style>
%%BRAND_CSS%%

/* ── Editor-only: modal form ── */
.modal-overlay { display: none; position: fixed; inset: 0;
                 background: rgba(44, 26, 10, 0.5); z-index: 1000;
                 align-items: center; justify-content: center; }
.modal-overlay.open { display: flex; }
.modal { background: var(--sn-white); border-radius: var(--radius); padding: 28px 30px;
         width: min(680px, 94vw); max-height: 90vh; overflow-y: auto;
         border-top: 4px solid var(--sn-terracotta);
         box-shadow: 0 12px 40px rgba(44, 26, 10, 0.25); }
.modal h2 { font-size: 22px; font-weight: 700; color: var(--sn-midnight-oak); margin-bottom: 18px; }
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-size: 12px; font-weight: 700; letter-spacing: var(--tracking);
                    text-transform: uppercase; color: var(--sn-terracotta); margin-bottom: 6px; }
.form-group input, .form-group textarea {
  width: 100%; font: 16px/1.5 var(--font); color: var(--sn-midnight-oak);
  padding: 10px 14px; background: var(--sn-white);
  border: 1.5px solid var(--border); border-radius: var(--radius-md); outline: none;
  transition: border-color .15s; }
.form-group input:focus, .form-group textarea:focus { border-color: var(--sn-warm-amber); }
.form-group textarea { min-height: 90px; resize: vertical; }
.modal-actions { display: flex; gap: 10px; justify-content: flex-end; margin-top: 22px; }

/* ── Editor-only: toast ── */
#toast { position: fixed; bottom: 24px; right: 24px;
         background: var(--sn-midnight-oak); color: var(--sn-parchment);
         padding: 12px 22px; border-radius: var(--radius-sm); font-size: 15px; font-weight: 700;
         opacity: 0; transition: opacity .3s; pointer-events: none; z-index: 2000; }
#toast.show { opacity: 1; }
</style>
</head>
<body id="top">

%%HEADER%%

<main class="container">
%%PAGE_INTRO%%

  <div class="search-panel">
    <label for="search">Search</label>
    <input type="text" id="search" placeholder="Search by keyword, e.g. protein, vitamin D, falls" autocomplete="off">
    <button class="btn btn-secondary" id="clear-search">Clear</button>
    <div id="stats"></div>
  </div>

  <div class="filters" id="date-filters" aria-label="Filter by briefing date"></div>
  <div id="sources-list"></div>
</main>

%%FOOTER%%

<!-- Add / Edit Modal -->
<div class="modal-overlay" id="modal" role="dialog" aria-modal="true">
  <div class="modal">
    <h2 id="modal-title">Add Source</h2>
    <form id="source-form" onsubmit="submitForm(event)">
      <input type="hidden" id="f-id">
      <div class="form-group">
        <label for="f-title">Title *</label>
        <input type="text" id="f-title" required>
      </div>
      <div class="form-group">
        <label for="f-source_asa7">Source (ASA7 format) *</label>
        <input type="text" id="f-source_asa7" required>
      </div>
      <div class="form-group">
        <label for="f-source_url">Source URL *</label>
        <input type="url" id="f-source_url" required>
      </div>
      <div class="form-group">
        <label for="f-briefing_date">Briefing date (YYYY-MM-DD) *</label>
        <input type="text" id="f-briefing_date" required placeholder="2026-04-05">
      </div>
      <div class="form-group">
        <label for="f-source_num">Source number</label>
        <input type="text" id="f-source_num" placeholder="1">
      </div>
      <div class="form-group">
        <label for="f-summary">Summary *</label>
        <textarea id="f-summary" required></textarea>
      </div>
      <div class="form-group">
        <label for="f-impact">Why it matters after 75 *</label>
        <textarea id="f-impact" required></textarea>
      </div>
      <div class="form-group">
        <label for="f-tips">What you can do (one tip per line) *</label>
        <textarea id="f-tips" required style="min-height:110px" placeholder="Tip one&#10;Tip two&#10;Tip three"></textarea>
      </div>
      <div class="modal-actions">
        <button type="button" class="btn btn-secondary" onclick="closeModal()">Cancel</button>
        <button type="submit" class="btn btn-primary" id="form-submit-btn">Save</button>
      </div>
    </form>
  </div>
</div>

<!-- Toast -->
<div id="toast"></div>

<script>
// ── State ──────────────────────────────────────────────────────────────────
let allSources = [];
let filteredSources = [];
let activeDate = '';
let searchTerm = '';

// ── Fetch all sources ─────────────────────────────────────────────────────
async function loadSources() {
  const res = await fetch('/api/sources');
  allSources = await res.json();
  buildDateFilters();
  applyFilters();
}

// ── Date chips ─────────────────────────────────────────────────────────────
function buildDateFilters() {
  const dates = [...new Set(allSources.map(f => f.briefing_date))].sort().reverse();
  const wrap = document.getElementById('date-filters');
  wrap.innerHTML = '';
  const all = document.createElement('button');
  all.className = 'chip active';
  all.textContent = 'All dates';
  all.dataset.date = '';
  all.onclick = () => setDate('');
  wrap.appendChild(all);
  dates.forEach(d => {
    const b = document.createElement('button');
    b.className = 'chip';
    b.textContent = formatDate(d);
    b.dataset.date = d;
    b.onclick = () => setDate(d);
    wrap.appendChild(b);
  });
}

function setDate(d) {
  activeDate = d;
  document.querySelectorAll('.chip').forEach(c =>
    c.classList.toggle('active', c.dataset.date === d));
  applyFilters();
}

function formatDate(s) {
  if (!s) return s;
  const [y,m,d] = s.split('-');
  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  return `${d} ${months[parseInt(m)-1]} ${y}`;
}

// ── Filtering & search ─────────────────────────────────────────────────────
function applyFilters() {
  searchTerm = document.getElementById('search').value.trim().toLowerCase();
  document.getElementById('clear-search').style.display = searchTerm ? '' : 'none';

  filteredSources = allSources.filter(f => {
    if (activeDate && f.briefing_date !== activeDate) return false;
    if (!searchTerm) return true;
    const haystack = [f.title, f.source_asa7, f.summary, f.impact,
                      (f.tips||[]).join(' ')].join(' ').toLowerCase();
    return searchTerm.split(/\s+/).every(w => haystack.includes(w));
  });

  renderList();
}

// ── Rendering ──────────────────────────────────────────────────────────────
function highlight(text) {
  if (!searchTerm) return escHtml(text);
  let result = escHtml(text);
  searchTerm.split(/\s+/).filter(Boolean).forEach(w => {
    const re = new RegExp(`(${escRe(w)})`, 'gi');
    result = result.replace(re, '<mark>$1</mark>');
  });
  return result;
}

function escHtml(s) {
  return String(s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function escRe(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function renderList() {
  const container = document.getElementById('sources-list');
  const stats = document.getElementById('stats');

  stats.textContent = `Showing ${filteredSources.length} of ${allSources.length} sources`;

  if (filteredSources.length === 0) {
    container.innerHTML = '<div class="no-results">No sources match your search.</div>';
    return;
  }

  container.innerHTML = filteredSources.map(f => {
    const tips = (f.tips||[]).map(t =>
      `<li>${highlight(t)}</li>`).join('');
    return `
    <div class="card" id="card-${f.id}">
      <div class="card-header">
        <h2>${highlight(f.title)}</h2>
        <div class="card-actions">
          <button class="btn btn-secondary btn-small" onclick="openEdit(${f.id})">Edit</button>
          <button class="btn btn-quiet btn-small" onclick="deleteSource(${f.id})">Delete</button>
        </div>
      </div>
      <div class="card-meta">
        <span class="badge badge-seq" title="Record number">Rec #${escHtml(String(f.seq || f.id))}</span>
        <span class="badge badge-date">${escHtml(formatDate(f.briefing_date))}</span>
        <span class="badge badge-num">Source #${escHtml(String(f.source_num))}</span>
      </div>
      <div class="card-source">
        <a class="source-link" href="${escHtml(f.source_url)}" target="_blank" rel="noopener noreferrer">${highlight(f.source_asa7 || f.source_url)} &#8599;</a>
      </div>
      <button class="toggle-btn" aria-expanded="false" onclick="toggleDetails(this)">Show details ▾</button>
      <div class="details-body">
        <div class="section-label">Summary</div>
        <p class="summary-text">${highlight(f.summary)}</p>
        <div class="section-label">Why it matters after 75</div>
        <p class="impact-text">${highlight(f.impact)}</p>
        <div class="section-label">What you can do</div>
        <ul class="tips-list">${tips}</ul>
      </div>
    </div>`;
  }).join('');
}

function toggleDetails(btn) {
  const body = btn.nextElementSibling;
  const open = body.style.display === 'block';
  body.style.display = open ? 'none' : 'block';
  btn.textContent = open ? 'Show details ▾' : 'Hide details ▴';
  btn.setAttribute('aria-expanded', String(!open));
}

// ── Modal helpers ──────────────────────────────────────────────────────────
function openAdd() {
  document.getElementById('modal-title').textContent = 'Add Source';
  document.getElementById('form-submit-btn').textContent = 'Add';
  clearForm();
  document.getElementById('modal').classList.add('open');
}

async function openEdit(id) {
  const res = await fetch(`/api/sources/${id}`);
  if (!res.ok) { showToast('Could not load source.'); return; }
  const f = await res.json();
  document.getElementById('modal-title').textContent = 'Edit Source';
  document.getElementById('form-submit-btn').textContent = 'Save Changes';
  document.getElementById('f-id').value = f.id;
  document.getElementById('f-title').value = f.title;
  document.getElementById('f-source_asa7').value = f.source_asa7;
  document.getElementById('f-source_url').value = f.source_url;
  document.getElementById('f-briefing_date').value = f.briefing_date;
  document.getElementById('f-source_num').value = f.source_num;
  document.getElementById('f-summary').value = f.summary;
  document.getElementById('f-impact').value = f.impact;
  document.getElementById('f-tips').value = (f.tips||[]).join('\n');
  document.getElementById('modal').classList.add('open');
}

function closeModal() {
  document.getElementById('modal').classList.remove('open');
}

function clearForm() {
  ['f-id','f-title','f-source_asa7','f-source_url','f-briefing_date',
   'f-source_num','f-summary','f-impact','f-tips'].forEach(id => {
    document.getElementById(id).value = '';
  });
}

// ── CRUD API calls ─────────────────────────────────────────────────────────
async function submitForm(e) {
  e.preventDefault();
  const id = document.getElementById('f-id').value;
  const tips = document.getElementById('f-tips').value
    .split('\n').map(t => t.replace(/^[•\-]\s*/,'').trim()).filter(Boolean);
  const payload = {
    title:        document.getElementById('f-title').value.trim(),
    source_asa7:  document.getElementById('f-source_asa7').value.trim(),
    source_url:   document.getElementById('f-source_url').value.trim(),
    briefing_date:document.getElementById('f-briefing_date').value.trim(),
    source_num:  parseInt(document.getElementById('f-source_num').value)||1,
    summary:      document.getElementById('f-summary').value.trim(),
    impact:       document.getElementById('f-impact').value.trim(),
    tips:         tips,
  };
  const method = id ? 'PUT' : 'POST';
  const url    = id ? `/api/sources/${id}` : '/api/sources';
  const res = await fetch(url, {
    method, headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  if (res.ok) {
    closeModal();
    showToast(id ? 'Source updated.' : 'Source added.');
    await loadSources();
  } else {
    const err = await res.json();
    showToast('Error: ' + (err.error || 'Unknown error'));
  }
}

async function deleteSource(id) {
  if (!confirm('Delete this source? This cannot be undone.')) return;
  const res = await fetch(`/api/sources/${id}`, { method: 'DELETE' });
  if (res.ok) {
    showToast('Source deleted.');
    await loadSources();
  } else {
    showToast('Could not delete source.');
  }
}

// ── Toast ──────────────────────────────────────────────────────────────────
function showToast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 3000);
}

// ── Event wiring ───────────────────────────────────────────────────────────
document.getElementById('search').addEventListener('input', applyFilters);
document.getElementById('clear-search').addEventListener('click', () => {
  document.getElementById('search').value = '';
  applyFilters();
});
document.getElementById('modal').addEventListener('click', e => {
  if (e.target === document.getElementById('modal')) closeModal();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeModal();
});

// ── Boot ───────────────────────────────────────────────────────────────────
loadSources();
</script>
</body>
</html>
"""

HTML = (HTML
        .replace('%%HEAD_TAGS%%', HEAD_TAGS)
        .replace('%%BRAND_CSS%%', BRAND_CSS)
        .replace('%%HEADER%%', site_header('<button class="btn btn-primary" onclick="openAdd()">+ Add source</button>'))
        .replace('%%PAGE_INTRO%%', PAGE_INTRO)
        .replace('%%FOOTER%%', SITE_FOOTER))


# ─── API Routes ──────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return HTML


@app.route('/api/sources', methods=['GET'])
def list_sources():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM sources ORDER BY briefing_date DESC, source_num ASC"
    ).fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])


@app.route('/api/sources/<int:fid>', methods=['GET'])
def get_source(fid):
    conn = get_db()
    row = conn.execute("SELECT * FROM sources WHERE id=?", (fid,)).fetchone()
    conn.close()
    if not row:
        abort(404)
    return jsonify(row_to_dict(row))


@app.route('/api/sources', methods=['POST'])
def create_source():
    data = request.get_json(force=True)
    tips_text = '\n'.join(f'• {t}' for t in data.get('tips', []))
    conn = get_db()
    # Next record number, matching ingest_briefing.py
    next_seq = (conn.execute("SELECT MAX(seq) FROM sources").fetchone()[0] or 0) + 1
    cur = conn.execute(
        """INSERT INTO sources
           (seq, briefing_id, briefing_date, source_num, title,
            source_asa7, source_url, summary, impact, tips)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (
            next_seq,
            data.get('briefing_id') or f"briefing-{data['briefing_date']}",
            data['briefing_date'],
            data.get('source_num', 1),
            data['title'],
            data['source_asa7'],
            data['source_url'],
            data['summary'],
            data['impact'],
            tips_text,
        )
    )
    conn.commit()
    new_id = cur.lastrowid
    row = conn.execute("SELECT * FROM sources WHERE id=?", (new_id,)).fetchone()
    conn.close()
    return jsonify(row_to_dict(row)), 201


@app.route('/api/sources/<int:fid>', methods=['PUT'])
def update_source(fid):
    data = request.get_json(force=True)
    tips_text = '\n'.join(f'• {t}' for t in data.get('tips', []))
    conn = get_db()
    conn.execute(
        """UPDATE sources SET
           briefing_date=?, source_num=?, title=?,
           source_asa7=?, source_url=?, summary=?, impact=?, tips=?,
           updated_at=datetime('now')
           WHERE id=?""",
        (
            data['briefing_date'],
            data.get('source_num', 1),
            data['title'],
            data['source_asa7'],
            data['source_url'],
            data['summary'],
            data['impact'],
            tips_text,
            fid,
        )
    )
    conn.commit()
    row = conn.execute("SELECT * FROM sources WHERE id=?", (fid,)).fetchone()
    conn.close()
    if not row:
        abort(404)
    return jsonify(row_to_dict(row))


@app.route('/api/sources/<int:fid>', methods=['DELETE'])
def delete_source(fid):
    conn = get_db()
    conn.execute("DELETE FROM sources WHERE id=?", (fid,))
    conn.commit()
    conn.close()
    return jsonify({'deleted': fid})


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    # Local only: the editor has no login, so keep it off the network.
    app.run(host='127.0.0.1', port=5050, debug=False)
