# FormBharo — Phase 1 Defect Report (Audit Only)

**Date:** 28 Dec 2026 · **Scope:** `index.html` (852 lines at audit start), `pipeline/scrape_jobs.py`, `pipeline/sources.json`, `jobs.json`, `README.md`, `DRAWBACKS.md`, `SOURCES.md`, `.github/workflows/update-jobs.yml`
**Method:** full code read; claims below verified in code with line refs (line numbers = audit-start snapshot; the repo was being edited concurrently during the audit — e.g. `curated-jobs.json` and pipeline confidence helpers appeared mid-audit, so some items may already be partially addressed by later commits. Re-verify before fixing.)
**No code was changed for this report.**

**Owner decision (28 Dec 2026):** AI Career Kit was removed from the UI. The token-calculator requirement in the sprint brief is therefore **N/A — do not re-add**. Its dead code is listed as a defect (P1-9) to remove, not revive.

Severity: **P0** = wrong output presented as success / user can miss a job or submit a rejected form / trust-breaking. **P1** = broken or misleading in common cases. **P2** = polish, SEO, maintainability.

---

## P0 — Fix first

### P0-1. Exact-KB / preset tools can report ✅ success with a file OVER the limit, and silently change dimensions
`blobUnderKB` (`index.html:104-115`): if quality search and dimension-shrinking both fail, it returns `canvasBlob(canvas,.35)` (line ~114) **without checking size** — that blob can exceed `targetKB`. Every caller then prints success unconditionally: preset tool “✅ Ready … (limit N KB)” (`:182-185`), Exact-KB “✅ … (target ≤ N KB)” (`:203-206`), passport (`:238`), name+date (`:259`), state presets (`:582`). Worse, the shrink loop reduces canvas dimensions, so a “413×531px” preset output may actually be smaller while the UI still claims 413×531 — portals reject on dimension mismatch. Also `canvasBlob` can resolve `null` (toBlob failure / huge canvas) → `blob.size` throws, no error shown.
**Fix direction:** validate final `blob.size <= targetKB*1024` and exact dimensions; never print ✅ otherwise; show original/final px + KB; error state with retry guidance.

### P0-2. “Eligible jobs for you” is claimed from state + qualification level only
`eligibleFor` (`index.html:796-799`) checks only `state` and a coarse level ladder; category (collected in profile), age, subject/stream, experience, domicile are ignored. My Space then claims “✅ N jobs tumhare liye open hain” (`:825`) and ✅ per job. Level ladder itself is wrong in places: `ITI == 12th`, `BTech == Graduate`, any PG outranks BTech-specific posts — a BTech-only job (`level:'BTech'`) matches a PG-history profile and vice versa. Users can pay fees / miss real matches trusting this.
**Fix direction:** rename to “profile matches (not confirmed eligibility)”, show which criteria matched/unknown, never ✅-claim eligibility without notification rules.

### P0-3. Auto-discovered jobs carry fabricated matching fields
Pipeline hard-codes `"level":"Graduate"` for every auto entry (`pipeline/scrape_jobs.py` official-source append and FJA append) and `"state":"All India"` for all FJA discoveries, regardless of the actual notice. Combined with P0-2, a 10th-pass constable notice is matched as Graduate/All-India. This is invented eligibility data, violating the sprint rule “do not fabricate”.
**Fix direction:** `level/state/qual = null/unknown` until verified; matching must treat unknown as unknown.

### P0-4. “Official links only” is not enforced end-to-end
- FJA discovery: if no gov link is found, `apply_url` falls back to the FreeJobAlert article URL and `portal:"freejobalert.com"` — an aggregator presented behind an “Apply on official site ↗” button (`index.html` job card), contradicting hero/board claim “Official links only” (`:709`) and `SOURCES.md` rule 1.
- First gov-suffix link on an FJA page is taken as the apply link — could be a homepage, result PDF, or unrelated notice.
- Frontend does no scheme/host validation: `a.href = j.apply_url || 'https://'+j.portal` and My Space string-concatenates `href="'+(j.apply_url||...)+'"` unescaped. A poisoned/compromised `jobs.json` entry could inject `javascript:` or a phishing host behind a trusted “official” button. No CSP header/meta either.
**Fix direction:** allow-list `https:` + official suffixes/configured source hosts in pipeline AND frontend; drop/reject entries failing it; label aggregator-sourced entries honestly or don't list them.

