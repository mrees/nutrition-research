Each time a new briefing document is created, add it to the briefing archive and add each new source to the sources database (`sources/`), then update the HTML interface to the sources database.

## Weekly briefing workflow (one copy of each briefing)

Each weekly briefing page exists in exactly one place: `web/briefing-YYYY-MM-DD.html`. The summary archive (`summary-archive/`) indexes and links to the pages in `web/`. It keeps no copies, so never copy briefing pages, `sources.html`, `sources-database.html`, `nav.js` or `style.css` into it.

1. Write the briefing once, as `web/briefing-YYYY-MM-DD.html`, using a recent briefing as the template. Numbered `<h2>` findings ("1. …"), each with its `finding-sources` links.
2. Add it to the site: an entry at the top of `briefings` in `web/nav.js`, a card at the top of `web/index.html`, and the "Newer" pager link on the previous briefing.
3. Add each new source:
   - a card in `web/sources.html` (Sources Summaries);
   - one record per finding in `sources/sources.db`.
   Then rebuild the sources pages (from `sources/`): `python3 -c "import ingest_briefing as ib; ib.regenerate_html()"`. Markdown briefings can use `python3 sources/ingest_briefing.py <file.md>` instead.
4. Link the sources pages to the briefing's entries: `python3 sources/briefing_links.py`.
5. Add it to the briefing archive: `python3 summary-archive/update-archive.py`. This rebuilds the archive's search index from `web/`; nothing is copied.
6. Publish by pushing to `main` (see below). In the Mac folder, the `solonutrition-deploy` skill can still be used until the move to the cloud is complete.

At the end of every session, log all activities carried out to the activity log at project_activity_log.md (in the top level of the nutrition-research working folder). Each entry must include the date and a brief description of what was done. Remove any duplicate entries before saving.


## Storage in GitHub (public repository)

The repository `mrees/nutrition-research` stores all project assets. After each piece of work, commit every new or changed asset and push it to `main`.

- The repository is **public**. Before committing, remove personal email addresses, passwords, keys and computer paths such as `/Users/...`. `solon@dosolonutrition.com` is the public contact address and may stay.
- Do not commit `backups/`, `.herenow/` or `.claude/settings.local.json`. Git history replaces backups.
- Never copy the Mac versions of `scripts/`, `README.md`, `.gitignore`, `CLAUDE.md` or `docs/` over the ones here: these have been adapted for public use.
- The rebuild steps above run in any cloud session. Install `python-docx` first (`pip install python-docx`).
- Pushing a change in `web/` to `main` publishes the website automatically, through `.github/workflows/publish.yml`. The here.now key is a GitHub secret; never ask for it or write it in a file. Unfinished or trial work belongs on another branch.
- After pushing, check the run (`gh run list`) and the live home page before saying that a briefing is published.
