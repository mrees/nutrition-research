# Project guide: how Nutrition-Research works

Checked against the working folder on 23 December 2026.

## Purpose

A weekly, plain-language briefing on new nutrition research for adults over 75, especially those living alone. Each briefing is published on the SoloNutrition website and kept in a searchable archive.

- **Website:** https://nutrition.here.now/nutrition-research/
- **Working folder on the Mac:** `Wave3/nutrition-research`

## What is in the folder

| Item | What it holds |
|---|---|
| `CLAUDE.md` | The weekly workflow, in brief |
| `project_activity_log.md` | A dated record of all work. Add an entry after every session |
| `web/` | The website. The only copy of each weekly briefing is here |
| `sources/` | The sources database (`sources.db`) and the scripts that build its pages |
| `summary-archive/` | The searchable archive index, and the five early Word briefings |
| `branding/SoloNutrition-Brand-Kit/` | Brand kit v2.0. Read its `README.md` first. Do not edit |
| `scripts/` | `publish-site.sh`, which publishes the website from the Mac |
| `backups/` | Dated copies made before each change |

## Weekly steps

1. **Check** that `web/briefing-YYYY-MM-DD.html` does not already exist for this Sunday. If it does, stop.
2. **Back up** the files to be changed, in `backups/YYYY-MM-DD/`.
3. **Research** and choose the findings (see the editorial and brand guide).
4. **Write** `web/briefing-YYYY-MM-DD.html`, using the latest briefing as the template.
5. **Add it to the site:** top of `briefings` in `web/nav.js`; a card at the top of `web/index.html`; the "Newer" link on the previous briefing.
6. **Add the sources:** a card for each in `web/sources.html`, and one record per finding in `sources/sources.db`. Make database changes on a copy, run `pragma integrity_check`, then copy it back.
7. **Rebuild**, in this order:
   - from `sources/`: `python3 -c "import ingest_briefing as ib; ib.regenerate_html()"`
   - from the main folder: `python3 sources/briefing_links.py`
   - from the main folder: `python3 summary-archive/update-archive.py`
8. **Refresh the version number** (`?v=YYYYMMDD`) in every `web/*.html` page and in the `ingest_briefing.py` template, because `nav.js` has changed.
9. **Publish** (below), then **check** the live home page shows the new date.
10. **Log** the work in `project_activity_log.md`.
11. **Store** the new and changed files in this repository. See `CLAUDE.md` for the rules on private details.

Never copy briefing pages into `summary-archive/`. It links to the pages in `web/`.

## Publishing

- The site is hosted on here.now under the slug `awake-poplar-bwh6`.
- Always publish from inside `web/`. Publishing from the main folder causes a `version_conflict` error.
- Claude's scheduled sessions have usually been blocked from reaching here.now (error 403). Publishing then has to run on the Mac itself.
- To publish by hand, open Terminal on the Mac and run:

```
bash scripts/publish-site.sh
```

- The script publishes the site, checks the newest page and adds the result to the activity log.
- A Mac job, `com.solonutrition.publish-site`, was installed on 15 November to run this script every Sunday at 7:30 am. See the weekly task review: it does not appear to be working.