### P0-5. Job dates/counts can be wrong while presented as fact
- `extract_last_date` takes the **first** “last date …” match in page text; FJA article pages contain many dates (other jobs, “last date to apply” in related posts). No confidence, no sanity check (past dates, year typos, DD/MM vs MM/DD ambiguity in numeric pattern), no verification timestamp shown to users.
- `extract_posts` regex grabs the first “N posts/vacancies” — can be a category-wise or previous-year figure.
- Curated jobs were embedded in `index.html` with hard-coded “Closing today” notes and a static hero “23+ jobs open” (`:81`); nothing expires or re-verifies them — after 28 Dec the hero count and notes are stale while still claiming “Live · Auto-updated every 6 hours” (`:78`). (Curated jobs were being moved to `curated-jobs.json` during this audit — expiry/verification fields still needed.)
- Board counts exclude auto jobs (`countFor`, `:726`) but the list includes them → headline/tab counts disagree with “N jobs” in results (previously observed 23 vs 113).
**Fix direction:** statuses discovered/pending/verified/expired/rejected + `verified_at`, confidence-gated date extraction, expire by last date everywhere, one consistent count definition, dynamic hero count or remove it.

### P0-6. Age tool: sample DOB default + over-confident verdict
`BUILDERS['age-check']` (`:590+`) pre-fills DOB `2002-06-15`; a user who only changes cut-off gets a verdict for a stranger. Verdict “✅ Eligible by age” ignores notification semantics (many notices say “not attained X years as on…”, age counted in completed years vs exact), relaxation is a universal dropdown (OBC+3/SC-ST+5/PwD+10) though rules vary by state/post and PwD relaxation often stacks differently. No validation: DOB after cut-off → negative age; min > max; absurd years accepted. Date parsing via `new Date('YYYY-MM-DD')` is UTC-midnight — `getDate()/getMonth()` in IST is fine, but in negative-offset timezones the day shifts (leap-day DOB edge cases unhandled).
**Fix direction:** empty DOB, range validation, “estimated age eligibility” wording, show exact age Y/M/D and the rule assumed.

### P0-7. Privacy/storage claims in footer are false
Footer (`:92`): “Only your ★ favourites are stored in this browser” and mentions salary/tax/LLM outputs (AI kit removed). Actually stored: favourites, **profile (name/state/qualification/category/form-pack)**, saved jobs, last-visit date (`fb-profile`, `fb-saved-jobs`, `fb-lastvisit`). “Files never leave your phone” is true for tool processing (all canvas/local — verified, no upload code), but the storage claim must be corrected before any trust/privacy marketing.
**Fix direction:** accurate footer + Privacy/About page listing every localStorage key; add “clear my data” control.

---

## P1 — Broken / misleading in common cases

### P1-1. No image validation or error handling anywhere
`loadImage` (`:100`) has no type/size checks and callers don't `try/catch`: HEIC (default iPhone format in some flows), PDF, corrupt or 50MP images → unhandled rejection, button appears dead. No EXIF-orientation handling (`createImageBitmap({imageOrientation})` unused) → sideways photos on some Android/iOS captures. Object URLs never revoked.
### P1-2. Photo/signature: centre-crop only, no preview-before, min-size ignored
`drawCover` centre-crops (faces cut), `drawContain` can shrink signatures to illegibility; preview renders only after processing; presets have no source/date stamp and ignore **minimum** KB/dimension rules several portals enforce. Exact-KB custom input accepts 0/negative/decimal (`min="5"` not enforced in JS) → nonsensical targets.
### P1-3. Images-to-PDF: no ordering/rotation/progress, memory risk
`BUILDERS['images-pdf']` (`:304+`) + hand-rolled `imagesToPdf`: file order = picker order (often wrong on Android), no rotate/delete/reorder, no per-file progress or cancel, all JPEG bytes held in memory (20 phone photos ≈ crash on low-RAM devices), width capped at 1600 but height uncapped (tall screenshots → giant canvas), `canvasBlob` null unhandled. PDF itself is structurally sound (xref/offsets correct by inspection) but untested in-repo.
### P1-4. PII Masker limits not disclosed
Image-only (no PDF), canvas downscaled to 1100px wide (export is lower-res than original — may fail document legibility), JPEG re-encode, tiny accidental boxes count as “masked”, no warning that original is unmodified / masked copy is the only safe one to share, original image retained in `canvas._img` for the session. Redaction in exported raster is irreversible (good) but UI doesn't explain any of this.
### P1-5. Reservation guide universal claims
`BUILDERS['reservation']` (`:674+`): same-state → “You can generally claim … reservation, fee concession and age relaxation” — ignores OBC creamy-layer/central-vs-state list, EWS income/asset criteria, certificate issuing authority/validity, domicile definitions (residence vs schooling), and posts with no reservation. Different-state branch is better but still one-size.
### P1-6. Pay-matrix defaults presented without provenance
DA default 58% and HRA 30/20/10 hard-coded (`:650+`) with no as-of date; HRA % actually depends on DA crossing thresholds and city class lists change; state pay commissions differ from 7th CPC levels. Negative DA accepted.
### P1-7. Job-board filter logic bugs
Render filter (`:753+`) operator-precedence trap: `j=>(showAll||j.status==='open')&&daysLeft(j.last)!==null ? … : true` doesn't mean what it looks like; expired auto jobs with no `last` date display indefinitely (pipeline 60-day drop is the only backstop); invalid dates → `NaN` comparisons silently hide/show; qualification filter is exact-level only (a Graduate doesn't see 12th-pass jobs they're eligible for — inconsistent with My Space ladder); search matches raw JSON incl. portal/note internals.
### P1-8. Pipeline classification & dedupe weaknesses
Keyword include (`exam|posts?|career…`) + skip-list is the only classifier — admit-card/result notices with “recruitment” in title pass; max 8 links/source arbitrary truncation; dedupe by URL hash + 80-char title prefix (collisions drop distinct posts; same notice at new URL duplicates); expired auto entries re-added if rediscovered; `sources_checked` counts FJA as an extra source (can exceed sense of total); no robots.txt check for official sources; no schema validation before bot commits straight to `main`; workflow actions pinned by tag not SHA, `contents: write`, no concurrency guard (overlapping runs race on push).
### P1-9. Dead AI-kit code still shipped
12 unreachable builders (`ats, jd, token-cost, context, rag, embedding, prompt, json-schema, ctc, notice, linkedin, interview`, ~lines 340–560) + `SKILLS`/`findSkills` + stale footer/README/DRAWBACKS references. Bloats every page load, confuses audits, and the token calculator must **not** be revived per owner decision — delete.
### P1-10. localStorage fragility
`JSON.parse` without try/catch for favs/profile/saved (`:139, :778, :794`) — one corrupted value white-screens the app. No schema versioning/migration. Profile “Edit” deletes profile including form-pack progress instead of editing.
### P1-11. Mobile / accessibility
Cards are `<article role=button>` with a nested `<button>` (invalid, screen-reader confusion), Enter-only keyboard activation (no Space), logo is a clickable div, labels not associated (`for`/`id`), focus not moved into workspace or restored on close, sticky search overlaps content while scrolling, job cards have 6 buttons wrapping awkwardly, PII canvas `touch-action:none` blocks page scroll over the image, tap targets <44px in My Space rows. Back/forward: hash deep-links exist but `hashchange` only handles `#home`; back from tool A to tool B doesn't re-open B.
### P1-12. ICS reminder correctness
`downloadICS` lacks `DTSTAMP`, doesn't escape commas/semicolons/newlines in title (breaks some calendar parsers), all-day event on last date with -2d alarm only; portal assumed official (see P0-4).

