# FormBharo — Frontend Drawbacks (strict senior review, 28 Dec 2026)

## Fixed in cleanup pass
1. Search bar + filter chips duplicated each other → chips removed, search only.
2. Trust pills repeated hero/nav claims → removed.
3. Hero too tall on mobile (tools below fold) → compacted type/spacing, stats 2×2 grid.
4. No visible keyboard focus / motion sensitivity → focus-visible ring, prefers-reduced-motion.
5. Auto-job count confused users (23 vs 113) → labelled separately (deploy pending sign-in).
6. Sticky nav covered workspace heading → scroll-margin added (deploy pending).

## Still open — real drawbacks
1. **Single-page everything:** 29 tools, no per-tool URLs → weak SEO, no deep-link sharing per tool, back button doesn't close a tool. Biggest growth blocker.
2. **Emoji icons:** inconsistent across Android/iOS, reads non-premium. Needs proper SVG icon set.
3. **No real product visual:** hero is text-only; no screenshot/demo of a tool working. Trust is asserted, not shown.
4. **Jobs board density:** long text cards, 4 buttons per job, auto entries lack last dates → scanning is hard; needs compact rows + date extraction.
5. **Two audiences, one page:** sarkari aspirants + AI engineers share nav/hero; kit switch helps but brand message is split.
6. **No analytics:** unknown which tools get used; can't prioritise. Add privacy-light analytics (e.g. Plausible/Umami self-hosted) before scaling.
7. **Accessibility gaps:** cards are divs (not buttons/links), colour contrast of muted text on navy is borderline, no skip link, workspace focus not managed on open.
8. **Performance:** one 83KB HTML file is fine today; jobs.json grows unbounded with auto entries (60-day expiry helps). No caching headers control on Vercel default.
9. **Trust/compliance:** no About/Contact/Privacy page — required before ads, domain, or Play Store listing. Exam presets need per-tool source/date stamps.
10. **i18n:** Hinglish hero + English UI; Hindi/Telugu toggle promised in positioning but absent.
11. **Deploy friction:** GitHub write via browser upload only (Muse app not granted on repo) — fix repo access or every update is manual.
12. **Domain/brand:** formbharo.in taken; running on vercel.app subdomain caps trust and SEO.

## Priority order
Per-tool SEO pages → analytics → SVG icons + hero visual → jobs board compact rows → About/Privacy + domain.
