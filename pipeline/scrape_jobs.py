#!/usr/bin/env python3
"""FormBharo auto pipeline: watch official recruitment pages, append NEW
notices to jobs.json. Stdlib only; polite (one request/source/run, identified
UA, 20s timeout). Auto entries older than 60 days are dropped.

Verification model (Phase 3): the legacy `status` field is kept for frontend
back-compat (open/upcoming/dept/auto). Reliability lives in NEW fields:
  verification_status: discovered | pending_verification | verified |
                       expired | rejected
  discovered_at / verified_at: ISO dates, or None when unknown (never faked)
  official_domain: apply link host is an official gov/ac/edu domain or the
                   exact host of a configured official source
  classification_confidence / last_date_confidence: 0..1 heuristics
Keyword discovery NEVER yields `verified`: only human-curated entries are
verified. Auto entries are `discovered` (no official link) or
`pending_verification` (official link found, facts unconfirmed).
"""
import copy, json, re, hashlib, socket, ssl, sys, time, urllib.error, urllib.request, urllib.parse
from datetime import datetime, timezone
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

def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def error_category(e):
    if isinstance(e, urllib.error.HTTPError): return "http_error"
    if isinstance(e,(TimeoutError,socket.timeout)): return "timeout"
    if isinstance(e, ssl.SSLError): return "tls_error"
    reason=getattr(e,"reason",e)
    if isinstance(reason, socket.gaierror): return "dns_error"
    if isinstance(reason,(TimeoutError,socket.timeout)): return "timeout"
    if isinstance(reason, ssl.SSLError): return "tls_error"
    if isinstance(e, urllib.error.URLError): return "connection_error"
    if isinstance(e, ValueError): return "parse_error"
    return "unknown_error"
def failure_record(source, url, err, timestamp=None):
    return {"source": source, "url": url,
            "http_status": getattr(err,"code",None) if isinstance(err,urllib.error.HTTPError) else None,
            "error_category": error_category(err),
            "error": f"{type(err).__name__}: {err}"[:300],
            "timestamp": timestamp or now_iso()}
def stable_job_id(org, title, last=""):
    """Stable id from org+title+last-date (normalised), not from URL."""
    norm=re.sub(r"[^a-z0-9]+"," ",f"{org}|{title}|{last or ''}".lower()).strip()
    return hashlib.sha1(norm.encode()).hexdigest()[:16]
def validate_apply_url(job):
    """(ok, issue). HTTPS + parseable host required; never invent a link."""
    url=(job or {}).get("apply_url") or ""
    if not url: return False, "missing"
    try:
        parts=urllib.parse.urlparse(url)
    except Exception:
        return False, "invalid"
    if parts.scheme!="https": return False, "not_https"
    if not parts.netloc or "." not in parts.netloc: return False, "invalid_host"
    return True, ""
def parse_links(html):
    """Tolerant link extraction; invalid/empty HTML yields []."""
    if not html or not isinstance(html,str): return []
    p=Links()
    try: p.feed(html)
    except Exception: return []
    return p.out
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

CONNECT_TIMEOUT=10   # socket connect timeout (s); urllib applies one socket timeout
READ_TIMEOUT=20      # socket read timeout (s) -- the larger of the two is passed
MAX_TRIES=3
def _is_transient(e):
    if isinstance(e, urllib.error.HTTPError):
        return e.code==429 or 500<=e.code<600
    return isinstance(e,(urllib.error.URLError,TimeoutError,ConnectionError,socket.timeout,OSError))
def fetch(url, tries=MAX_TRIES, sleep=time.sleep, opener=None):
    """Retry transient failures only, exponential backoff 1s,2s (max 3 tries).
    Non-transient HTTP errors (4xx except 429) raise immediately."""
    last=None
    for attempt in range(max(1,tries)):
        try:
            out=_fetch_once(url, opener=opener)
            if out: return out
            last=ValueError("empty response")
        except Exception as e:
            last=e
            if not _is_transient(e): raise
        if attempt < tries-1: sleep(2**attempt)
    if last: raise last
    return ""
