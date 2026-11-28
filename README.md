# Ḥanzalā — growth & deen plan (b. 11 Jan 2026)

Five files, one system. Started 5 September 2026 (age 7 months).

| File | What it is |
|---|---|
| `TOY-AND-STUDY-PLAN.md` | The full plan: toys to buy / skip by age (0–1, 1–2, 2–3, 3–5, 6–10), the Muslim-angle activities for each stage, the avoid-list with reasons, milestone checklists |
| `WEEKLY-PLAN-YEAR1.md` | **Week-by-week, 52 weeks** (Sep 2026 → Aug 2027): āyah of the week, new words (AR/UR/HI), one activity, one toy, one milestone, with your real Hijri dates (Ramaḍān 8 Feb 27, ʿĪd 9–10 Mar, ʿArafah/ʿĪd al-Aḍḥā 15–16 May, 1 Muharram 6 Jun, ʿĀshūrāʾ 15 Jun, Mawlid 15 Aug 27) |
| `SHOPPING-LIST.md` | **Products worth buying, age by age** — search terms that work on Meesho/Amazon/any app, price bands, buy-vs-print verdict. Born from the Meesho "6 Books First Words" set; our printable twin beats it: 8 books, 3 languages |
| `FRIDGE-CHECKLIST.md` | One A4 page for the kitchen — today's tick list + this year's Islamic dates |
| `printable/tracker.html` | **Printable tick-box tracker**: developmental milestones 7→60 months, dīn & adab chart, Juz ʿAmma ḥifẓ table + revision rota, duʿāʾ list, 14-day routine grid, yearly record pages, health log. Ticks save in the browser; print A4 portrait or Save as PDF |
| `printable/cards.html` | **56 printable flashcards** — āyahs, deen words, duʿāʾ, the 10 Names of Allāh — Arabic + Urdu + English, each with "what to do" and the age to start. Print A4 landscape, 8 per sheet, cut |
| `printable/books.html` | **📖 8 printable mini-books — "My First Words"** (48 word pages, Arabic + Urdu + English): Animals, Fruits, Colours, Body, Home, Vehicles, Family, My Dīn. The free twin of shop "first words board book" sets. Each book = 2 A4 sheets → cut on dashed lines → stack → staple. Print one book or all 8. From 7 months |
| `updates/` | **Your notes folder**: drop a dated note (copy `updates/TEMPLATE.md`); it gets applied to the manuals, rebuilt and published. See `updates/README.md` |

Open `printable/index.html` in a browser (or run `python3 -m http.server 8000 --directory printable`) to print all three sheets.

## Build, develop and verify

The site is static HTML/CSS/JS — no build dependency in the browser — but it is *generated*, so it stays in sync with the sources:

| What you edit | How it gets into the site |
|---|---|
| `WEEKLY-PLAN-YEAR1.md` / `TOY-AND-STUDY-PLAN.md` / `FRIDGE-CHECKLIST.md` / `SHOPPING-LIST.md` | `python3 build_docs.py` re-renders them as `docs/data.js` (the Home/Print tabs) |
| `cards.json` | `python3 build_docs.py` re-renders the flashcards tab (`docs/cards.js`) and `printable/cards.html` (+ its `docs/print/cards.html` copy) |
| `books.json` | `python3 build_docs.py` re-renders `printable/books.html` (+ `docs/print/books.html` copy) — 8 books, 48 word pages |
| `printable/tracker.html` / `printable/index.html` | hand-maintained source; the build copies them into `docs/print/` |
| `docs_src/index.html` | hand-maintained site template; the build copies it into `docs/index.html` |

So after any edit: `python3 check_site.py` (runs the build + every audit check) or just `python3 build_docs.py` if you only need the rebuild. Then commit and push — GitHub Pages updates itself (Option A) or the Actions workflow rebuilds it (Option B, see `DEPLOY.md`).

- **The `docs/` folder is generated** — never edit it by hand; edit the sources instead.
- **The `.md` files are the single source of truth** for prose, `cards.json`/`books.json` for content, and `printable/tracker.html` for the tracker. Everything else in `docs/` is rebuilt output.
- **The tracker's `printable/tracker.html`** is hand-maintained (milestones, dīn chart, ḥifẓ table, revision rota, routine grid, birthday/health log) and is copied verbatim into `docs/print/tracker.html` by the build. If you edit it, note the audit's tick-box count changes (it is computed live on the page).
- **`check_site.py`** is the automated audit — schema validation, fresh build, JS syntax, link check, tag balance, tracker-data sanity, generated-page sanity, DOB consistency. Run it after every edit.

For a fast local serve: `make serve` (or `python3 -m http.server 8000 --directory docs`).

## Where the files live (and where they don't)

- `printable/*.html` — open these in a browser and print them. They are standalone.
- `docs/` — the GitHub Pages site (`docs/index.html`, `data.js`, `cards.js`, `print/*.html`). Served from Pages when configured.
- `docs_src/` — hand-maintained site template + print CSS (copied into `docs/` by the build — do not edit `docs/` instead).
- `updates/` — your notes folder; applied, rebuilt and moved to `updates/done/` (see `updates/README.md`).
- `ops/` — deployment example; the live workflow (`.github/workflows/`) is created by you, not by the repo. See `DEPLOY.md`.

## Privacy by design

Ticks and typed notes live in your browser's localStorage — they never leave the device you tick on. One exception, in plain sight: prayer times are fetched from `api.aladhan.com` — your city is sent with the request, and there is a small "Change city" control on the Home card (saved on this device, defaults to Delhi, India). Everything else is fully local.

## License

This is a private family plan. All content — plans, duʿāʾ, milestone wording, cards, books, and the site — is the family's; please don't reuse it without permission. The repo is public, which means the content is visible — if you'd rather keep it private, make the repo private (Settings → General → Danger Zone).

**One rule that matters more than all of it:** 20 minutes on the floor with him, phone in another room, plus duʿāʾ for him by name before Fajr. Everything else is decoration.

> رَبَّنَا هَبْ لَنَا مِنْ أَزْوَاجِنَا وَذُرِّيَّاتِنَا قُرَّةَ أَعْيُنٍ وَاجْعَلْنَا لِلْمُتَّقِينَ إِمَامًا
