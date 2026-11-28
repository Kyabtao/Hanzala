# Audit — 22 November 2026

Full audit of the repo, the build and the generated site, re-run after the November 2026 fixes.
The previous audit was 20 September 2026; this one supersedes it.

## Verdict: 🟢 healthy — all checks pass

`python3 check_site.py` → **PASS**. What it checks:

| # | Check | Result |
|---|---|---|
| 1 | `cards.json` / `books.json` schema (unique ids, 6 words per book, required fields on every card/word) | ✅ 56 cards · 8 books |
| 2 | `python3 build_docs.py` runs clean and regenerates `docs/` byte-identically | ✅ |
| 3 | JS syntax of generated `docs/data.js`, `docs/cards.js` and every inline `<script>` block | ✅ |
| 4 | Local link check in the 6 shipped HTML files and `printable/tracker.html` | ✅ all resolve |
| 5 | HTML tag-balance parse of every shipped page | ✅ |
| 6 | Tracker data sanity — 13 milestone rows (92 items) + 10 dīn rows (49 items) + 27 ḥifẓ rows + 18 duʿāʾ rows + 8 routine rows | ✅ |
| 7 | Generated-page sanity — `books.html` (16 sheets / 64 quarter-pages), `cards.html` (exactly 56 cards), `.nojekyll` in `docs/` | ✅ |

## Actual tick-box count: **367**

Milestones 92 + dīn & adab 49 + ḥifẓ 81 + duʿāʾ 18 + 14-day routine grid 120 + revision rota 7.
The page counts them live at render (top bar: "0 / 367") — trust the page, not this table, if you
edit the tracker. (Supersedes the "~400" and the 2026-09 audit's "deen 69 / revision 16", both of
which were stale.)

## Bugs found & fixed in this audit (22 Nov 2026)

1. **Three milestones silently demoted to gold "⚑" notes** — the tracker's milestone render assumed the
   8th item in every row was a *warning*, so **15 m** ("shared attention"), **36 m** ("toilet training
   complete by day") and **60 m** ("ready for Qurʾān reading lessons") were never tickable. The milestone
   data is now an explicit `{age, items, warn}` object per row; all three are milestone tick boxes.
2. **Dead clickable fridge ticks** — `FRIDGE-CHECKLIST.md` renders as `☐` ticks on the Home tab styled
   like buttons, but no handler wired them. They now toggle, persist on this device
   (`hanzala-fridge-v1`), and have a small reset button.
3. **"~400 tick-boxes" claim** — the Print tab said "~400" while the real count is 367, and the 2026-09
   audit quoted wrong sub-counts. The copy now says the page counts them live, and this audit quotes
   the real breakdown.
4. **Generated cards HTML didn't escape card data** — `cat`/`title`/`ar`/`ur`/`en`/`act` were pasted
   raw into both `docs/print/cards.html` and the in-site cards tab (one card already contains a bare
   `&`). Everything is now escaped on both paths.
5. **Tracker notes/dates persisted by DOM index** — `contenteditable` cells were saved/restored by
   their position in the document, so any edit to the tracker layout would silently rebind saved notes
   to wrong cells. All editable cells now have a stable `data-eid` identity (e.g. `m3_note`, `b7_w`).
6. **Jump pills included non-month headings** — the 52-Week Plan tab showed truncated pills for
   "5 September 2026…" and "13 dates to circle…". Only the 12 Month h3s now get pills.
7. **Invalid HTML in the dīn & adab table** — the "Seen on" column had nested `<td>`s (2 hidden tick
   boxes per row that never rendered). The column is now a single date cell per row.
8. **`fetch` crashed the whole boot chain** — an old browser or a blocked request without `fetch` would
   stop the cards, pills, mini-tracker and boot from running. The prayer-times fetch is now guarded.
9. **Dev-time drift** — `docs/` was committed with no check that it matched its sources.
   `check_site.py` runs the build inside itself and reports stale output, so drift is visible on every run.
10. **Prayer city was hardcoded** with no user affordance (only a privacy note) — the Home tab now has a "Change city" control: city + country are saved in localStorage (`hanzala-city-v1`) and prayer times re-fetch with the new city. Defaults unchanged: Delhi, India (Umm al-Qura).
11. **Born date in the age line was hardcoded** ("Born 11 January 2026") — it now derives from `SITE.dob` (the same constant `docs_src/index.html` computes the age from), so it can never silently disagree with the birthday.
12. **No LICENSE / .editorconfig** — `LICENSE` (all rights reserved, matching the privacy posture) and `.editorconfig` (UTF-8, LF, trailing space trimmed, Python 4-space, Markdown hard-breaks preserved) added.
13. **DOB was re-hardcoded in page footers and the checker couldn't see it** — `build_docs.py` printed the books' and cards' cover/footer DOB ("b. 11 Jan 2026") from a second copy of the date instead of the `DOB` constant, and the brand line / `document.title` hardcoded it too. Footers are now derived from `DOB`; brand and `document.title` derive from `SITE.dob`; and `check_site.py` gained **[8] date-of-birth consistency**, which fails the audit if any hand-maintained copy of the DOB (README, FRIDGE-CHECKLIST.md, tracker.html, `docs_src/index.html`) no longer matches `build_docs.py`'s `DOB`.

### How it was verified
`python3 check_site.py` → **PASS**, and the rebuild reproduces `docs/print/books.html` byte-for-byte (footer text unchanged). `docs/print/cards.html` / `printable/cards.html` differ from HEAD only by the earlier `&amp;` escaping, not by the footer refactor.

## Known limitations (by design, not bugs)

- **Google Fonts** load from the internet; offline, system fallbacks are used and Arabic/Urdu still render via the fallback stack in the CSS variables.
- Ticks/typed notes live in **localStorage per device** — deliberate: no account, no server, nothing leaves the device. (One exception: prayer times are fetched from `api.aladhan.com`, which means the city is sent with the request — see README "Privacy by design".)
- `docs/` and `printable/cards.html` / `printable/books.html` are **generated** (build_docs.py). Edit the sources (`.md`, `cards.json`, `books.json`), never the generated files — they are committed only so Pages Option A works. The tracker is hand-maintained (`printable/tracker.html`) and copied by the build.
- Emoji pictures print from the device's emoji font — they vary between Windows/Android/iPhone.
- The birthday/health record pages in the tracker hold handwriting in deleted form in the printout — type the date/height/weight on the fill line before printing, or write by hand.

## Recommended next actions (owner)

1. Deploy: follow `DEPLOY.md` — Option A (30 seconds, Settings → Pages → `/docs`) or Option B (Actions auto-deploy, copy `ops/pages-workflow.yml.example` → `.github/workflows/pages.yml`). The workflow file is intentionally not part of the repo — the owner creates it.
2. Print a test book from `printable/books.html` (start with **My Dīn**) on plain A4 to check your printer's margins.
3. `python3 check_site.py` before every commit; drop future manual changes into `updates/` (see `updates/README.md`).
4. Re-run this audit after Ramaḍān 2027 and after the first tracker pass (milestones usually surprise).
