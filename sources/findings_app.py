"""
SoloNutrition Findings Database — CRUD Web App
Flask application providing a full CRUD interface with keyword search
for the SoloNutrition findings SQLite database.
"""

import sqlite3
import os
import re
from flask import Flask, request, jsonify, render_template_string, abort

DB_PATH = os.path.join(os.path.dirname(__file__), 'findings.db')

app = Flask(__name__)


# ─── Database helpers ────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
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
<title>SoloNutrition — Findings Database</title>
<style>
  /* ── Reset & base ── */
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: Georgia, 'Times New Roman', serif; background: #f5f2ec;
         color: #1a1a1a; font-size: 17px; line-height: 1.6; }

  /* ── Layout ── */
  header { background: #2e5f2e; color: #fff; padding: 18px 28px; }
  header h1 { font-size: 1.5rem; font-weight: normal; letter-spacing: 0.03em; }
  header p  { font-size: 0.85rem; opacity: 0.8; margin-top: 3px; }
  .container { max-width: 1100px; margin: 0 auto; padding: 24px 20px 60px; }

  /* ── Toolbar ── */
  .toolbar { display: flex; flex-wrap: wrap; gap: 12px; align-items: center;
             margin-bottom: 22px; }
  .search-wrap { flex: 1; min-width: 220px; position: relative; }
  .search-wrap input { width: 100%; padding: 9px 38px 9px 14px;
    border: 1.5px solid #aaa; border-radius: 6px; font-size: 1rem;
    font-family: inherit; background: #fff; }
  .search-wrap input:focus { outline: none; border-color: #2e5f2e; }
  .clear-btn { position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
    background: none; border: none; font-size: 1.1rem; cursor: pointer;
    color: #888; display: none; }
  .btn { padding: 9px 20px; border-radius: 6px; border: none; cursor: pointer;
         font-family: inherit; font-size: 0.95rem; transition: opacity .15s; }
  .btn:hover { opacity: 0.85; }
  .btn-primary { background: #2e5f2e; color: #fff; }
  .btn-danger  { background: #b53a2f; color: #fff; }
  .btn-edit    { background: #4a7fb5; color: #fff; padding: 5px 13px;
                 font-size: 0.85rem; border-radius: 4px; }
  .btn-del     { background: #b53a2f; color: #fff; padding: 5px 13px;
                 font-size: 0.85rem; border-radius: 4px; }

  /* ── Stats bar ── */
  #stats { font-size: 0.85rem; color: #555; margin-bottom: 18px; }

  /* ── Filter chips ── */
  .filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
  .chip { padding: 4px 14px; border-radius: 20px; border: 1.5px solid #2e5f2e;
          background: #fff; color: #2e5f2e; font-size: 0.82rem; cursor: pointer;
          transition: background .15s; }
  .chip.active, .chip:hover { background: #2e5f2e; color: #fff; }

  /* ── Cards ── */
  #findings-list { display: flex; flex-direction: column; gap: 18px; }
  .card { background: #fff; border-radius: 10px; border: 1px solid #ddd;
          padding: 22px 26px; box-shadow: 0 1px 4px rgba(0,0,0,.07); }
  .card-header { display: flex; justify-content: space-between;
                 align-items: flex-start; gap: 12px; margin-bottom: 10px; }
  .card-header h2 { font-size: 1.1rem; color: #1a3d1a; flex: 1; }
  .card-meta { font-size: 0.8rem; color: #777; margin-bottom: 10px; }
  .card-meta a { color: #2e5f2e; text-decoration: none; }
  .card-meta a:hover { text-decoration: underline; }
  .badge { display: inline-block; padding: 2px 9px; border-radius: 12px;
           background: #e8f5e9; color: #2e5f2e; font-size: 0.75rem;
           margin-right: 6px; }
  .section-label { font-size: 0.78rem; text-transform: uppercase;
                   letter-spacing: 0.08em; color: #888; margin: 12px 0 4px; }
  .summary-text { font-size: 0.93rem; color: #333; }
  .impact-text  { font-size: 0.93rem; color: #1a3d1a; }
  .tips-list { margin: 0; padding: 0; list-style: none; }
  .tips-list li { font-size: 0.88rem; color: #333; padding: 3px 0 3px 18px;
                  position: relative; }
  .tips-list li::before { content: '•'; position: absolute; left: 4px;
                           color: #2e5f2e; }
  .card-actions { display: flex; gap: 8px; flex-shrink: 0; }
  .toggle-details { font-size: 0.82rem; color: #4a7fb5; cursor: pointer;
                    border: none; background: none; font-family: inherit;
                    padding: 0; margin-top: 8px; text-decoration: underline; }
  .details-body { margin-top: 10px; }
  .no-results { text-align: center; padding: 40px; color: #888; font-size: 1rem; }

  /* ── Modal ── */
  .modal-overlay { display: none; position: fixed; inset: 0;
                   background: rgba(0,0,0,.45); z-index: 1000;
                   align-items: center; justify-content: center; }
  .modal-overlay.open { display: flex; }
  .modal { background: #fff; border-radius: 12px; padding: 28px 30px;
           width: min(680px, 94vw); max-height: 90vh; overflow-y: auto;
           box-shadow: 0 8px 32px rgba(0,0,0,.2); }
  .modal h2 { font-size: 1.15rem; color: #1a3d1a; margin-bottom: 18px; }
  .form-group { margin-bottom: 16px; }
  label { display: block; font-size: 0.82rem; text-transform: uppercase;
          letter-spacing: 0.07em; color: #555; margin-bottom: 5px; }
  input[type=text], input[type=url], textarea {
    width: 100%; padding: 9px 12px; border: 1.5px solid #ccc;
    border-radius: 6px; font-family: inherit; font-size: 0.95rem;
    background: #fafafa; }
  input[type=text]:focus, input[type=url]:focus, textarea:focus {
    outline: none; border-color: #2e5f2e; background: #fff; }
  textarea { min-height: 80px; resize: vertical; }
  .modal-actions { display: flex; gap: 10px; justify-content: flex-end;
                   margin-top: 20px; }
  .modal-close { position: absolute; top: 16px; right: 20px; font-size: 1.4rem;
                 cursor: pointer; color: #777; background: none; border: none; }

  /* ── Highlight ── */
  mark { background: #fff176; border-radius: 2px; padding: 0 1px; }

  /* ── Toast ── */
  #toast { position: fixed; bottom: 24px; right: 24px; background: #2e5f2e;
           color: #fff; padding: 12px 22px; border-radius: 8px;
           font-size: 0.9rem; opacity: 0; transition: opacity .3s;
           pointer-events: none; z-index: 2000; }
  #toast.show { opacity: 1; }
</style>
</head>
<body>

<header>
  <h1>SoloNutrition — Findings Database</h1>
  <p>Nutrition science advances for seniors aged 75 and over</p>
</header>

<div class="container">

  <!-- Toolbar -->
  <div class="toolbar">
    <div class="search-wrap">
      <input type="text" id="search" placeholder="Search findings…" autocomplete="off">
      <button class="clear-btn" id="clear-search" title="Clear">✕</button>
    </div>
    <button class="btn btn-primary" onclick="openAdd()">+ Add Finding</button>
  </div>

  <!-- Date filter chips -->
  <div class="filters" id="date-filters"></div>

  <!-- Stats -->
  <div id="stats"></div>

  <!-- Results list -->
  <div id="findings-list"></div>
</div>

<!-- Add / Edit Modal -->
<div class="modal-overlay" id="modal" role="dialog" aria-modal="true">
  <div class="modal">
    <h2 id="modal-title">Add Finding</h2>
    <form id="finding-form" onsubmit="submitForm(event)">
      <input type="hidden" id="f-id">
      <div class="form-group">
        <label>Title *</label>
        <input type="text" id="f-title" required>
      </div>
      <div class="form-group">
        <label>Source (ASA7 format) *</label>
        <input type="text" id="f-source_asa7" required>
      </div>
      <div class="form-group">
        <label>Source URL *</label>
        <input type="url" id="f-source_url" required>
      </div>
      <div class="form-group">
        <label>Briefing Date (YYYY-MM-DD) *</label>
        <input type="text" id="f-briefing_date" required placeholder="2026-04-05">
      </div>
      <div class="form-group">
        <label>Finding Number</label>
        <input type="text" id="f-finding_num" placeholder="1">
      </div>
      <div class="form-group">
        <label>Summary *</label>
        <textarea id="f-summary" required></textarea>
      </div>
      <div class="form-group">
        <label>Impact on Seniors 75+ *</label>
        <textarea id="f-impact" required></textarea>
      </div>
      <div class="form-group">
        <label>Practical Tips (one per line) *</label>
        <textarea id="f-tips" required style="min-height:110px" placeholder="Tip one&#10;Tip two&#10;Tip three"></textarea>
      </div>
      <div class="modal-actions">
        <button type="button" class="btn" style="background:#eee;color:#333"
                onclick="closeModal()">Cancel</button>
        <button type="submit" class="btn btn-primary" id="form-submit-btn">Save</button>
      </div>
    </form>
  </div>
</div>

<!-- Toast -->
<div id="toast"></div>

<script>
// ── State ──────────────────────────────────────────────────────────────────
let allFindings = [];
let filteredFindings = [];
let activeDate = '';
let searchTerm = '';

// ── Fetch all findings ─────────────────────────────────────────────────────
async function loadFindings() {
  const res = await fetch('/api/findings');
  allFindings = await res.json();
  buildDateFilters();
  applyFilters();
}

// ── Date chips ─────────────────────────────────────────────────────────────
function buildDateFilters() {
  const dates = [...new Set(allFindings.map(f => f.briefing_date))].sort().reverse();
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
  const [y,m,d] = s.split('-');
  return `${d} Apr ${y}`;
}

// ── Filtering & search ─────────────────────────────────────────────────────
function applyFilters() {
  searchTerm = document.getElementById('search').value.trim().toLowerCase();
  document.getElementById('clear-search').style.display = searchTerm ? 'block' : 'none';

  filteredFindings = allFindings.filter(f => {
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
  const container = document.getElementById('findings-list');
  const stats = document.getElementById('stats');

  stats.textContent = `Showing ${filteredFindings.length} of ${allFindings.length} findings`;

  if (filteredFindings.length === 0) {
    container.innerHTML = '<div class="no-results">No findings match your search.</div>';
    return;
  }

  container.innerHTML = filteredFindings.map(f => {
    const tips = (f.tips||[]).map(t =>
      `<li>${highlight(t)}</li>`).join('');
    return `
    <div class="card" id="card-${f.id}">
      <div class="card-header">
        <h2>${highlight(f.title)}</h2>
        <div class="card-actions">
          <button class="btn btn-edit" onclick="openEdit(${f.id})">Edit</button>
          <button class="btn btn-del"  onclick="deleteFinding(${f.id})">Delete</button>
        </div>
      </div>
      <div class="card-meta">
        <span class="badge">${escHtml(f.briefing_date)}</span>
        <span class="badge">Finding #${escHtml(String(f.finding_num))}</span>
        ${highlight(f.source_asa7)}
        &nbsp;—&nbsp;<a href="${escHtml(f.source_url)}" target="_blank" rel="noopener">View source ↗</a>
      </div>
      <button class="toggle-details" onclick="toggleDetails(this)">Show details ▾</button>
      <div class="details-body" style="display:none">
        <div class="section-label">Summary</div>
        <p class="summary-text">${highlight(f.summary)}</p>
        <div class="section-label">Impact on Seniors 75+</div>
        <p class="impact-text">${highlight(f.impact)}</p>
        <div class="section-label">Practical Tips</div>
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
}

// ── Modal helpers ──────────────────────────────────────────────────────────
function openAdd() {
  document.getElementById('modal-title').textContent = 'Add Finding';
  document.getElementById('form-submit-btn').textContent = 'Add';
  clearForm();
  document.getElementById('modal').classList.add('open');
}

async function openEdit(id) {
  const res = await fetch(`/api/findings/${id}`);
  if (!res.ok) { showToast('Could not load finding.'); return; }
  const f = await res.json();
  document.getElementById('modal-title').textContent = 'Edit Finding';
  document.getElementById('form-submit-btn').textContent = 'Save Changes';
  document.getElementById('f-id').value = f.id;
  document.getElementById('f-title').value = f.title;
  document.getElementById('f-source_asa7').value = f.source_asa7;
  document.getElementById('f-source_url').value = f.source_url;
  document.getElementById('f-briefing_date').value = f.briefing_date;
  document.getElementById('f-finding_num').value = f.finding_num;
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
   'f-finding_num','f-summary','f-impact','f-tips'].forEach(id => {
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
    finding_num:  parseInt(document.getElementById('f-finding_num').value)||1,
    summary:      document.getElementById('f-summary').value.trim(),
    impact:       document.getElementById('f-impact').value.trim(),
    tips:         tips,
  };
  const method = id ? 'PUT' : 'POST';
  const url    = id ? `/api/findings/${id}` : '/api/findings';
  const res = await fetch(url, {
    method, headers: {'Content-Type':'application/json'},
    body: JSON.stringify(payload)
  });
  if (res.ok) {
    closeModal();
    showToast(id ? 'Finding updated.' : 'Finding added.');
    await loadFindings();
  } else {
    const err = await res.json();
    showToast('Error: ' + (err.error || 'Unknown error'));
  }
}

async function deleteFinding(id) {
  if (!confirm('Delete this finding? This cannot be undone.')) return;
  const res = await fetch(`/api/findings/${id}`, { method: 'DELETE' });
  if (res.ok) {
    showToast('Finding deleted.');
    await loadFindings();
  } else {
    showToast('Could not delete finding.');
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
loadFindings();
</script>
</body>
</html>
"""


# ─── API Routes ──────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/api/findings', methods=['GET'])
def list_findings():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM findings ORDER BY briefing_date DESC, finding_num ASC"
    ).fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])


@app.route('/api/findings/<int:fid>', methods=['GET'])
def get_finding(fid):
    conn = get_db()
    row = conn.execute("SELECT * FROM findings WHERE id=?", (fid,)).fetchone()
    conn.close()
    if not row:
        abort(404)
    return jsonify(row_to_dict(row))


@app.route('/api/findings', methods=['POST'])
def create_finding():
    data = request.get_json(force=True)
    tips_text = '\n'.join(f'• {t}' for t in data.get('tips', []))
    conn = get_db()
    cur = conn.execute(
        """INSERT INTO findings
           (briefing_id, briefing_date, finding_num, title,
            source_asa7, source_url, summary, impact, tips)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            data.get('briefing_id', 'manual'),
            data['briefing_date'],
            data.get('finding_num', 1),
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
    row = conn.execute("SELECT * FROM findings WHERE id=?", (new_id,)).fetchone()
    conn.close()
    return jsonify(row_to_dict(row)), 201


@app.route('/api/findings/<int:fid>', methods=['PUT'])
def update_finding(fid):
    data = request.get_json(force=True)
    tips_text = '\n'.join(f'• {t}' for t in data.get('tips', []))
    conn = get_db()
    conn.execute(
        """UPDATE findings SET
           briefing_date=?, finding_num=?, title=?,
           source_asa7=?, source_url=?, summary=?, impact=?, tips=?,
           updated_at=datetime('now')
           WHERE id=?""",
        (
            data['briefing_date'],
            data.get('finding_num', 1),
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
    row = conn.execute("SELECT * FROM findings WHERE id=?", (fid,)).fetchone()
    conn.close()
    if not row:
        abort(404)
    return jsonify(row_to_dict(row))


@app.route('/api/findings/<int:fid>', methods=['DELETE'])
def delete_finding(fid):
    conn = get_db()
    conn.execute("DELETE FROM findings WHERE id=?", (fid,))
    conn.commit()
    conn.close()
    return jsonify({'deleted': fid})


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050, debug=False)
