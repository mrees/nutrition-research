# Weekly task review: 23 December 2026

> **Superseded.** Since 27 December 2026 the weekly task and publishing have run in the cloud. Kept as a record only.

## Summary

The briefings are written every week. The 6, 13 and 20 December briefings had not reached the website; they were published by hand on 23 December and checked on the live page. Automatic publishing still needs attention.

## What was found

| Check | Result |
|---|---|
| "Nutrition briefing" task | On. Runs Sundays at 5:30 am. Last run 20 December, completed. Next run 27 December |
| Briefings written | Every Sunday from 13 September to 20 December |
| Newest briefing on the website | 20 December (it was 29 November before publishing by hand) |
| Written but not published | None |

## Problems, most important first

**1. The website is not being updated automatically.** The scheduled session is usually blocked from here.now, so the Mac job at 7:30 am on Sundays is meant to publish. Its script records every success or failure in the activity log, yet the only entry is from 15 November, the day it was installed. This suggests the job is not running, or cannot reach the OneDrive folder. The Mac's own log, `~/.herenow/publish-site.log`, should show the reason.

**2. There may be two weekly tasks doing the same work.** The activity log describes a second task on the Mac, `weekly-nutrition-briefing`, also on Sundays at about 5:30 am. The log for 29 November shows more than one run, with the later ones stopping because the briefing already existed. The second task could not be seen from here, so please check the scheduled tasks list in the Claude app on the Mac. If they start together, they could change the same files at once. Keep one.

**3. The task's instructions leave out important steps.** They do not mention checking for an existing briefing, avoiding repeated studies, making backups, rebuilding the archive, or checking that the website was updated. Recent runs did most of these, but the instructions should require them.

**4. Two old tasks remain.** "Ai observer weekly" and "Ai observe" are switched off and point to the old, empty folder. They can be deleted.

## Suggested instructions for the "Nutrition briefing" task

Not applied. On 23 December one section was added to the current instructions: storing each week's files in this repository. If the wording below is adopted, keep that section.

---

Prepare this week's SoloNutrition nutrition briefing for adults over 75, especially those living alone.

Working folder: <project folder>

1. Read CLAUDE.md and the end of project_activity_log.md. Use this Sunday's date in Brisbane. If web/briefing-YYYY-MM-DD.html already exists for that date, do not write another: go to step 7.
2. Back up every file you will change to backups/YYYY-MM-DD/before-weekly-briefing/.
3. Search PubMed and journal websites for peer-reviewed studies from recent weeks. Choose up to four significant findings; fewer is acceptable. Prefer trials, systematic reviews and studies that include people over 75. Each needs a direct, free full-text link that opens. Check sources/sources.db and do not repeat a study. If a finding contradicts an earlier briefing, say so.
4. Write web/briefing-YYYY-MM-DD.html in the same format as the latest briefing, using the brand kit in branding/SoloNutrition-Brand-Kit (start with README.md; do not edit it). For each finding give the type of study, number of people, ages, result, main limitation and three to five practical, low-cost tips. Use "linked to" for observational studies. Include the standard medical disclaimer.
5. Add the briefing to the top of web/nav.js and web/index.html, and set the previous briefing's "Newer" link. Add each source to web/sources.html and sources/sources.db (work on a copy, run an integrity check, then copy it back).
6. Rebuild the sources pages, run sources/briefing_links.py, then summary-archive/update-archive.py, as described in CLAUDE.md. Update the ?v= version number in all web pages and the ingest_briefing.py template.
7. Publish web/ to here.now, slug awake-poplar-bwh6, from inside web/. If here.now is blocked, do not keep trying.
8. Open https://nutrition.here.now/nutrition-research/ and note the newest briefing shown.
9. Record the work in project_activity_log.md. Finish with a short message that begins either "Published" or "NOT PUBLISHED", and lists any briefings missing from the website.
