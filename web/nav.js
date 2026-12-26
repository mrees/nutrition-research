/* SoloNutrition — shared navigation */
const SN_NAV = {
  briefings: [
    { id: "2026-12-27", date: "27 December 2026", short: "27 Dec", file: "briefing-2026-12-27.html", title: "Nutrition Briefing — 27 December 2026" },
    { id: "2026-12-20", date: "20 December 2026", short: "20 Dec", file: "briefing-2026-12-20.html", title: "Nutrition Briefing — 20 December 2026" },
    { id: "2026-12-13", date: "13 December 2026", short: "13 Dec", file: "briefing-2026-12-13.html", title: "Nutrition Briefing — 13 December 2026" },
    { id: "2026-12-06", date: "6 December 2026", short: "6 Dec", file: "briefing-2026-12-06.html", title: "Nutrition Briefing — 6 December 2026" },
    { id: "2026-11-29", date: "29 November 2026", short: "29 Nov", file: "briefing-2026-11-29.html", title: "Nutrition Briefing — 29 November 2026" },
    { id: "2026-11-22", date: "22 November 2026", short: "22 Nov", file: "briefing-2026-11-22.html", title: "Nutrition Briefing — 22 November 2026" },
    { id: "2026-11-15", date: "15 November 2026", short: "15 Nov", file: "briefing-2026-11-15.html", title: "Nutrition Briefing — 15 November 2026" },
    { id: "2026-11-08", date: "8 November 2026", short: "8 Nov", file: "briefing-2026-11-08.html", title: "Nutrition Briefing — 8 November 2026" },
    { id: "2026-11-01", date: "1 November 2026", short: "1 Nov", file: "briefing-2026-11-01.html", title: "Nutrition Briefing — 1 November 2026" },
    { id: "2026-10-25", date: "25 October 2026", short: "25 Oct", file: "briefing-2026-10-25.html", title: "Nutrition Briefing — 25 October 2026" },
    { id: "2026-10-18", date: "18 October 2026", short: "18 Oct", file: "briefing-2026-10-18.html", title: "Nutrition Briefing — 18 October 2026" },
    { id: "2026-10-11", date: "11 October 2026", short: "11 Oct", file: "briefing-2026-10-11.html", title: "Nutrition Briefing — 11 October 2026" },
    { id: "2026-10-04", date: "4 October 2026", short: "4 Oct", file: "briefing-2026-10-04.html", title: "Nutrition Briefing — 4 October 2026" },
    { id: "2026-09-27", date: "27 September 2026", short: "27 Sep", file: "briefing-2026-09-27.html", title: "Nutrition Briefing — 27 September 2026" },
    { id: "2026-09-20", date: "20 September 2026", short: "20 Sep", file: "briefing-2026-09-20.html", title: "Nutrition Briefing — 20 September 2026" },
    { id: "2026-09-13", date: "13 September 2026", short: "13 Sep", file: "briefing-2026-09-13.html", title: "Nutrition Briefing — 13 September 2026" },
    { id: "2026-07-26", date: "26 July 2026", short: "26 Jul", file: "briefing-2026-07-26.html", title: "Nutrition Briefing — 26 July 2026" },
    { id: "2026-07-19", date: "19 July 2026", short: "19 Jul", file: "briefing-2026-07-19.html", title: "Nutrition Briefing — 19 July 2026" },
    { id: "2026-07-12", date: "12 July 2026", short: "12 Jul", file: "briefing-2026-07-12.html", title: "Nutrition Briefing — 12 July 2026" },
    { id: "2026-06-28", date: "28 June 2026", short: "28 Jun", file: "briefing-2026-06-28.html", title: "Nutrition Briefing — 28 June 2026" },
    { id: "2026-06-21", date: "21 June 2026", short: "21 Jun", file: "briefing-2026-06-21.html", title: "Nutrition Briefing — 21 June 2026" },
    { id: "2026-06-14", date: "14 June 2026", short: "14 Jun", file: "briefing-2026-06-14.html", title: "Nutrition Briefing — 14 June 2026" },
    { id: "2026-06-07", date: "7 June 2026", short: "7 Jun",   file: "briefing-2026-06-07.html", title: "Nutrition Briefing — 7 June 2026" },
    { id: "2026-05-24", date: "24 May 2026", short: "24 May",  file: "briefing-2026-05-24.html", title: "Nutrition Briefing — 24 May 2026" },
    { id: "2026-05-17", date: "17 May 2026", short: "17 May",  file: "briefing-2026-05-17.html", title: "Nutrition Briefing — 17 May 2026" },
    { id: "2026-05-10", date: "10 May 2026", short: "10 May",  file: "briefing-2026-05-10.html", title: "Nutrition Briefing — 10 May 2026" },
    { id: "2026-05-03", date: "3 May 2026",  short: "3 May",   file: "briefing-2026-05-03.html", title: "Nutrition Briefing — 3 May 2026" },
    { id: "2026-04-26", date: "26 April 2026", short: "26 Apr",  file: "briefing-2026-04-26.html", title: "Nutrition Briefing — 26 April 2026" },
    { id: "2026-04-19", date: "19 April 2026", short: "19 Apr",  file: "briefing-2026-04-19.html", title: "Nutrition Briefing — 19 April 2026" },
    { id: "2026-04-12", date: "12 April 2026", short: "12 Apr",  file: "briefing-2026-04-12.html", title: "Nutrition Briefing — 12 April 2026" },
  ],

  // Approved dark logo (Brand Kit v2.0) — the sidebar is a Midnight oak surface
  logoImg: `<img src="brand/solonutrition-footer-logo-dark.svg" alt="SoloNutrition — Eating well, just for you" width="240" height="51">`,

  footerHTML: `
    <footer class="solo-footer">
      <a class="solo-footer__brand" href="index.html" aria-label="SoloNutrition home">
        <img src="brand/solonutrition-footer-logo.svg" alt="SoloNutrition — Eating well, just for you" width="300" height="64">
      </a>
      <p class="solo-footer__tagline">Warm, practical nutrition guidance for living well after 75.</p>
      <div class="solo-footer__contact">
        <a href="mailto:solon@dosolonutrition.com">solon@dosolonutrition.com</a>
      </div>
      <small class="solo-footer__legal">© 2026 SoloNutrition. Educational information only and is not a substitute for professional medical advice.</small>
    </footer>`,

  render(rootId, activeFile) {
    const root = document.getElementById(rootId);
    if (!root) return;

    const briefingLinks = this.briefings.map(b => {
      const cls = (activeFile === b.file) ? 'nav-link active' : 'nav-link';
      return `<a href="${b.file}" class="${cls}" data-search-text="${b.title.toLowerCase()}">
        <span>${b.date}</span>
        <span class="nav-date">${b.short}</span>
      </a>`;
    }).join('');

    root.innerHTML = `
      <a href="index.html" class="sidebar-brand" aria-label="SoloNutrition home">
        ${this.logoImg}
      </a>
      <div class="sidebar-search">
        <input type="search" id="sidebarSearch" placeholder="Search briefings…" autocomplete="off"/>
      </div>
      <nav class="sidebar-nav">
        <div class="nav-section-label">Navigation</div>
        <a href="index.html" class="${activeFile === 'index.html' ? 'nav-link active' : 'nav-link'}">
          <span>🏠</span> Home
        </a>
        <a href="sources.html" class="${activeFile === 'sources.html' ? 'nav-link active' : 'nav-link'}">
          <span>📚</span> Sources Summaries
        </a>
        <a href="sources-database.html" class="${activeFile === 'sources-database.html' ? 'nav-link active' : 'nav-link'}">
          <span>🗂️</span> Full Sources List
        </a>
        <div class="nav-section-label">Weekly Briefings</div>
        ${briefingLinks}
      </nav>
      <div class="sidebar-footer">
        SoloNutrition Research<br>
        For adults 75+ living alone<br>
        Updated weekly
      </div>
    `;

    // Brand footer at the foot of the main column
    const main = document.querySelector('.main');
    if (main && !main.querySelector('.solo-footer')) {
      main.insertAdjacentHTML('beforeend', this.footerHTML);
    }

    // Menu button for small screens (sidebar is off-canvas below 768px)
    const topbar = document.querySelector('.topbar');
    if (topbar && !topbar.querySelector('.menu-toggle')) {
      topbar.insertAdjacentHTML('afterbegin', '<button type="button" class="menu-toggle" aria-controls="' + rootId + '" aria-expanded="false">Menu</button>');
      const btn = topbar.querySelector('.menu-toggle');
      btn.addEventListener('click', () => {
        const open = root.classList.toggle('open');
        btn.setAttribute('aria-expanded', String(open));
      });
    }

    // Sidebar search filter
    document.getElementById('sidebarSearch').addEventListener('input', function() {
      const q = this.value.toLowerCase().trim();
      root.querySelectorAll('.sidebar-nav .nav-link').forEach(link => {
        const text = (link.dataset.searchText || link.textContent).toLowerCase();
        link.classList.toggle('hidden', q.length > 0 && !text.includes(q));
      });
    });
  }
};
