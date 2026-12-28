#!/usr/bin/env python3
"""Generate static SEO landing pages for FormBharo.

Reproducible:  python3 tools/generate_seo.py
Outputs (relative to repo root):
  tools/<slug>/index.html   for each of the 17 sarkari tools
  sitemap.xml, robots.txt, about.html, privacy.html
Does NOT touch index.html. No fabricated recruitment data: copy is
descriptive only and repeats that presets are indicative and the
official notification / portal is final.
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://formbharo.vercel.app"

# id, name, title, meta description, intro, bullets, faq [(q, a)]
TOOLS = [
    ("govt-jobs", "Govt Jobs — Apply Now",
     "Govt Jobs 2026-27 — Sarkari Vacancies, Last Dates & Official Apply Links | FormBharo",
     "Browse sarkari govt job vacancies with posts, qualification, last dates and official apply links. Auto-updated every 6 hours. Free, no sign-up.",
     "One board for central and state government vacancies — banks, railways, SSC, UPSC, state PSCs, police, PSUs and more — sorted by last date so closing-soon forms never surprise you.",
     ["Last-date countdowns with closing-soon grouping",
      "Filter by category, state and qualification",
      "Apply buttons go to the official portal only",
      "Auto-discovered entries are clearly labelled — verify on the official portal",
      "Save jobs and download a calendar reminder for the last date"],
     [("Are these jobs verified?",
       "Curated listings link to official portals. Entries marked auto-discovered are found automatically and must be verified on the official portal before applying. Dates and post counts can change — the official notification is final."),
      ("Is FormBharo a government website?",
       "No. FormBharo is an independent free tool. It is not affiliated with any government body. Always apply only on the official portal linked from each listing.")]),
    ("exam-photo", "Exam Photo Resizer",
     "Exam Photo Resizer — SSC, UPSC, IBPS, NEET, JEE Photo Size in KB | FormBharo",
     "Resize your exam photo to SSC, UPSC, IBPS/SBI, NEET, JEE, RRB and PAN presets with exact pixel and KB limits. Free, in-browser, no upload.",
     "Government forms reject photos for wrong pixels or excess KB. Pick your exam preset, choose your photo, and download a form-ready JPG — processed entirely on your phone.",
     ["Presets for SSC, NEET, JEE, IBPS/SBI, UPSC, RRB Railway and PAN",
      "Exact pixel dimensions plus a maximum KB limit",
      "Centre-crop with preview before download",
      "Your photo never leaves your device"],
     [("Are the preset sizes guaranteed correct?",
       "Presets are indicative reference values. Photo specifications change between notifications, so always verify the exact size and KB limit in your official notification before submitting."),
      ("Is my photo uploaded anywhere?",
       "No. Resizing runs in your browser using the Canvas API. The file is not sent to any server.")]),
    ("signature", "Signature Resizer",
     "Signature Resizer — IBPS, SBI, SSC, UPSC Signature Size in KB | FormBharo",
     "Resize your signature for IBPS, SBI, SSC, UPSC, RRB and PAN forms to the required pixels and KB on a clean white background. Free, no upload.",
     "Sign on white paper, take a photo, and get a clean signature image at the exact size your form demands — without a cyber cafe visit.",
     ["Presets for IBPS/SBI, SSC, UPSC, RRB and PAN signatures",
      "White background preserved, aspect ratio kept",
      "Output checked against the KB limit before download",
      "Runs fully in your browser"],
     [("What if my signature photo has shadows?",
       "Use bright, even light and dark ink on plain white paper. The tool scales your image; it cannot remove heavy shadows, so a clean source photo gives the best result."),
      ("Are signature sizes fixed for every exam?",
       "No — they vary by recruitment and year. Treat presets as indicative and confirm against your official notification.")]),
    ("exact-kb", "Compress to Exact KB",
     "Compress Photo to Exact KB — 20KB, 50KB, 100KB, 200KB Online Free | FormBharo",
     "Compress any photo to exactly under 20, 50, 100, 200 or 500 KB for sarkari form uploads. Free, private, no sign-up, no file upload.",
     "Form says 'photo must be below 50 KB' and yours is 2 MB? This tool compresses adaptively — quality first, then dimensions — and only reports success when the final file is actually under your limit.",
     ["Targets: 20, 50, 100, 200, 500 KB or a custom size",
      "Final file size validated before download",
      "Original vs final size and dimensions shown",
      "Nothing is uploaded — compression happens on your device"],
     [("Will the output always be under the limit?",
       "The tool keeps reducing quality and then dimensions until the file fits, and validates the final size. If it cannot fit, it will not claim success."),
      ("Does compression reduce quality a lot?",
       "For typical form limits (20–100 KB) a passport-style photo stays readable. Very small targets on detailed images will look softer — that is a physical limit of the KB budget.")]),
    ("passport", "Passport Photo Maker",
     "Passport Size Photo Maker — 3.5x4.5 cm Photo + A4 Print Sheet | FormBharo",
     "Make a 3.5x4.5 cm passport size photo and a ready-to-print 8-photo A4 sheet from one picture. Free, in-browser, no upload.",
     "One good front-facing photo becomes a standard passport-size image plus an 8-copy A4 print sheet you can print at home or any print shop.",
     ["Standard 3.5 x 4.5 cm output",
      "8-photo A4 sheet for printing",
      "Centre-crop keeps your face framed",
      "Private: processed on your device only"],
     [("Is this valid for an Indian passport application?",
       "It produces the common 3.5x4.5 cm size used in many forms. Passport seva requirements have their own specifications — verify the current official requirement before using it for a passport application."),
      ("What photo should I start with?",
       "A clear, front-facing photo against a plain light background, face centred with some margin on all sides.")]),
    ("name-date", "Name + Date on Photo",
     "Add Name and Date on Photo for Exam Forms — Free Online | FormBharo",
     "Add your name and the photo date as a strip below your exam photo, as many SSC, railway and state forms require. Free, no upload.",
     "Several recruitments require the candidate's name and the date the photo was taken printed on the photo itself. Add that strip in seconds.",
     ["Name + date strip below the photo",
      "Useful for SSC, railway and state exam forms that ask for it",
      "Download as JPG, ready to upload",
      "Your photo stays on your device"],
     [("Do all exams need name and date on the photo?",
       "No. Only some notifications ask for it. Check your official notification — adding it where it is not required can cause rejection in strict portals.")]),
    ("id-sheet", "ID Card A4 Print Sheet",
     "Aadhaar / PAN Card A4 Print Sheet — Front & Back at True Size | FormBharo",
     "Place Aadhaar or PAN front and back at true card size on an A4 sheet for printing and document verification. Free, private, no upload.",
     "Document verification often wants photocopies of both sides of your ID. Arrange front and back at true card size on one A4 page.",
     ["True card-size placement on A4",
      "Front and back on a single sheet",
      "Print-ready output",
      "ID images are processed locally and never uploaded"],
     [("Is it safe to use my Aadhaar image here?",
       "The image is processed in your browser and is not uploaded or stored by FormBharo. Still, only use devices you trust for identity documents, and consider masking numbers you do not need to share."),
      ("Is this an official PVC card reprint?",
       "No. This is a print sheet for photocopy-style submission. For an official reprint, use the issuing authority's own service.")]),
    ("images-pdf", "Images to PDF",
     "Images to PDF Converter — Combine Document Photos into One PDF | FormBharo",
     "Combine certificate and document photos into a single PDF for form uploads, with ordering and rotation. Free, in-browser, no upload.",
     "Forms often want all certificates in one PDF. Add your document photos, arrange the order, rotate pages if needed, and download one PDF.",
     ["Multiple images into a single PDF",
      "Reorder and rotate pages before generating",
      "Progress indication for large files",
      "Files never leave your device"],
     [("Is there a file size limit?",
       "Very large images use more phone memory. If generation fails, compress images first with the Exact KB tool and try again."),
      ("Are my documents uploaded?",
       "No. The PDF is generated locally in your browser.")]),
    ("pii-mask", "PII Masker",
     "Mask Aadhaar / PAN Number in Photo — Black Out Sensitive Details | FormBharo",
     "Draw black boxes over Aadhaar, PAN, phone or account numbers before sharing document photos. Exported redaction is permanent. Free, no upload.",
     "Before sharing a document photo on WhatsApp or email, black out the numbers nobody needs to see. The exported image has the boxes burned in — they cannot be removed from the exported file.",
     ["Draw boxes over any sensitive detail",
      "Exported redactions are irreversible in the output file",
      "Your original document is not modified",
      "Nothing is uploaded or retained"],
     [("Can someone undo the black boxes?",
       "Not from the exported image — the pixels under the boxes are replaced. Your original file on your device is untouched, so keep that private."),
      ("Should I mask my full Aadhaar number?",
       "UIDAI guidance is to avoid sharing the full Aadhaar number unnecessarily; masked Aadhaar shows only the last 4 digits. Mask according to what the receiver actually needs.")]),
    ("state-hub", "State Hub — All 28 States + 8 UTs",
     "State PSC & Govt Job Portals — All 28 States + 8 UTs | FormBharo",
     "Pick your state: PSC name, official portal, language and form checklist for all 28 states and 8 Union Territories. Free sarkari job guide.",
     "Every state runs its own PSC and recruitment portals. The State Hub collects the official entry points for all 28 states and 8 UTs in one place.",
     ["All 28 states + 8 UTs covered",
      "PSC body and official portal where verified",
      "Unverified portals are marked NOT VERIFIED YET — never guessed",
      "Language and form-preparation pointers per state"],
     [("Why do some states show NOT VERIFIED YET?",
       "FormBharo only links portals it has verified as official. Rather than guess a URL — fake job sites are common — unverified entries are labelled until checked.")]),
    ("state-presets", "State PSC Photo + Signature",
     "State PSC Photo & Signature Size — APPSC, TGPSC, TNPSC, KPSC, UPPSC | FormBharo",
     "Reference photo and signature presets for APPSC, TGPSC, TNPSC, KPSC, Kerala PSC, UPPSC, MPSC, MPPSC, RPSC, WBPSC, BPSC and APSC. Free, no upload.",
     "State PSC forms each demand different photo and signature sizes. Start from the reference preset for your commission instead of guessing.",
     ["Presets for 12 major state PSCs plus a generic fallback",
      "Photo and signature in one place",
      "Exact pixels + KB checked before download",
      "Processed on your device"],
     [("Are these the official specifications?",
       "They are reference presets compiled from recent notifications. Specifications change and some portals capture photos live. Always verify against your current official notification.")]),
    ("age-check", "Age Eligibility Calculator",
     "Age Eligibility Calculator for Govt Jobs — Cut-off Date & Relaxation | FormBharo",
     "Calculate your exact age on a recruitment cut-off date with category relaxation for SC, ST, OBC and other categories. Free sarkari age checker.",
     "Eligibility usually depends on your age on a specific cut-off date, not today. Enter your date of birth and the notification's cut-off to see where you stand.",
     ["Exact age on the cut-off date, leap years handled",
      "Category relaxation applied where you select it",
      "Clear result: within range or outside, and by how much",
      "No sample dates — your real DOB only, stored nowhere"],
     [("Does this confirm I am eligible?",
       "No. It estimates age eligibility from the dates and relaxation you enter. Final eligibility depends on the notification's exact rules, including domicile, qualification and category certificate conditions.")]),
    ("cert-checklist", "Certificate Checklist",
     "Domicile, Income, Caste & EWS Certificate Document Checklist | FormBharo",
     "Document checklist for domicile, income, caste and EWS certificates needed for sarkari job forms. Know what to carry before you apply.",
     "Most form rejections at document verification are missing or expired certificates. Prepare the full set before the notification drops.",
     ["Checklists for domicile, income, caste and EWS certificates",
      "What to carry to the tehsil / CSC",
      "Validity and renewal reminders",
      "State rules differ — checklist tells you where to confirm"],
     [("Are certificate rules the same in every state?",
       "No. Issuing authority, validity period and accepted formats vary by state and by central vs state recruitment. Use the checklist to prepare, then confirm with your state portal or the notification.")]),
    ("form-terms", "Form Terms in Your Language",
     "Sarkari Form Terms in Telugu, Hindi, Tamil, Kannada & 8 More Languages | FormBharo",
     "Common application-form words explained in Telugu, Hindi, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Assamese and Urdu.",
     "English form vocabulary should not decide your career. Understand words like domicile, undertaking and attestation in your own language before you tick anything.",
     ["12 Indian languages plus English",
      "The form words that cause the most mistakes",
      "Plain-language meanings, no jargon",
      "Free and works offline once loaded"],
     [("Which languages are included?",
       "Telugu, Hindi, Tamil, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia, Assamese and Urdu, alongside English.")]),
    ("pay-matrix", "Govt Pay Matrix Calculator",
     "7th CPC Pay Matrix Calculator — Level Pay + DA + HRA Estimate | FormBharo",
     "Estimate gross government salary by 7th CPC pay level with editable DA and HRA percentages for central and state jobs. Free calculator.",
     "A notification says 'Level 6' — what does that pay? Estimate basic pay plus DA and HRA so you can compare posts honestly.",
     ["7th CPC level-wise basic pay",
      "Editable DA and HRA percentages",
      "Central and state job comparisons",
      "Clearly labelled as an estimate, not a payslip"],
     [("Is this my exact in-hand salary?",
       "No. It estimates gross pay from level, DA and HRA. Actual in-hand depends on allowances, deductions, NPS, tax and your posting city. Treat it as a comparison aid.")]),
    ("otr-checklist", "State OTR Profile Checklist",
     "State PSC One Time Registration (OTR) Checklist — Documents & Steps | FormBharo",
     "One Time Registration (OTR) documents and steps for state PSC portals: photo, signature, certificates and profile details to keep ready.",
     "Many state PSCs now use One Time Registration: create your profile once, then apply to every notification in minutes. Keep these documents ready before you start.",
     ["OTR document checklist",
      "Photo and signature preparation pointers",
      "Profile details that must match your certificates",
      "Avoid the mistakes that lock OTR profiles"],
     [("Why does OTR detail accuracy matter?",
       "OTR profiles are often hard to edit after submission, and mismatches with certificates can cause rejection at verification. Enter name, DOB and category exactly as on your documents.")]),
    ("reservation", "Reservation Eligibility Guide",
     "Reservation Rules Explained — Home State vs Other State, Central vs State | FormBharo",
     "Understand reservation eligibility: central vs state recruitment, domicile requirements and category certificate rules, explained simply. Free guide.",
     "Reservation is not one universal rule. Whether your category benefit applies depends on central vs state recruitment, your domicile, and which authority issued your certificate.",
     ["Central vs state recruitment differences",
      "Home-state vs other-state (migrant) rules",
      "Domicile and category certificate requirements",
      "No universal claims — where to verify your case"],
     [("Does my OBC certificate work in every state?",
       "Generally, state reservation benefits require domicile of that state and a certificate from its authority; central recruitment follows the central list. Rules have exceptions — verify with the specific notification.")]),
]

CSS = """
:root{--bg:#efe7d6;--paper:#fffaf0;--ink:#14213d;--muted:#5b6478;--line:#d8c9a8;--green:#0c6b4f;--green2:#0a5138;--saffron:#f59e0b}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);
background:radial-gradient(900px 480px at 90% -10%,#f59e0b33,transparent 60%),radial-gradient(800px 500px at -10% 0,#0c6b4f2e,transparent 55%),var(--bg);line-height:1.65}
nav{position:sticky;top:0;background:rgba(255,250,240,.9);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
nav .in{max-width:880px;margin:auto;padding:12px 18px;display:flex;align-items:center;gap:10px}
.logo{font-weight:900;font-size:20px;color:var(--ink);text-decoration:none}.logo span{color:var(--green)}
.mark{display:inline-grid;place-items:center;width:38px;height:38px;border-radius:12px;background:linear-gradient(135deg,var(--green),#12936c);margin-right:8px;vertical-align:middle}
main{max-width:880px;margin:auto;padding:34px 18px 56px}
.eyebrow{font-size:12px;font-weight:900;letter-spacing:.1em;text-transform:uppercase;color:var(--green)}
h1{font-family:Georgia,serif;font-size:clamp(32px,5.5vw,50px);line-height:1.08;margin:12px 0}
h2{font-family:Georgia,serif;font-size:26px;margin:34px 0 8px}
p{color:var(--muted);font-size:17px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:0 12px 32px rgba(20,33,61,.12);margin:22px 0}
ul{padding-left:20px;color:var(--muted)}li{margin:7px 0}
.cta{display:inline-block;background:linear-gradient(135deg,var(--green),var(--green2));color:#fff;font-weight:800;
padding:15px 26px;border-radius:14px;text-decoration:none;box-shadow:0 10px 22px rgba(12,107,79,.28);margin:10px 0}
.note{font-size:14px;background:#fff7e0;border:1px solid #f0d48a;border-radius:14px;padding:14px 16px;color:#6b5410}
.faq b{color:var(--ink)}
footer{max-width:880px;margin:auto;padding:24px 18px 44px;color:var(--muted);border-top:1px solid var(--line);font-size:14px}
footer a{color:var(--green)}
.related a{display:inline-block;margin:4px 6px 4px 0;background:#fff;border:1px solid var(--line);border-radius:999px;
padding:8px 14px;color:var(--ink);text-decoration:none;font-weight:600;font-size:14px}
"""

def page(title, desc, canonical, body, jsonld=None):
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + "</script>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="FormBharo">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="theme-color" content="#0c6b4f">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='24' fill='%230c6b4f'/><text x='50' y='68' font-size='54' text-anchor='middle'>📝</text></svg>">
{ld}
<style>{CSS}</style></head><body>
<nav><div class="in"><a class="logo" href="{BASE}/"><span class="mark">📝</span>Form<span>Bharo</span></a></div></nav>
<main>{body}</main>
<footer>FormBharo is an independent free tool, not a government website and not affiliated with any government body.
Presets and estimates are indicative — always verify in the official notification; the official portal is final.<br>
<a href="{BASE}/">Home</a> · <a href="{BASE}/about.html">About</a> · <a href="{BASE}/privacy.html">Privacy</a></footer>
</body></html>
"""

def tool_page(tool):
    tid, name, title, desc, intro, bullets, faq = tool
    canonical = f"{BASE}/tools/{tid}/"
    cta_url = f"{BASE}/#tool-{tid}"
    related = [t for t in TOOLS if t[0] != tid][:6]
    body = f"""
<div class="eyebrow">Free sarkari tool · No sign-up · Nothing uploaded</div>
<h1>{html.escape(name)}</h1>
<p>{html.escape(intro)}</p>
<a class="cta" href="{cta_url}">Open {html.escape(name)} →</a>
<div class="card"><h2 style="margin-top:0">What it does</h2>
<ul>{''.join(f'<li>{html.escape(b)}</li>' for b in bullets)}</ul></div>
<div class="note"><b>Important:</b> specifications, dates and rules change between notifications.
Any preset or estimate here is indicative — verify the exact requirement in your official
notification before submitting. The official portal is final.</div>
<h2>Common questions</h2>
{''.join(f'<div class="card faq"><b>{html.escape(q)}</b><p>{html.escape(a)}</p></div>' for q, a in faq)}
<a class="cta" href="{cta_url}">Use it free now →</a>
<h2>More free tools</h2>
<div class="related">{''.join(f'<a href="{BASE}/tools/{t[0]}/">{html.escape(t[1])}</a>' for t in related)}</div>
"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": f"FormBharo — {name}",
        "url": canonical,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Any (web browser)",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
        "description": desc,
        "isAccessibleForFree": True,
    }
    return page(title, desc, canonical, body, jsonld)

ABOUT_BODY = """
<div class="eyebrow">About</div>
<h1>Sarkari form bharo. Tension khatm.</h1>
<p>FormBharo is a free, independent tool built for Indian government-job aspirants.
It brings live sarkari vacancies with official apply links together with the
form-preparation tools every application needs — exam photo and signature resizing,
exact-KB compression, age eligibility, certificate checklists and state-wise guidance
for all 28 states and 8 Union Territories.</p>
<div class="card"><h2 style="margin-top:0">How it works</h2>
<ul>
<li>Job listings are checked against official portals; auto-discovered entries are labelled and must be verified on the official portal.</li>
<li>Photo, signature, PDF and masking tools run entirely in your browser — files are not uploaded.</li>
<li>Your optional profile, favourites and saved jobs are stored only in your own browser.</li>
<li>No sign-up and no fees. Never pay anyone to fill your form or "confirm" a job.</li>
</ul></div>
<div class="note"><b>Not a government website.</b> FormBharo is not affiliated with SSC, UPSC,
any state PSC, bank, railway or other government body. Presets and estimates are indicative;
the official notification and portal are always final.</div>
<p>Found an error in a listing? Cross-check on the official portal linked from the job,
and treat the portal as correct where they differ.</p>
<a class="cta" href="https://formbharo.vercel.app/">Open FormBharo →</a>
"""

PRIVACY_BODY = """
<div class="eyebrow">Privacy</div>
<h1>Your files stay on your phone.</h1>
<p>FormBharo is a static website with no accounts and no backend database.
This page explains exactly what is and is not collected.</p>
<div class="card"><h2 style="margin-top:0">What stays on your device</h2>
<ul>
<li><b>Photos, signatures and documents</b> you open in the tools are processed in your browser (Canvas / local PDF generation) and are not uploaded to FormBharo.</li>
<li><b>Optional profile</b> (name, state, qualification, category), favourites, saved jobs, form-pack progress and last-visit date are stored in your browser's local storage only. Clearing site data removes them.</li>
<li>Masked (PII) exports are generated locally; originals are not modified or retained by the site.</li>
</ul></div>
<div class="card"><h2 style="margin-top:0">What leaves your device</h2>
<ul>
<li>Normal web requests to load the site from its hosting provider (Vercel), which may log standard technical data such as IP address and browser type under its own policies.</li>
<li>Links you tap: official job portals and WhatsApp share links open those services, governed by their policies.</li>
<li>Job data is fetched as a static file from the same site; no personal data is sent with it.</li>
</ul></div>
<div class="note">FormBharo never asks for OTPs, passwords, bank details or payment to apply for a job.
If any site or person does, it is not us — apply only on official portals.</div>
<p>Because there are no accounts, there is no personal data held by FormBharo to export or delete;
your local profile can be removed anytime via the Edit option or by clearing browser site data.</p>
"""

def main():
    written = []
    for tool in TOOLS:
        out = ROOT / "tools" / tool[0] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(tool_page(tool), encoding="utf-8")
        written.append(out)

    about = ROOT / "about.html"
    about.write_text(page(
        "About FormBharo — Free Sarkari Jobs & Form Tools for India",
        "FormBharo is a free independent tool for Indian govt job aspirants: live sarkari vacancies with official links plus photo, signature and form tools. No sign-up, files never uploaded.",
        f"{BASE}/about.html", ABOUT_BODY), encoding="utf-8")
    privacy = ROOT / "privacy.html"
    privacy.write_text(page(
        "Privacy Policy — FormBharo | Your Files Stay on Your Phone",
        "FormBharo privacy: no accounts, no uploads. Photos and documents are processed in your browser; profile and saved jobs stay in local storage on your device.",
        f"{BASE}/privacy.html", PRIVACY_BODY), encoding="utf-8")
    written += [about, privacy]

    urls = [f"{BASE}/", f"{BASE}/about.html", f"{BASE}/privacy.html"] + \
           [f"{BASE}/tools/{t[0]}/" for t in TOOLS]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n' \
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    written += [ROOT / "sitemap.xml", ROOT / "robots.txt"]

    print(f"Generated {len(TOOLS)} tool pages + about + privacy + sitemap ({len(urls)} URLs) + robots.txt")
    for w in written:
        print(" ", w.relative_to(ROOT))

if __name__ == "__main__":
    main()
