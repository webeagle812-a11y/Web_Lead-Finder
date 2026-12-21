"""Tests for scripts/build_list.py.  Run:  python -m unittest discover -s tests -v"""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_list.py"
SAMPLE = ROOT / "examples" / "sample-run"


class BuildListTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.run_dir = self.tmp / "run"
        shutil.copytree(SAMPLE, self.run_dir)
        self.data = json.loads((self.run_dir / "leads.json").read_text(encoding="utf-8"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def save(self):
        (self.run_dir / "leads.json").write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")

    def build(self, *extra):
        p = subprocess.run([sys.executable, str(SCRIPT), str(self.run_dir), "--today", "2026-12-21", *extra],
                           capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout + p.stderr

    # -- happy path -------------------------------------------------------

    def test_sample_builds(self):
        code, out = self.build()
        self.assertEqual(code, 0, out)
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertIn("Potencialne stranke: 3", page)
        self.assertIn("Celje, Savinjska, Slovenija", page)
        self.assertIn("20. 1. 2027", page)  # delete-by date, 30 days after the run
        self.assertIn("preverjeno s shranjeno kopijo strani", page)
        self.assertIn("Serviserji ne povedo cene vnaprej", page)
        self.assertFalse((self.run_dir / "captures").exists(), "captures should be deleted")

    def test_ranking(self):
        self.build()
        with open(self.run_dir / "lead-list.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f, delimiter=";"))
        names = [r[2] for r in rows[1:]]
        prios = [r[0] for r in rows[1:]]
        self.assertEqual(names[0], "Ana Kos")          # intent 3, in town, last 30 days -> 10
        self.assertEqual(prios, ["A", "A", "A"])
        self.assertEqual(names[1], "")                # Bolha wanted ad: 3*2 + 2 + 2 = 10, older
        self.assertEqual(names[2], "Miha Zupan")      # intent 2 -> 8

    def test_unique_ids_for_same_post(self):
        self.data["leads"][1]["source"]["url"] = self.data["leads"][0]["source"]["url"]
        self.save()
        self.build()
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        ids = [chunk.split("'")[0] for chunk in page.split("data-id='")[1:]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_keep_captures(self):
        code, out = self.build("--keep-captures")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.run_dir / "captures").exists())

    # -- quotes and captures ---------------------------------------------

    def test_paraphrased_quote_fails(self):
        self.data["leads"][0]["problem"] = ["spet malo pušča"]
        self.save()
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("isn't word for word", out)
        self.assertFalse((self.run_dir / "lead-list.html").exists())

    def test_case_change_fails_with_hint(self):
        self.data["leads"][0]["problem"] = ["SPET PUŠČA SPODAJ"]
        self.save()
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("letter case differs", out)

    def test_curly_quotes_and_ellipsis_are_tolerated(self):
        self.data["leads"][0]["problem"] = ["\u201e...Spet pu\u0161\u010da spodaj\u201c"]
        self.save()
        code, out = self.build()
        self.assertEqual(code, 0, out)

    def test_too_short_quote_fails(self):
        self.data["leads"][0]["problem"] = ["Spet"]
        self.save()
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("too short", out)

    def test_text_not_in_capture_warns_or_fails_in_strict(self):
        lead = self.data["leads"][0]
        lead["source"]["text"] = lead["source"]["text"].replace("Celju", "Celju in okolici")
        self.save()
        code, out = self.build("--keep-captures")
        self.assertEqual(code, 0, out)
        self.assertIn("not found in any capture", out)
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertIn("ni preverjeno s shranjeno kopijo strani", page)
        code, out = self.build("--strict")
        self.assertEqual(code, 2)

    def test_no_captures_is_reported(self):
        shutil.rmtree(self.run_dir / "captures")
        code, out = self.build()
        self.assertEqual(code, 0, out)
        self.assertIn("NO captures found", out)

    # -- location, age, area ----------------------------------------------

    def test_location_evidence_must_exist(self):
        self.data["leads"][1]["location"]["evidence"] = ["iz Velenja"]
        self.save()
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("location evidence", out)

    def test_outside_country_is_dropped(self):
        lead = self.data["leads"][2]
        lead["location"] = {"country": "HR", "region": "", "town": "", "confidence": "high", "evidence": ["Šentjur"]}
        self.save()
        code, out = self.build()
        self.assertEqual(code, 0, out)
        self.assertIn("outside the service area", out)
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertIn("Potencialne stranke: 2", page)

    def test_old_post_is_dropped(self):
        self.data["leads"][0]["source"]["posted"] = "2024-01-10"
        self.save()
        code, out = self.build()
        self.assertEqual(code, 0, out)
        self.assertIn("days ago", out)

    def test_everyone_dropped_gives_exit_3(self):
        for lead in self.data["leads"]:
            lead["source"]["posted"] = "2020-01-01"
        self.save()
        code, out = self.build()
        self.assertEqual(code, 3)

    def test_low_confidence_ranks_lower(self):
        lead = self.data["leads"][1]
        lead["location"] = {"country": "SI", "region": "", "town": "", "confidence": "low", "evidence": ["Tud mene"]}
        self.save()
        self.build()
        with open(self.run_dir / "lead-list.csv", encoding="utf-8-sig", newline="") as f:
            rows = {r[2]: r for r in csv.reader(f, delimiter=";")}
        self.assertEqual(rows["Miha Zupan"][1], "7")  # 2*2 + 1 (low, same country) + 2

    # -- safety -------------------------------------------------------------

    def test_javascript_url_rejected(self):
        self.data["leads"][0]["source"]["author_url"] = "javascript:alert(1)"
        self.save()
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("author_url", out)

    def test_html_is_escaped(self):
        lead = self.data["leads"][0]
        lead["source"]["author"] = "<img src=x onerror=alert(1)>"
        self.save()
        code, out = self.build()
        self.assertEqual(code, 0, out)
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertNotIn("<img src=x", page)

    def test_csv_formula_cells_are_neutralised(self):
        self.data["leads"][1]["source"]["author"] = "@miha_z"
        self.save()
        self.build()
        raw = (self.run_dir / "lead-list.csv").read_text(encoding="utf-8-sig")
        self.assertIn("'@miha_z", raw)

    def test_comma_separator_option(self):
        code, out = self.build("--csv-sep", ",")
        self.assertEqual(code, 0, out)
        header = (self.run_dir / "lead-list.csv").read_text(encoding="utf-8-sig").splitlines()[0]
        self.assertTrue(header.startswith("Priority,Score,Name"))

    def test_placeholder_in_message_fails(self):
        self.data["leads"][0]["message"] += " [ime]"
        self.save()
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("placeholder", out)

    def test_duplicate_person_keeps_stronger(self):
        dup = json.loads(json.dumps(self.data["leads"][1]))
        dup["intent"] = 1
        self.data["leads"].append(dup)
        self.save()
        code, out = self.build()
        self.assertEqual(code, 0, out)
        self.assertIn("appears twice", out)
        with open(self.run_dir / "lead-list.csv", encoding="utf-8-sig", newline="") as f:
            rows = [r for r in csv.reader(f, delimiter=";") if r[2] == "Miha Zupan"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][11], "2")

    # -- business (B2B) mode ----------------------------------------------

    JOB_AD = ("Še vedno iščemo kuharja/kuharico za takojšnjo zaposlitev v Celju. Nujno! "
              "Na prejšnji oglas se ni nihče javil.")

    def add_business_lead(self, **changes):
        lead = {
            "audience": "business",
            "company": {"name": "Gostilna Primer", "website": "https://gostilna-primer.example"},
            "source": {"platform": "facebook", "kind": "job_ad", "author": "Gostilna Primer",
                       "author_url": "https://www.facebook.com/gostilnaprimer.example", "group": "Delo Celje in okolica",
                       "url": "https://www.facebook.com/groups/789/posts/1011/", "posted": "2026-12-18",
                       "text": self.JOB_AD},
            "language": "sl",
            "location": {"country": "SI", "region": "Savinjska", "town": "Celje", "confidence": "high",
                         "evidence": ["v Celju"]},
            "intent": 2,
            "problem": ["Na prejšnji oglas se ni nihče javil"],
            "wish": ["Še vedno iščemo kuharja/kuharico"],
            "message": "Pozdravljeni! V skupini ste napisali: »Na prejšnji oglas se ni nihče javil.« "
                       "Če ne želite, da vam še pišem, mi samo odpišite.",
            "send_how": "Zasebno sporočilo strani na Facebooku.",
        }
        for key, value in changes.items():
            lead[key] = value
        self.data["leads"].append(lead)
        self.data["business"]["audiences"] = ["people", "business"]
        (self.run_dir / "captures" / "03-facebook-job.json").write_text(
            json.dumps([{"meta": "Gostilna Primer · 3 d · " + self.JOB_AD}], ensure_ascii=False), encoding="utf-8")
        self.save()

    def test_business_lead_builds(self):
        self.add_business_lead()
        code, out = self.build()
        self.assertEqual(code, 0, out)
        self.assertNotIn("not found in any capture", out)
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertIn("data-aud='business'", page)
        self.assertIn("<span class='aud'>Podjetje</span>", page)
        self.assertIn("https://gostilna-primer.example", page)
        self.assertIn("id='faud'", page)                      # filter shown when both kinds exist
        self.assertIn("zaposlitveni oglas", page)
        with open(self.run_dir / "lead-list.csv", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f, delimiter=";"))
        header = rows[0]
        biz = [r for r in rows[1:] if r[header.index("Audience")] == "business"]
        self.assertEqual(len(biz), 1)
        self.assertEqual(biz[0][header.index("Company")], "Gostilna Primer")
        self.assertEqual(biz[0][header.index("Score")], "8")    # 2*2 + 2 (Celje) + 2 (3 days)

    def test_no_audience_filter_with_people_only(self):
        code, out = self.build()
        self.assertEqual(code, 0, out)
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertNotIn("id='faud'", page)

    def test_business_contact_data_rejected(self):
        self.add_business_lead(company={"name": "Gostilna Primer, info@gostilna.example", "website": ""})
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("e-mail address or phone number", out)

    def test_business_phone_rejected(self):
        self.add_business_lead(company={"name": "Gostilna Primer +386 41 123 456", "website": ""})
        code, out = self.build()
        self.assertEqual(code, 2)

    def test_business_bad_website_rejected(self):
        self.add_business_lead(company={"name": "Gostilna Primer", "website": "javascript:alert(1)"})
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("company.website", out)

    def test_bad_audience_rejected(self):
        self.add_business_lead(audience="company")
        code, out = self.build()
        self.assertEqual(code, 2)
        self.assertIn("audience must be", out)

    def test_english_page(self):
        self.data["business"]["language"] = "en"
        self.save()
        self.build()
        page = (self.run_dir / "lead-list.html").read_text(encoding="utf-8")
        self.assertIn("Potential customers: 3", page)
        self.assertIn("Celje, Savinjska, Slovenia", page)


if __name__ == "__main__":
    unittest.main()
