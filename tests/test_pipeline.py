"""Stdlib unittest for pipeline reliability helpers. No network."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import scrape_jobs as sj

class TestDates(unittest.TestCase):
    def test_explicit_numeric(self):
        d,c,b=sj.extract_last_date_with_confidence("Last date: 15-01-2027 apply online")
        self.assertEqual(d,"2027-01-15"); self.assertGreaterEqual(c,0.8)
    def test_explicit_month_name(self):
        self.assertEqual(sj.extract_last_date("last date 3 Feb 2027"),"2027-02-03")
    def test_bare_date_not_guessed(self):
        d,c,_=sj.extract_last_date_with_confidence("Exam on 10-02-2027 at centre")
        self.assertEqual(d,""); self.assertEqual(c,0.0)
    def test_invalid_calendar_date(self):
        d,c,_=sj.extract_last_date_with_confidence("last date 31-02-2027")
        self.assertEqual(d,""); self.assertEqual(c,0.0)
    def test_empty(self):
        self.assertEqual(sj.extract_last_date(""),"")

class TestPostsAndNoise(unittest.TestCase):
    def test_posts(self):
        self.assertEqual(sj.extract_posts("Recruitment for 1,668 posts"),1668)
        self.assertIsNone(sj.extract_posts("Recruitment notification"))
    def test_noise_rejected(self):
        for t in ["SSC CGL Result declared","Admit Card download","Corrigendum notice"]:
            ok,conf,_=sj.classify_notice(t)
            self.assertFalse(ok,t); self.assertLessEqual(conf,0.05)
    def test_recruitment_classified(self):
        ok,conf,_=sj.classify_notice("Advertisement for recruitment of 500 posts, apply online")
        self.assertTrue(ok); self.assertGreater(conf,0.5)

class TestDomain(unittest.TestCase):
    def test_official_suffixes(self):
        for u in ["https://upsc.gov.in/x","https://psc.ap.gov.in","https://iit.ac.in/jobs"]:
            self.assertTrue(sj.is_official_domain(u),u)
    def test_non_official(self):
        for u in ["https://freejobalert.com/x","https://example.com","https://gov.in.evil.com/x",""]:
            self.assertFalse(sj.is_official_domain(u),u)
    def test_configured_source_host(self):
        self.assertTrue(sj.is_official_domain("https://www.ibps.in/crp","https://www.ibps.in/"))
        self.assertFalse(sj.is_official_domain("https://ibps.in.evil.com","https://www.ibps.in/"))

class TestVerification(unittest.TestCase):
    TODAY="2026-12-28"
    def test_curated_verified_no_faked_timestamp(self):
        j=sj.annotate_job({"title":"BHEL Trainee recruitment","org":"BHEL","status":"open","last":"2027-01-10","portal":"bhel.com"},today=self.TODAY)
        self.assertEqual(j["verification_status"],"verified"); self.assertIsNone(j["verified_at"])
    def test_auto_never_verified(self):
        j=sj.annotate_job({"title":"Recruitment advertisement apply online","org":"UPSC","status":"auto","last":"2027-01-10","apply_url":"https://upsc.gov.in/x","found_on":self.TODAY},today=self.TODAY)
        self.assertEqual(j["verification_status"],"pending_verification"); self.assertTrue(j["official_domain"])
    def test_auto_no_official_link_discovered(self):
        j=sj.annotate_job({"title":"Recruitment advertisement apply online","org":"?","status":"auto","last":"","apply_url":"https://freejobalert.com/x","found_on":self.TODAY},today=self.TODAY)
        self.assertEqual(j["verification_status"],"discovered")
    def test_expired(self):
        j=sj.annotate_job({"title":"Recruitment advertisement","org":"X","status":"auto","last":"2026-12-01","apply_url":"https://x.gov.in","found_on":"2026-11-01"},today=self.TODAY)
        self.assertEqual(j["verification_status"],"expired"); self.assertTrue(sj.is_expired(j,self.TODAY))
    def test_rejected_noise(self):
        j=sj.annotate_job({"title":"SSC Result and merit list declared","org":"SSC","status":"auto","last":"","found_on":self.TODAY},today=self.TODAY)
        self.assertEqual(j["verification_status"],"rejected")

class TestDedupe(unittest.TestCase):
    def test_curated_beats_auto(self):
        jobs=[{"title":"UP Police SI Recruitment","org":"UP Police","status":"auto"},
              {"title":"UP Police SI Recruitment!","org":"UP Police","status":"open"},
              {"title":"Other recruitment","org":"X","status":"auto"}]
        out=sj.dedupe_jobs(jobs)
        self.assertEqual(len(out),2)
        self.assertEqual(out[0]["status"],"open")

if __name__=="__main__":
    unittest.main()

import io, urllib.error
SRC={"org":"UPSC","cat":"Central","state":"All India","url":"https://upsc.gov.in/"}
CURATED={"title":"BHEL Trainee recruitment","org":"BHEL","status":"open","last":"2027-01-10","portal":"bhel.com"}
def http_err(code):
    return urllib.error.HTTPError("https://upsc.gov.in/",code,"err",{},io.BytesIO(b""))
class TestFetchRetry(unittest.TestCase):
    def test_http_404_not_retried(self):
        calls=[]
        def opener(req): calls.append(1); raise http_err(404)
        with self.assertRaises(urllib.error.HTTPError):
            sj.fetch("https://upsc.gov.in/",sleep=lambda s:None,opener=opener)
        self.assertEqual(len(calls),1)
    def test_http_503_retried_with_backoff(self):
        calls=[]; sleeps=[]
        def opener(req): calls.append(1); raise http_err(503)
        with self.assertRaises(urllib.error.HTTPError):
            sj.fetch("https://upsc.gov.in/",sleep=sleeps.append,opener=opener)
        self.assertEqual(len(calls),3); self.assertEqual(sleeps,[1,2])
    def test_timeout_category_and_retry(self):
        calls=[]
        def opener(req): calls.append(1); raise TimeoutError("timed out")
        with self.assertRaises(TimeoutError):
            sj.fetch("https://upsc.gov.in/",sleep=lambda s:None,opener=opener)
        self.assertEqual(len(calls),3)
        rec=sj.failure_record("UPSC","https://upsc.gov.in/",TimeoutError("t"),"2026-12-28T00:00:00+00:00")
        self.assertEqual(rec["error_category"],"timeout"); self.assertIsNone(rec["http_status"])
    def test_http_failure_record(self):
        rec=sj.failure_record("UPSC","https://upsc.gov.in/",http_err(403),"2026-12-28T00:00:00+00:00")
        self.assertEqual((rec["source"],rec["http_status"],rec["error_category"]),("UPSC",403,"http_error"))
        self.assertEqual(rec["timestamp"],"2026-12-28T00:00:00+00:00")
class TestParsingAndUrls(unittest.TestCase):
    def test_invalid_html(self):
        self.assertEqual(sj.parse_links(""),[]); self.assertEqual(sj.parse_links(None),[])
        self.assertEqual(sj.parse_links("<<<not html>>>"),[])
        self.assertEqual(sj.parse_links('<a href="/x">Recruitment notice</a>')[0][0],"/x")
    def test_missing_and_invalid_apply_url(self):
        self.assertEqual(sj.validate_apply_url({}),(False,"missing"))
        self.assertEqual(sj.validate_apply_url({"apply_url":"http://upsc.gov.in/x"}),(False,"not_https"))
        self.assertEqual(sj.validate_apply_url({"apply_url":"javascript:alert(1)"}),(False,"not_https"))
        self.assertEqual(sj.validate_apply_url({"apply_url":"https://nodot/x"}),(False,"invalid_host"))
        self.assertEqual(sj.validate_apply_url({"apply_url":"https://upsc.gov.in/x"}),(True,""))
    def test_stable_id(self):
        a=sj.stable_job_id("UPSC","Recruitment 2027","2027-01-10")
        self.assertEqual(a,sj.stable_job_id("upsc","Recruitment  2027!","2027-01-10"))
        self.assertNotEqual(a,sj.stable_job_id("UPSC","Recruitment 2027","2027-02-10"))
class TestRunPipeline(unittest.TestCase):
    TODAY="2026-12-28"; ATTEMPT="2026-12-28T15:00:00+00:00"
    def test_all_sources_failing_preserves_curated(self):
        prev={"jobs":[dict(CURATED)],"last_success_at":"2026-12-27T00:00:00+00:00"}
        def fetcher(url): raise http_err(503)
        out=sj.run_pipeline([SRC],prev,fetcher=fetcher,today=self.TODAY,attempt_at=self.ATTEMPT)
        self.assertEqual(out["jobs"],prev["jobs"])  # untouched
        self.assertEqual(out["sources_checked"],0); self.assertEqual(out["sources_total"],1)
        self.assertEqual(out["last_success_at"],"2026-12-27T00:00:00+00:00")  # not advanced
        self.assertEqual(out["last_attempt_at"],self.ATTEMPT)
        self.assertEqual(out["sources_failed"][0]["error_category"],"http_error")
        self.assertEqual(out["sources_failed"][0]["http_status"],503)
    def test_success_health_fields_and_duplicate(self):
        html='<a href="/notice">Advertisement recruitment 500 posts apply online last date 10-01-2027</a>'
        prev={"jobs":[dict(CURATED)],"last_success_at":None}
        out=sj.run_pipeline([SRC],prev,fetcher=lambda u:html,today=self.TODAY,attempt_at=self.ATTEMPT)
        self.assertEqual(out["sources_checked"],1); self.assertEqual(out["last_success_at"],self.ATTEMPT)
        self.assertEqual(out["jobs_verified"],1); self.assertEqual(out["jobs_pending_verification"],1)
        self.assertEqual(len(out["jobs"]),2)
        # rerun with same page: stable id dedupes, no duplicate added
        out2=sj.run_pipeline([SRC],out,fetcher=lambda u:html,today=self.TODAY,attempt_at=self.ATTEMPT)
        self.assertEqual(len(out2["jobs"]),2)
    def test_expired_labelled_not_verified(self):
        j=sj.annotate_job({"title":"Recruitment advertisement","org":"X","status":"open","last":"2026-01-01","portal":"x.gov.in"},today=self.TODAY)
        self.assertEqual(j["verification_status"],"expired")
