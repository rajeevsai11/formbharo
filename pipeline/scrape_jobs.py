#!/usr/bin/env python3
"""FormBharo auto pipeline v1: watch official recruitment pages, append NEW
notices to jobs.json as status='auto' (verify-on-portal), dedupe by URL hash.
Stdlib only. Polite: one request/source/run, UA identifies FormBharo, 20s timeout.
Curated entries in jobs.json are never modified except expiry flagging is left
to the frontend (daysLeft filter). Auto entries older than 60 days are dropped.
"""
import json, re, hashlib, ssl, sys, urllib.request, urllib.parse
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = json.loads((ROOT / "pipeline" / "sources.json").read_text())
JOBS_FILE = ROOT / "jobs.json"
KEYWORDS = re.compile(r"recruit|vacanc|notification|advertisement|apply online|"
                      r"advt|posts?\b|exam|selection|hiring|career", re.I)
SKIP = re.compile(r"result|answer key|admit card|cut.?off|merit list|score card|"
                  r"syllabus|tender|auction|corrigendum|revised vacancies|updated vacancies|"
                  r"interview schedule|document verification|waiting list|provisional", re.I)
UA = {"Accept-Encoding": "identity", "Accept": "text/html,application/xhtml+xml", "Accept-Language": "en-IN,en;q=0.9", "User-Agent": "FormBharoBot/1.0 (+https://india-ai-job-kit-raj-b44e.vercel.app; job-notice watcher)"}

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.out = []; self.href = None; self.buf = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href"); self.buf = []
    def handle_data(self, d):
        if self.href is not None: self.buf.append(d)
    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            self.out.append((self.href, " ".join("".join(self.buf).split())))
            self.href = None

def fetch(url, tries=3):
    last=None
    for _ in range(tries):
        try:
            out=_fetch_once(url)
            if out: return out
        except Exception as e: last=e
    if last: raise last
    return ""
def _fetch_once(url):
    req = urllib.request.Request(url, headers=UA)
    ctx = ssl.create_default_context()
    import http.client
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        try:
            raw = r.read(2_000_000)
        except http.client.IncompleteRead as e:
            raw = e.partial or b""
        if raw[:2] == b"\x1f\x8b":
            import gzip; raw = gzip.decompress(raw)
        return raw.decode("utf-8", "ignore")

DATE_PATTERNS=[
 re.compile(r"last date[^0-9]{0,30}(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4})",re.I),
 re.compile(r"last date[^0-9]{0,30}(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+(\d{4})",re.I),
 re.compile(r"(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4})")]
MONTHS={m:i+1 for i,m in enumerate(["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"])}
def extract_last_date(text):
    if not text: return ""
    plain=re.sub(r"<[^>]+>"," ",text); plain=re.sub(r"\s+"," ",plain)
    for pat in DATE_PATTERNS[:2]:
        m=pat.search(plain)
        if m:
            a,b,y=m.groups()
            mo=MONTHS.get(str(b)[:3].lower(), int(b) if str(b).isdigit() else 0)
            if 1<=int(a)<=31 and 1<=mo<=12:
                return f"{y}-{mo:02d}-{int(a):02d}"
    return ""
def extract_posts(text):
    m=re.search(r"(\d[\d,]*)\s+(?:posts|vacancies|vacancy)\b",text or "",re.I)
    return int(m.group(1).replace(",","")) if m else None
FJA_SITEMAP="https://www.freejobalert.com/google-news-sitemap.xml"
def infer_cat(t):
    t=t.lower()
    for k,c in [("police","Police"),("constable","Police"),("bank","Bank"),("railway","Railway"),
                ("army","Defence"),("navy","Defence"),("air force","Defence"),("teacher","Education"),
                ("psc","State PSC"),("court","Court"),("apprentice","Apprentice")]:
        if k in t: return c
    return "Central"