def _fetch_once(url, opener=None):
    req = urllib.request.Request(url, headers=UA)
    ctx = ssl.create_default_context()
    import http.client
    open_fn = opener or (lambda r: urllib.request.urlopen(r, timeout=max(CONNECT_TIMEOUT,READ_TIMEOUT), context=ctx))
    with open_fn(req) as r:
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
def _valid_ymd(y,mo,d):
    try:
        from datetime import date as _d; _d(int(y),int(mo),int(d)); return True
    except Exception:
        return False
def extract_last_date_with_confidence(text):
    """Return (iso_date_or_'', confidence_0_to_1, basis).
    High confidence only when the date is explicitly tied to 'last date'.
    Bare dates are NOT guessed as deadlines (confidence 0, no date)."""
    if not text: return "", 0.0, "no_text"
    plain=re.sub(r"<[^>]+>"," ",text); plain=re.sub(r"\s+"," ",plain)
    for i,pat in enumerate(DATE_PATTERNS[:2]):
        m=pat.search(plain)
        if m:
            a,b,y=m.groups()
            mo=MONTHS.get(str(b)[:3].lower(), int(b) if str(b).isdigit() else 0)
            if _valid_ymd(y,mo,a):
                return f"{y}-{mo:02d}-{int(a):02d}", 0.9, "explicit_last_date"
            return "", 0.0, "invalid_calendar_date"
    return "", 0.0, "no_explicit_last_date"
def extract_last_date(text):
    return extract_last_date_with_confidence(text)[0]
def extract_posts(text):
    m=re.search(r"(\d[\d,]*)\s+(?:posts|vacancies|vacancy)\b",text or "",re.I)
    return int(m.group(1).replace(",","")) if m else None

OFFICIAL_SUFFIXES=(".gov.in",".nic.in",".ac.in",".edu.in",".gov",".mil.in")
def host_of(url):
    try: return urllib.parse.urlparse(url if "://" in (url or "") else "https://"+(url or "")).netloc.lower().split("@")[-1].split(":")[0]
    except Exception: return ""
def is_official_domain(url, source_url=""):
    """True for gov/nic/ac/edu hosts, or the exact host of a configured
    official source (e.g. ibps.in, sbi.co.in) / its subdomains."""
    host=host_of(url)
    if not host or "." not in host: return False
    if any(host==sfx[1:] or host.endswith(sfx) for sfx in OFFICIAL_SUFFIXES): return True
    shost=host_of(source_url)
    return bool(shost) and (host==shost or host.endswith("."+shost))
def classify_notice(title):
    """(is_recruitment_notice, confidence, reason). Heuristic only."""
    t=(title or "").strip()
    if len(t)<12: return False, 0.0, "too_short"
    if SKIP.search(t): return False, 0.05, "noise_keyword"
    hits=len(set(m.group(0).lower() for m in KEYWORDS.finditer(t)))
    if hits==0: return False, 0.1, "no_recruitment_keyword"
    conf=min(0.85, 0.45+0.15*hits)
    if re.search(r"apply online|advertisement|advt",t,re.I): conf=min(0.9,conf+0.1)
    return True, round(conf,2), f"{hits}_recruitment_keywords"
def is_expired(job, today=None):
    last=job.get("last") or ""
    return bool(last) and last < (today or date.today().isoformat())
def verification_status_for(job, today=None):
    today=today or date.today().isoformat()
    ok,conf,_=classify_notice(job.get("title",""))
    if job.get("status")=="auto" and not ok and conf<=0.05:
        return "rejected"
    if is_expired(job,today):
        return "expired"
    if job.get("status") in ("open","upcoming","dept"):
        return "verified"  # human-curated only
    if job.get("official_domain"):
        return "pending_verification"
    return "discovered"