## P2 — SEO, performance, maintainability

- **SEO:** single hash-routed page; tools not indexable (no per-tool URLs/landing pages), no canonical, sitemap.xml, robots.txt, OG image, or structured data; grid/My Space render client-side (crawlers see hero only); `lang="en"` though UI is Hinglish; vercel.app subdomain. Biggest growth blocker (already in DRAWBACKS.md).
- **Performance:** ~87–91KB single HTML incl. dead AI code; `jobs.json` fetched `no-store` every load and grows with auto entries; no cache headers config; render-all job cards (100+) as DOM nodes.
- **Trust/compliance:** no About/Contact/Privacy/Terms; presets lack source+date; no analytics (can't prioritise); emoji icons inconsistent across platforms.
- **Docs drift:** README still describes 20 tools/AI kit/“only favourites stored”; DRAWBACKS.md items partially fixed (deep links, back button, AI removal) but not updated; SOURCES.md rules (official-only, dedupe org+title+date, expire) not matched by pipeline behaviour.
- **Testing:** no automated tests in repo at audit start (a `tests/` dir appeared during audit); no CI test job in workflow — bot commits unvalidated JSON to production branch.
- **Misc correctness:** hero/trustline counts static; `shareTool` clipboard fallback can throw (permissions) silently; name+date strip fixed 600px width regardless of preset; ID-sheet “true size” claim depends on print scaling the user controls; passport sheet geometry (8× 413×531 on 1240×1754) leaves uneven margins; form-terms translations unverified by native speakers; state-hub “typical exams” generic for all states.

## Verified OK (don't regress)
- Tool file processing is genuinely local (canvas/File APIs only; no upload endpoints in code).
- `esc()` used for job title/org/qual/note and profile name in most sinks (href sinks are the exception, P0-4).
- Auto entries are labelled “AUTO-DISCOVERED — VERIFY ON PORTAL” in board and grouped separately (capped at 12).
- Hand-rolled PDF writer structure (objects/xref/trailer) is correct by inspection.
- Deep links `#tool-<id>`, logo-home, back-to-home, saved jobs, ICS download exist and were live-verified 28 Dec.

## Suggested fix order
P0-1 → P0-4/P0-5 (data integrity) → P0-2/P0-3 (eligibility honesty) → P0-6/P0-7 → P1-1..P1-4 (tool robustness) → P1-9/P1-10 (dead code, storage) → P1-7/P1-8 → P1-11/P1-12 → P2 SEO pages + sitemap/robots/canonical.