def fja_discovery(seen):
    """Discovery signal only: titles from public news sitemap (robots allows /,
    disallows /api/). We do NOT copy their summaries; we extract the official
    gov link from the article and send users there. Attribution kept in note."""
    xml=fetch(FJA_SITEMAP)
    out=[]
    pairs=re.findall(r"<loc>(.*?)</loc>.*?<news:title>(.*?)</news:title>",xml,re.S)[:40]
    for loc,title in pairs:
        loc=loc.strip(); title=re.sub(r"\s+"," ",title).strip()
        if not loc or not title or SKIP.search(title): continue
        jid=hashlib.sha1(loc.encode()).hexdigest()[:12]
        if jid in seen: continue
        seen.add(jid)
        posts=re.search(r"(\d[\d,]*)\s+Posts",title)
        official=""; last=""
        try:
            page=fetch(loc); last=extract_last_date(page); lp=Links(); lp.feed(page)
            for href,text in lp.out:
                h=urllib.parse.urljoin(loc,href)
                host=urllib.parse.urlparse(h).netloc.lower()
                if any(host.endswith(d) for d in (".gov.in",".nic.in",".ac.in",".edu.in")) and "freejobalert" not in host:
                    official=h; break
        except Exception:
            pass
        out.append({"id":jid,"title":title,"org":"Check official notice","cat":infer_cat(title),
          "state":"All India","posts":int(posts.group(1).replace(",","")) if posts else None,
          "qual":"Check official notice","level":"Graduate","last":last,
          "portal":urllib.parse.urlparse(official).netloc if official else "freejobalert.com",
          "apply_url":official or loc,"status":"auto","found_on":date.today().isoformat(),
          "note":"Auto-discovered via FreeJobAlert sitemap — verify posts, eligibility and last date on the official portal."})
        if len(out)>=15: break
    return out

def main():
    data = json.loads(JOBS_FILE.read_text()) if JOBS_FILE.exists() else {"jobs": []}
    jobs = data["jobs"]
    seen = {j.get("id") for j in jobs}
    today = date.today().isoformat()
    added, checked, failed = 0, 0, []
    from concurrent.futures import ThreadPoolExecutor
    def _get(src):
        try: return src, fetch(src["url"]), None
        except Exception as e:
            if src.get("alt"):
                try: return src, fetch(src["alt"]), None
                except Exception: pass
            return src, None, e
    with ThreadPoolExecutor(max_workers=8) as ex:
        fetched=list(ex.map(_get,SOURCES))
    for src,html,err in fetched:
        if err is not None:
            failed.append(f'{src["org"]}: {type(err).__name__}'); continue
        checked += 1
        p = Links()
        try: p.feed(html)
        except Exception: continue
        count = 0
        for href, text in p.out:
            if count >= 8: break
            if not (12 <= len(text) <= 160): continue
            if not KEYWORDS.search(text) or SKIP.search(text): continue
            full = urllib.parse.urljoin(src["url"], href)
            if not full.startswith("http"): continue
            jid = hashlib.sha1(full.encode()).hexdigest()[:12]
            if jid in seen: continue
            seen.add(jid); count += 1; added += 1
            jobs.append({
                "id": jid, "title": text, "org": src["org"], "cat": src["cat"],
                "state": src["state"], "posts": extract_posts(text), "qual": "Check official notice",
                "level": "Graduate", "last": extract_last_date(text), "portal": urllib.parse.urlparse(full).netloc,
                "apply_url": full, "status": "auto", "found_on": today,
                "note": f"Auto-discovered {today} from official site — verify posts, eligibility and last date on the portal."})
    try:
        new_fja=fja_discovery(seen); jobs.extend(new_fja); added+=len(new_fja); checked+=1
        print(f"freejobalert sitemap: +{len(new_fja)}")
    except Exception as e:
        failed.append(f"FreeJobAlert: {type(e).__name__}")
    seen_titles=set(); deduped=[]
    for j in jobs:
        k=re.sub(r"[^a-z0-9]+"," ",j["title"].lower()).strip()[:80]
        if j.get("status")=="auto" and k in seen_titles: continue
        seen_titles.add(k); deduped.append(j)
    jobs=deduped
    cutoff = (date.today() - timedelta(days=60)).isoformat()
    jobs = [j for j in jobs if j.get("status") != "auto" or j.get("found_on", today) >= cutoff]
    data = {"updated": today, "sources_checked": checked, "sources_total": len(SOURCES),
            "sources_failed": failed, "jobs": jobs}
    JOBS_FILE.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    print(f"checked {checked}/{len(SOURCES)} sources, added {added} new notices, total {len(jobs)} jobs")
    if failed: print("failed:", "; ".join(failed))
    return 0

if __name__ == "__main__":
    sys.exit(main())