def annotate_job(job, today=None, source_url=""):
    """Add/refresh reliability fields in place. Never fabricates: unknown
    timestamps stay None; auto entries are never marked verified."""
    today=today or date.today().isoformat()
    link=job.get("apply_url") or (("https://"+job["portal"]) if job.get("portal") else "")
    job["official_domain"]=bool(job.get("official_domain")) or is_official_domain(link, source_url)
    _ok,_issue=validate_apply_url(job)
    job["apply_url_valid"]=_ok; job["apply_url_issue"]=_issue
    job.setdefault("id", stable_job_id(job.get("org",""), job.get("title",""), job.get("last","")))
    ok,conf,reason=classify_notice(job.get("title",""))
    job["classification_confidence"]=conf
    job["classification_reason"]=reason
    if job.get("last"):
        _,dc,basis=extract_last_date_with_confidence("last date "+job["last"][8:10]+"-"+job["last"][5:7]+"-"+job["last"][:4])
        job.setdefault("last_date_confidence",dc); job.setdefault("last_date_basis",basis)
    else:
        job["last_date_confidence"]=0.0; job["last_date_basis"]="unknown"
    job["discovered_at"]=job.get("discovered_at") or job.get("found_on") or (today if job.get("status")=="auto" else None)
    vs=verification_status_for(job,today)
    job["verification_status"]=vs
    if vs=="verified":
        job["verified_at"]=job.get("verified_at")  # curated date unknown -> None, not faked
        job["verification_basis"]="human_curated"
    else:
        job["verified_at"]=None
        job["verification_basis"]="auto_discovery_unverified"
    return job
def dedupe_jobs(jobs):
    """Dedupe by normalised title+org (and id). Curated beats auto."""
    rank={"open":0,"upcoming":1,"dept":1,"auto":2}
    best={}; order=[]; seen_ids=set()
    for j in jobs:
        if j.get("id") and j["id"] in seen_ids and j.get("status")=="auto": continue
        if j.get("id"): seen_ids.add(j["id"])
        k=re.sub(r"[^a-z0-9]+"," ",(j.get("title","")+"|"+j.get("org","")).lower()).strip()[:100]
        if k not in best:
            best[k]=j; order.append(k)
        elif rank.get(j.get("status"),3) < rank.get(best[k].get("status"),3):
            best[k]=j
    return [best[k] for k in order]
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
        jid=stable_job_id("Check official notice",title,"")
        if jid in seen: continue
        seen.add(jid)
        posts=re.search(r"(\d[\d,]*)\s+Posts",title)
        official=""; last=""; page=""
        try:
            page=fetch(loc); last=extract_last_date(page); lp=Links(); lp.feed(page)
            for href,text in lp.out:
                h=urllib.parse.urljoin(loc,href)
                host=urllib.parse.urlparse(h).netloc.lower()
                if is_official_domain(h) and "freejobalert" not in host:
                    official=h; break
        except Exception:
            pass
        entry={"id":jid,"title":title,"org":"Check official notice","cat":infer_cat(title),
          "state":"Check notice","posts":int(posts.group(1).replace(",","")) if posts else None,
          "qual":"Check official notice","level":"Check notice","last":last,
          "portal":urllib.parse.urlparse(official).netloc if official else "freejobalert.com",
          "apply_url":official or loc,"status":"auto","found_on":date.today().isoformat(),
          "note":"Auto-discovered via FreeJobAlert sitemap — verify posts, eligibility and last date on the official portal."}
        _,dc,basis=extract_last_date_with_confidence(page) if official else (last,0.0,"unknown")
        entry["last_date_confidence"]=dc; entry["last_date_basis"]=basis
        out.append(annotate_job(entry))
        if len(out)>=15: break
    return out

def build_output(prev, jobs, checked, total, failed, today=None, attempt_at=None):
    """Health summary. A run with 0 sources checked is NOT a successful
    refresh: last_success_at is preserved from prev, never advanced."""
    today=today or date.today().isoformat()
    attempt_at=attempt_at or now_iso()
    return {
        "updated": today,
        "last_attempt_at": attempt_at,
        "last_success_at": attempt_at if checked>0 else (prev or {}).get("last_success_at"),
        "sources_checked": checked,
        "sources_total": total,
        "sources_failed": failed,
        "jobs_verified": sum(1 for j in jobs if (j.get("verification_status") or verification_status_for(j,today))=="verified"),
        "jobs_pending_verification": sum(1 for j in jobs if (j.get("verification_status") or verification_status_for(j,today))=="pending_verification"),
        "jobs": jobs,
    }
