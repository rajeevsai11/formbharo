# FormBharo

FormBharo is now the product: free sarkari form tools and a govt jobs board. The AI Career Kit has been removed (ai-tools.js deleted).

20 free in-browser tools for Indian exam forms and SDE → AI job seekers.
Single static `index.html`, no backend, no database, no file uploads — all processing happens on the user's device, so hosting is effectively free (Cloudflare Pages recommended for commercial use; Vercel Hobby is non-commercial only).

## Tools
India Forms: Exam Photo Resizer, Signature Resizer, Compress to Exact KB, Passport Photo Maker, Name + Date on Photo, ID Card A4 Print Sheet, Images to PDF, PII Masker.
AI Job: ATS Keyword Checker, JD Skill Extractor, LLM Token + Cost Calculator, Context Window Visualizer, RAG Chunking Visualizer, Embedding Similarity Playground, Prompt Builder, JSON Schema Generator, CTC → In-Hand Calculator, Notice Period Buyout, LinkedIn Headline + Banner, Interview Prep Generator.

## Notes
- Exam presets are indicative; verify against the official notification.
- Salary/tax/LLM-cost outputs are estimates with assumptions shown.
- Sample text is labelled SAMPLE; only favourites are stored (localStorage).
- Next phase: per-tool SEO pages, custom domain, Cloudflare Pages, on-device AI (OCR/background removal), Hindi/Telugu UI.

## v2 — Separated kits + Statewise (28 Dec 2026)
Two separate kits on one site with shareable links: #jobs = Sarkari Job Kit (16 tools), #ai = AI Career Kit (12 tools).
Statewise: State Hub for all 28 states + 8 UTs (PSC, capital, language, official portal where verified, NOT VERIFIED YET badge otherwise), State PSC photo+signature reference presets, age eligibility, certificate checklist, form terms in 12 Indian languages, 7th CPC pay matrix, OTR checklist, reservation guide. Presets are reference only — verify in official notification.

## v3 — FormBharo + Govt Jobs board (28 Dec 2026)
Rebranded FormBharo ("Tension khatm"), .in domain planned. Added Govt Jobs — Apply Now board: curated vacancies with posts, qualification, last date/days-left, official portal apply links, and one-tap photo/signature + age tools. List dated 28 Dec 2026; official portal is final. Daily curation needed to stay current — do not claim "all jobs".
Jobs board v2: segregated category tabs with counts (Closing Soon/Central/State PSC/Police/Bank/Railway/Defence/PSU/Education/Court/Apprentice), state + qualification filters, sort, grouped Closing-in-3-days/This-week/Open/Upcoming sections, 29 curated jobs dated 28 Dec 2026, WhatsApp share per job.

## Auto pipeline v1 (28 Dec 2026)
- `pipeline/scrape_jobs.py` (stdlib only): watches 20 official sources in `pipeline/sources.json` + FreeJobAlert public news sitemap as discovery signal (robots allows /, disallows /api/; summaries NOT copied, official gov link extracted, attribution in note).
- New notices append to `jobs.json` as status `auto` (verify-on-portal), deduped by URL hash, auto entries expire after 60 days. Curated entries untouched.
- `.github/workflows/update-jobs.yml`: runs every 6 hours, commits jobs.json; Vercel/Cloudflare Git integration auto-deploys. Site fetches jobs.json at load and merges.
- To go live: push this folder to a GitHub repo, connect repo to Vercel/Cloudflare Pages, enable Actions. No server cost.
- Note: direct gov-site fetches from Muse VM failed (egress/SSL timeouts 28 Dec); GitHub Actions runners have normal egress — first run there is the real test.