def run_pipeline(sources, prev, fetcher=None, fja_fn=None, today=None, attempt_at=None):
    """Pure-ish core (injectable fetcher for tests). Returns output dict.
    Guarantees: curated preserved; if every source fails and nothing new was
    found, existing jobs are kept byte-for-byte; valid data is never replaced
    by an empty list."""
    fetcher=fetcher or fetch
    today=today or date.today().isoformat()
    prev=prev or {"jobs":[]}
    prev_jobs=prev.get("jobs") or []
    jobs=copy.deepcopy(prev_jobs)
    seen={j.get("id") for j in jobs}
    added, checked, failed = 0, 0, []
    from concurrent.futures import ThreadPoolExecutor
    def _get(src):
        try: return src, fetcher(src["url"]), None, src["url"]
        except Exception as e:
            if src.get("alt"):
                try: return src, fetcher(src["alt"]), None, src["alt"]
                except Exception as e2: return src, None, e2, src["alt"]
            return src, None, e, src["url"]
    if sources:
        with ThreadPoolExecutor(max_workers=8) as ex:
            fetched=list(ex.map(_get,sources))
    else:
        fetched=[]
    for src,html,err,url in fetched:
        if err is not None:
            failed.append(failure_record(src.get("org","?"), url, err, attempt_at)); continue
        checked += 1
        count = 0
        for href, text in parse_links(html):
            if count >= 8: break
            if not (12 <= len(text) <= 160): continue
            if not KEYWORDS.search(text) or SKIP.search(text): continue
            full = urllib.parse.urljoin(src["url"], href)
            if not full.startswith("http"): continue
            if not is_official_domain(full, src["url"]): continue
            jid = stable_job_id(src["org"], text, extract_last_date(text))
            if jid in seen: continue
            seen.add(jid); count += 1; added += 1
            last,dc,basis=extract_last_date_with_confidence(text)
            jobs.append(annotate_job({
                "id": jid, "title": text, "org": src["org"], "cat": src["cat"],
                "state": src["state"], "posts": extract_posts(text), "qual": "Check official notice",
                "level": "Check notice", "last": last, "portal": urllib.parse.urlparse(full).netloc,
                "apply_url": full, "status": "auto", "found_on": today,
                "last_date_confidence": dc, "last_date_basis": basis,
                "note": f"Auto-discovered {today} from official site — verify posts, eligibility and last date on the portal."},
                today=today, source_url=src["url"]))
    if fja_fn is not None:
        try:
            new_fja=fja_fn(seen); jobs.extend(new_fja); added+=len(new_fja)
        except Exception as e:
            failed.append(failure_record("FreeJobAlert", FJA_SITEMAP, e, attempt_at))
    if checked==0 and added==0:
        # Total failure: keep existing jobs untouched, only health fields move.
        return build_output(prev, copy.deepcopy(prev_jobs), 0, len(sources), failed, today, attempt_at)
    jobs=dedupe_jobs(jobs)
    cutoff = (date.today() - timedelta(days=60)).isoformat()
    jobs = [j for j in jobs if j.get("status") != "auto" or j.get("found_on", today) >= cutoff]
    jobs=[annotate_job(j,today=today) for j in jobs]
    jobs=[j for j in jobs if j["verification_status"]!="rejected"]
    if not jobs and prev_jobs:
        jobs=copy.deepcopy(prev_jobs)  # never overwrite valid data with empty
    return build_output(prev, jobs, checked, len(sources), failed, today, attempt_at)
def main():
    prev = json.loads(JOBS_FILE.read_text()) if JOBS_FILE.exists() else {"jobs": []}
    data = run_pipeline(SOURCES, prev, fja_fn=fja_discovery)
    tmp = JOBS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    tmp.replace(JOBS_FILE)  # atomic: no half-written jobs.json
    print(f"checked {data['sources_checked']}/{data['sources_total']} sources, "
          f"verified {data['jobs_verified']}, pending {data['jobs_pending_verification']}, "
          f"total {len(data['jobs'])} jobs, last_success_at={data['last_success_at']}")
    for f in data["sources_failed"]:
        print("failed:", f["source"], f["error_category"], f["http_status"], f["url"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
