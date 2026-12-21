#!/usr/bin/env python3
"""Web_Lead Finder - check leads.json and build the lead list.

Usage:
  python build_list.py RUN_FOLDER [--strict] [--keep-captures] [--csv-sep ";"|","] [--today YYYY-MM-DD]

Reads RUN_FOLDER/leads.json (format: references/leads-format.md) and the page
captures in RUN_FOLDER/captures/.

Exit codes:
  0  lead-list.html and lead-list.csv were written (captures deleted unless --keep-captures)
  2  something needs fixing; the problems are listed and nothing was written
  3  nobody was left after the checks (outside the area / too old); nothing was written

Standard library only (Python 3.8+).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlparse

PLATFORMS = {
    "facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube",
    "forum": "Forum", "classifieds": "Classifieds", "other": "Web",
}
NEEDS_SITE = {"forum", "classifieds", "other"}
KINDS = {"post", "comment", "wanted_ad", "forum_post", "job_ad"}
AUDIENCES = ("person", "business")
CONTACT_DATA = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?:\+|00)\d[\d /-]{7,}\d")
CONFIDENCE = {"high", "medium", "low", "unknown"}
QUOTE_KEYS = ("problem", "wish", "objection")
EU = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV",
      "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}
COUNTRIES = {
    "AT": ("Austria", "Avstrija"), "BE": ("Belgium", "Belgija"), "BG": ("Bulgaria", "Bolgarija"),
    "HR": ("Croatia", "Hrvaška"), "CY": ("Cyprus", "Ciper"), "CZ": ("Czechia", "Češka"),
    "DK": ("Denmark", "Danska"), "EE": ("Estonia", "Estonija"), "FI": ("Finland", "Finska"),
    "FR": ("France", "Francija"), "DE": ("Germany", "Nemčija"), "GR": ("Greece", "Grčija"),
    "HU": ("Hungary", "Madžarska"), "IE": ("Ireland", "Irska"), "IT": ("Italy", "Italija"),
    "LV": ("Latvia", "Latvija"), "LT": ("Lithuania", "Litva"), "LU": ("Luxembourg", "Luksemburg"),
    "MT": ("Malta", "Malta"), "NL": ("Netherlands", "Nizozemska"), "PL": ("Poland", "Poljska"),
    "PT": ("Portugal", "Portugalska"), "RO": ("Romania", "Romunija"), "SK": ("Slovakia", "Slovaška"),
    "SI": ("Slovenia", "Slovenija"), "ES": ("Spain", "Španija"), "SE": ("Sweden", "Švedska"),
    "IS": ("Iceland", "Islandija"), "LI": ("Liechtenstein", "Lihtenštajn"), "NO": ("Norway", "Norveška"),
    "CH": ("Switzerland", "Švica"), "GB": ("United Kingdom", "Združeno kraljestvo"),
    "BA": ("Bosnia and Herzegovina", "Bosna in Hercegovina"), "RS": ("Serbia", "Srbija"),
    "ME": ("Montenegro", "Črna gora"), "MK": ("North Macedonia", "Severna Makedonija"),
    "AL": ("Albania", "Albanija"), "XK": ("Kosovo", "Kosovo"), "UA": ("Ukraine", "Ukrajina"),
    "MD": ("Moldova", "Moldavija"),
}
PLACEHOLDER = re.compile(r"\[[^\]]{1,40}\]|\{[^}]{1,40}\}|<[^>]{1,40}>|\bXXX\b|\bTODO\b")
CSV_RISKY = ("=", "+", "-", "@", "\t", "\r")

# Quotation marks, dashes and invisible spaces that differ between what Claude
# types and what a page shows. Letter case is NOT folded: quotes must match it.
TRANSLATE = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2039": "'", "\u203a": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"', "\u00ab": '"', "\u00bb": '"',
    "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u00a0": " ", "\u202f": " ", "\u200b": "", "\ufeff": "",
})

UI = {
    "en": {
        "title": "Potential customers: {n}",
        "found": "found {date}",
        "nothing_sent": "<b>Nothing has been sent.</b> Open each post, check the person is still a fit, adjust the "
                        "message if you like and send it yourself. Reply where they posted when you can; in groups, "
                        "check the rules about promotion first.",
        "privacy": "<b>Privacy:</b> this list holds personal data. Use it only to contact these people once about what "
                   "they asked for, and delete this folder (with the CSV) by <b>{date}</b>. If someone says no, "
                   "delete them straight away.",
        "all": "Everyone", "any_prio": "All priorities", "any_region": "All places", "hide_done": "Hide sent / not a fit",
        "verified": "checked against the page capture", "unverified": "not checked against a page capture",
        "problem": "Biggest problem", "wish": "What they wish they had", "objection": "What's stopping them",
        "why": "Why they fit", "unknown_place": "place unknown",
        "conf": {"high": "sure", "medium": "likely", "low": "guess", "unknown": ""},
        "evidence": "how we know", "in_group": "in the group", "commented_on": "Commented on",
        "post_by": "{a}'s post", "a_post": "a post",
        "message": "Direct message", "short": "Short public reply", "how": "How to send",
        "full": "Their full text", "open": "Open the post", "copy": "Copy message", "copy_short": "Copy reply",
        "copied": "Copied", "sent": "I sent it", "skip": "Not a fit", "note": "Your notes",
        "sensitive": "Sensitive topic: be extra gentle", "date_unknown": "date unknown",
        "insights": "What people around you say (no names kept)",
        "footer": "Made with the Web_Lead Finder skill for Claude. Read from public pages in your own browser; "
                  "nothing was liked, followed or sent.",
        "kind": {"comment": "comment", "post": "post", "wanted_ad": "wanted ad", "forum_post": "forum post", "job_ad": "job ad"},
        "aud": {"person": "Person", "business": "Business"}, "any_aud": "People and businesses",
        "intent": {3: "asking for it now", 2: "has the problem", 1: "mentions the topic"},
        "prio": "Priority", "no_name": "name not shown", "platforms": {},
    },
    "sl": {
        "title": "Potencialne stranke: {n}",
        "found": "najdeno {date}",
        "nothing_sent": "<b>Nič ni bilo poslano.</b> Odprite vsako objavo, preverite, ali oseba še ustreza, po želji "
                        "prilagodite sporočilo in ga pošljite sami. Kadar lahko, odgovorite tam, kjer je oseba pisala; "
                        "v skupinah najprej preverite pravila glede oglaševanja.",
        "privacy": "<b>Zasebnost:</b> seznam vsebuje osebne podatke. Uporabite ga le za enkraten stik glede tega, kar so "
                   "ljudje iskali, in to mapo (skupaj z datoteko CSV) izbrišite do <b>{date}</b>. Če kdo odkloni, "
                   "ga takoj izbrišite.",
        "all": "Vsi", "any_prio": "Vse prednosti", "any_region": "Vsi kraji", "hide_done": "Skrij poslane / neustrezne",
        "verified": "preverjeno s shranjeno kopijo strani", "unverified": "ni preverjeno s shranjeno kopijo strani",
        "problem": "Največja težava", "wish": "Kaj si želijo", "objection": "Kaj jih zadržuje",
        "why": "Zakaj ustreza", "unknown_place": "kraj neznan",
        "conf": {"high": "zanesljivo", "medium": "verjetno", "low": "ugibanje", "unknown": ""},
        "evidence": "dokaz", "in_group": "v skupini", "commented_on": "Komentar pod",
        "post_by": "objavo osebe {a}", "a_post": "objavo",
        "message": "Zasebno sporočilo", "short": "Kratek javni odgovor", "how": "Kako poslati",
        "full": "Celotno besedilo", "open": "Odpri objavo", "copy": "Kopiraj sporočilo", "copy_short": "Kopiraj odgovor",
        "copied": "Kopirano", "sent": "Poslano", "skip": "Ne ustreza", "note": "Vaše opombe",
        "sensitive": "Občutljiva tema: bodite posebej obzirni", "date_unknown": "datum neznan",
        "insights": "Kaj pravijo ljudje v vaši okolici (brez imen)",
        "footer": "Izdelano s Claudovo veščino Web_Lead Finder. Prebrano z javnih strani v vašem brskalniku; "
                  "nič ni bilo všečkano, sledeno ali poslano.",
        "kind": {"comment": "komentar", "post": "objava", "wanted_ad": "oglas »iščem«", "forum_post": "objava na forumu",
                 "job_ad": "zaposlitveni oglas"},
        "aud": {"person": "Posameznik", "business": "Podjetje"}, "any_aud": "Posamezniki in podjetja",
        "intent": {3: "išče zdaj", 2: "ima težavo", 1: "omenja temo"},
        "prio": "Prednost", "no_name": "ime ni prikazano", "platforms": {"forum": "Forumi", "classifieds": "Oglasi", "other": "Splet"},
    },
}


# ---------------------------------------------------------------- helpers

class Problems(list):
    def add(self, tag, msg):
        self.append("%s: %s" % (tag, msg))


def die(msg, code=2):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


def norm(s, fold=False):
    """Normalise quotation marks, dashes and spaces (and optionally case)."""
    s = unicodedata.normalize("NFKC", s or "").translate(TRANSLATE).replace("\u2026", "...")
    s = re.sub(r"\s+", " ", s).strip()
    return s.casefold() if fold else s


def clean_quote(q):
    q = (q or "").strip()
    q = re.sub(r'^[\s"\'\u201c\u201d\u201e\u2018\u2019\u00bb\u00ab]+|[\s"\'\u201c\u201d\u201e\u2018\u2019\u00bb\u00ab]+$', "", q)
    q = re.sub(r"^(\.\.\.|\u2026)\s*|\s*(\.\.\.|\u2026)$", "", q)
    return q.strip()


def as_list(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [v] if v.strip() else []
    if isinstance(v, list):
        return [x for x in v if isinstance(x, str) and x.strip()]
    return []


def safe_url(u):
    u = (u or "").strip()
    if not u:
        return ""
    p = urlparse(u)
    return u if p.scheme in ("http", "https") and p.netloc else None


def parse_date(s):
    s = (s or "").strip()
    for fmt, kind in (("%Y-%m-%d", "day"), ("%Y-%m", "month")):
        try:
            d = dt.datetime.strptime(s, fmt).date()
            return d if kind == "day" else d.replace(day=15)
        except ValueError:
            pass
    return None


def iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from iter_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_strings(v)


def load_captures(folder):
    """Return the normalised text of every capture, or None if there are none."""
    d = folder / "captures"
    if not d.is_dir():
        return None
    parts = []
    for p in sorted(d.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".json", ".txt", ".md", ".html", ".htm"):
            continue
        raw = p.read_text(encoding="utf-8", errors="replace")
        parts.append(raw)
        candidates = [raw]
        first = min([i for i in (raw.find("["), raw.find("{")) if i >= 0], default=-1)
        if first > 0:
            candidates.append(raw[first:raw.rfind("]" if raw[first] == "[" else "}") + 1])
        for c in candidates:
            try:
                parsed = json.loads(c)
            except (ValueError, TypeError):
                continue
            parts.extend(iter_strings(parsed))
            # Tool output is sometimes a JSON string that itself holds JSON.
            if isinstance(parsed, str):
                try:
                    parts.extend(iter_strings(json.loads(parsed)))
                except ValueError:
                    pass
            break
    if not parts:
        return None
    return " \x00 ".join(norm(p) for p in parts)


def country_name(code, lang):
    names = COUNTRIES.get(code)
    return names[1 if lang == "sl" else 0] if names else code


def fmt_date(d, lang):
    if not d:
        return ""
    return "%d. %d. %d" % (d.day, d.month, d.year) if lang == "sl" else d.isoformat()


# ---------------------------------------------------------------- checks

def service_area(biz):
    area = biz.get("service_area") or {}
    kind = (area.get("type") or "national").lower()
    countries = {str(c).upper() for c in as_list(area.get("countries"))}
    if "EU" in countries:
        countries = (countries - {"EU"}) | EU
    if "EUROPE" in countries:
        countries = set()
    return {
        "type": kind,
        "countries": countries,
        "towns": {norm(t, True) for t in as_list(area.get("towns"))},
        "regions": {norm(r, True) for r in as_list(area.get("regions"))},
    }


def place_points(loc, area):
    """Return (points, outside) for a lead's location."""
    country = loc["country"]
    if not country or loc["confidence"] == "unknown":
        return 0, False
    if area["countries"] and country not in area["countries"]:
        return 0, True
    has_local = area["towns"] or area["regions"]
    in_local = (loc["town"] and norm(loc["town"], True) in area["towns"]) or \
               (loc["region"] and norm(loc["region"], True) in area["regions"])
    pts = 2 if (in_local or not has_local) else 1
    if loc["confidence"] == "low":
        pts = min(pts, 1)
    return pts, False


def recency_points(age):
    if age is None:
        return 0
    return 2 if age <= 30 else 1 if age <= 120 else 0


def check_lead(i, lead, area, today, max_age, corpus, strict, problems, drops, warnings):
    if not isinstance(lead, dict):
        problems.add("lead %d" % i, "is not an object")
        return None
    src = lead.get("source") or {}
    tag = "lead %d (%s)" % (i, src.get("author") or "no name")
    platform = (src.get("platform") or "").lower()
    if platform not in PLATFORMS:
        problems.add(tag, "unknown platform %r (use one of: %s)" % (platform, ", ".join(PLATFORMS)))
        return None
    site = (src.get("site") or "").strip()
    if platform in NEEDS_SITE and not site:
        problems.add(tag, "needs source.site (for example \"med.over.net\" or \"Bolha\")")
    kind = (src.get("kind") or "post").lower()
    if kind not in KINDS:
        problems.add(tag, "unknown kind %r (use one of: %s)" % (kind, ", ".join(sorted(KINDS))))
    text = src.get("text") or ""
    if not text.strip():
        problems.add(tag, "source.text is empty")
        return None
    url = safe_url(src.get("url"))
    if not url:
        problems.add(tag, "source.url must be a full http(s) link")
    author_url = safe_url(src.get("author_url"))
    if author_url is None:
        problems.add(tag, "source.author_url must be an http(s) link or empty")
        author_url = ""

    ntext = norm(text)
    verified = None
    if corpus is not None:
        verified = ntext in corpus
        if not verified:
            msg = "their text was not found in any capture; copy source.text again exactly from captures/"
            if strict:
                problems.add(tag, msg)
            else:
                warnings.append("%s: %s" % (tag, msg))
    elif strict:
        problems.add(tag, "--strict needs the captures/ folder")

    quotes = {}
    for key in QUOTE_KEYS:
        quotes[key] = []
        for q in as_list(lead.get(key)):
            cq = clean_quote(q)
            if not cq:
                continue
            if len(cq.split()) < 2 and len(cq) < 10:
                problems.add(tag, 'the %s quote "%s" is too short to mean anything; quote at least two words' % (key, cq))
            elif norm(cq) not in ntext:
                hint = " (the letter case differs)" if norm(cq, True) in norm(text, True) else ""
                problems.add(tag, 'this %s quote isn\'t word for word in their text%s: "%s"' % (key, hint, cq[:120]))
            else:
                quotes[key].append(cq)
    if not any(as_list(lead.get(k)) for k in QUOTE_KEYS):
        problems.add(tag, "needs at least one quote in problem, wish or objection")

    intent = lead.get("intent")
    if intent not in (1, 2, 3):
        problems.add(tag, "intent must be 1, 2 or 3")
        intent = 1

    raw_loc = lead.get("location") or {}
    loc = {
        "country": (raw_loc.get("country") or "").strip().upper(),
        "region": (raw_loc.get("region") or "").strip(),
        "town": (raw_loc.get("town") or "").strip(),
        "confidence": (raw_loc.get("confidence") or "unknown").strip().lower(),
        "evidence": as_list(raw_loc.get("evidence")),
    }
    if loc["confidence"] not in CONFIDENCE:
        problems.add(tag, "location.confidence must be high, medium, low or unknown")
        loc["confidence"] = "unknown"
    if loc["country"] and not re.fullmatch(r"[A-Z]{2}", loc["country"]):
        problems.add(tag, "location.country must be a two-letter code such as SI, AT or HR")
    if loc["confidence"] != "unknown":
        if not loc["evidence"]:
            problems.add(tag, "location needs evidence: the exact words that show where they are")
        on = src.get("on") or {}
        haystack = norm(" \x00 ".join([text, on.get("text") or "", src.get("group") or "",
                                       src.get("author_location") or "", unquote(src.get("url") or "")]), True)
        for ev in loc["evidence"]:
            if norm(clean_quote(ev), True) not in haystack:
                problems.add(tag, 'location evidence "%s" isn\'t in their text, the post title, the group name, '
                                  'their profile location or the link' % ev[:80])

    message = (lead.get("message") or "").strip()
    short = (lead.get("short_reply") or "").strip()
    if not message:
        problems.add(tag, "needs a message")
    for label, m in (("message", message), ("short_reply", short)):
        hit = PLACEHOLDER.search(m)
        if hit:
            problems.add(tag, "%s still has a placeholder: %s" % (label, hit.group(0)))
    if len(message.split()) > 120:
        warnings.append("%s: the message is %d words; aim for under 80" % (tag, len(message.split())))

    posted = parse_date(src.get("posted"))
    if (src.get("posted") or "").strip() and not posted:
        problems.add(tag, "source.posted must be YYYY-MM-DD or YYYY-MM (put the page's text in posted_raw)")
    age = (today - posted).days if posted else None
    if age is not None and age < -1:
        problems.add(tag, "source.posted is in the future")

    audience = (lead.get("audience") or "person").strip().lower()
    if audience not in AUDIENCES:
        problems.add(tag, 'audience must be "person" or "business"')
        audience = "person"
    comp = lead.get("company") or {}
    if not isinstance(comp, dict):
        problems.add(tag, "company must be an object with name and website")
        comp = {}
    company = (comp.get("name") or "").strip()
    company_site = safe_url(comp.get("website"))
    if company_site is None:
        problems.add(tag, "company.website must be the company's own http(s) link, or empty")
        company_site = ""
    if CONTACT_DATA.search(company) or "@" in (company_site or ""):
        problems.add(tag, "company holds an e-mail address or phone number; store only the company name and website")
    if audience == "business" and not (company or src.get("author")):
        problems.add(tag, "a business lead needs company.name (or source.author)")

    pts_place, outside = place_points(loc, area)
    if outside:
        drops.append("%s: in %s, outside the service area" % (tag, loc["country"]))
        return None
    if age is not None and age > max_age:
        drops.append("%s: posted %d days ago (limit %d)" % (tag, age, max_age))
        return None

    score = intent * 2 + pts_place + recency_points(age)
    prio = "A" if score >= 8 else "B" if score >= 6 else "C"
    on = src.get("on") or {}
    lead_id = lead.get("id") or hashlib.sha1(
        "|".join([platform, (src.get("author") or "").casefold(), url or "", ntext[:300]]).encode("utf-8")).hexdigest()[:12]
    return {
        "id": str(lead_id), "platform": platform, "site": site or PLATFORMS[platform], "kind": kind,
        "author": (src.get("author") or "").strip(), "author_url": author_url, "url": url or "",
        "group": (src.get("group") or "").strip(), "posted": posted, "posted_raw": (src.get("posted_raw") or "").strip(),
        "text": text, "on_author": (on.get("author") or "").strip(), "on_text": (on.get("text") or "").strip(),
        "language": (lead.get("language") or "").strip(), "loc": loc, "intent": intent,
        "sensitive": bool(lead.get("sensitive")), "why": (lead.get("why") or "").strip(),
        "message": message, "short": short, "send_how": (lead.get("send_how") or "").strip(),
        "score": score, "prio": prio, "verified": verified, "audience": audience,
        "company": company, "company_site": company_site, **quotes,
    }


def check_insights(data, problems):
    out = []
    for t_i, theme in enumerate(data.get("insights") or [], 1):
        if not isinstance(theme, dict) or not (theme.get("theme") or "").strip():
            problems.add("insight %d" % t_i, "needs a theme")
            continue
        quotes = []
        for q_i, q in enumerate(theme.get("quotes") or [], 1):
            tag = "insight %d quote %d" % (t_i, q_i)
            cq, st = clean_quote((q or {}).get("quote")), (q or {}).get("source_text") or ""
            if not cq or norm(cq) not in norm(st):
                problems.add(tag, "the quote must be word for word in its source_text")
                continue
            url = safe_url(q.get("url"))
            if url is None:
                problems.add(tag, "url must be an http(s) link or empty")
                continue
            quotes.append({"quote": cq, "url": url})
        if quotes:
            out.append({"theme": theme["theme"].strip(), "quotes": quotes})
    return out


# ---------------------------------------------------------------- output

def csv_cell(v):
    v = "" if v is None else str(v)
    return "'" + v if v.startswith(CSV_RISKY) else v


def write_csv(path, rows, sep, lang):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=sep, quoting=csv.QUOTE_MINIMAL)
        w.writerow(["Priority", "Score", "Name", "Source", "Kind", "Town", "Region", "Country", "Location confidence",
                    "Location evidence", "Posted", "Intent", "Biggest problem", "What they wish they had",
                    "What's stopping them", "Direct message", "Short public reply", "How to send", "Post link",
                    "Profile link", "Language", "Checked against capture", "Audience", "Company",
                    "Company website", "Their full text"])
        for r in rows:
            loc = r["loc"]
            w.writerow([csv_cell(x) for x in [
                r["prio"], r["score"], r["author"], r["site"], r["kind"], loc["town"], loc["region"],
                country_name(loc["country"], lang) if loc["country"] else "", loc["confidence"],
                " | ".join(loc["evidence"]), r["posted"].isoformat() if r["posted"] else r["posted_raw"], r["intent"],
                " | ".join(r["problem"]), " | ".join(r["wish"]), " | ".join(r["objection"]), r["message"], r["short"],
                r["send_how"], r["url"], r["author_url"], r["language"],
                {True: "yes", False: "NO", None: "no capture"}[r["verified"]], r["audience"], r["company"],
                r["company_site"], r["text"]]])


CSS = """
:root{--bg:#f5f6fa;--card:#fff;--ink:#151821;--muted:#5a6072;--line:#e1e4ec;--accent:#1d5bd8;--good:#11845b;--warn:#a15c00;--a:#11845b;--b:#1d5bd8;--c:#6b7280}
@media (prefers-color-scheme:dark){:root{--bg:#0f1117;--card:#181b24;--ink:#eef0f6;--muted:#a3a9b8;--line:#2a2f3c;--accent:#7aa2ff;--good:#4fd39c;--warn:#f0b35a;--a:#4fd39c;--b:#7aa2ff;--c:#9ca3af}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:900px;margin:0 auto;padding:28px 16px 60px}h1{font-size:30px;line-height:1.2;margin:0 0 6px}.sub{color:var(--muted);margin:0 0 16px}
.stats{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.stat{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:5px 13px;font-size:15px}
.note{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:12px;padding:12px 16px;margin:0 0 12px;font-size:15px}
.note.priv{border-left-color:var(--warn)}
.filters{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:16px 0 18px}
.filters button,.filters select{font:inherit;font-size:15px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 14px;cursor:pointer}
.filters button.on{background:var(--ink);color:var(--bg)}.filters label{font-size:15px;color:var(--muted);display:flex;gap:6px;align-items:center}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;margin:0 0 16px}.card.done{opacity:.5}
.top{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin-bottom:6px}
.badge{font-size:12px;font-weight:700;letter-spacing:.03em;color:#fff;border-radius:6px;padding:3px 8px;background:#555}
.facebook{background:#1877f2}.instagram{background:#c13584}.tiktok{background:#111}.youtube{background:#e00}.forum{background:#6d4aff}.classifieds{background:#e07a00}.other{background:#555}
@media (prefers-color-scheme:dark){.tiktok{background:#444}}
.prio{font-weight:800;border-radius:6px;padding:2px 8px;font-size:13px;color:#fff}.prio.A{background:var(--a)}.prio.B{background:var(--b)}.prio.C{background:var(--c)}
.who{font-weight:700;font-size:18px}.who a{color:inherit}.when{color:var(--muted);font-size:14px}
.place{font-size:15px;margin:2px 0 8px}.place small{color:var(--muted)}
.ctx{color:var(--muted);font-size:14px;margin:0 0 8px}.sens{color:var(--warn);font-size:14px;font-weight:600;margin:6px 0}
.q{margin:8px 0 0}.q h3{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:0 0 3px}
.q blockquote{margin:0 0 5px;padding:1px 0 1px 12px;border-left:3px solid var(--line)}
.why{font-size:14px;color:var(--muted);margin:10px 0 0}
.msg h4{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:14px 0 4px}
.msgtext{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:12px 14px;white-space:pre-wrap}
.how{font-size:14px;color:var(--muted);margin:6px 0 0}
details{margin:10px 0 0;font-size:14px;color:var(--muted)}details p{white-space:pre-wrap;margin:6px 0 0}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 0;align-items:center}
.btn{font:inherit;font-size:15px;font-weight:600;border-radius:10px;padding:8px 14px;cursor:pointer;text-decoration:none;border:1px solid var(--accent);background:var(--accent);color:#fff}
.btn.ghost{background:transparent;color:var(--accent)}.chk{font-size:14px;color:var(--muted);display:flex;gap:6px;align-items:center;cursor:pointer}
textarea.notes{width:100%;margin-top:10px;font:inherit;font-size:14px;border:1px solid var(--line);border-radius:10px;padding:8px;background:var(--bg);color:var(--ink);min-height:38px}
.biz{margin:0 0 6px;font-weight:600}.biz a{color:var(--accent)}.aud{font-size:12px;font-weight:700;letter-spacing:.03em;border:1px solid var(--accent);color:var(--accent);border-radius:6px;padding:2px 7px;margin-right:6px}
.ver{font-size:12px;color:var(--muted);margin-top:8px}.ver.bad{color:var(--warn)}
.ins{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:24px 0}.ins h2{font-size:20px;margin:0 0 8px}
.ins h3{font-size:16px;margin:12px 0 4px}footer{color:var(--muted);font-size:13px;margin-top:28px}
"""

JS = """
const KEY='web-lead-finder:'+document.body.dataset.run;let st={};try{st=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
const cards=[...document.querySelectorAll('.card')];const f={p:'all',prio:'all',reg:'all',aud:'all',hide:false};
function apply(){cards.forEach(c=>{const s=st[c.dataset.id]||{};const ok=(f.p==='all'||c.dataset.p===f.p)&&(f.prio==='all'||c.dataset.prio===f.prio)&&(f.reg==='all'||c.dataset.reg===f.reg)&&(f.aud==='all'||c.dataset.aud===f.aud)&&!(f.hide&&(s.sent||s.skip));c.style.display=ok?'':'none'})}
cards.forEach(c=>{const s=st[c.dataset.id]=st[c.dataset.id]||{};const sent=c.querySelector('.sent'),skip=c.querySelector('.skip'),note=c.querySelector('.notes');
const mark=()=>c.classList.toggle('done',!!(s.sent||s.skip));sent.checked=!!s.sent;skip.checked=!!s.skip;note.value=s.note||'';mark();
sent.addEventListener('change',()=>{s.sent=sent.checked;mark();save();apply()});skip.addEventListener('change',()=>{s.skip=skip.checked;mark();save();apply()});
note.addEventListener('input',()=>{s.note=note.value;save()})});
document.querySelectorAll('button.copy').forEach(b=>b.addEventListener('click',async()=>{const t=b.closest('.card').querySelector(b.dataset.t).innerText;
try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()}
const o=b.textContent;b.textContent=b.dataset.ok;setTimeout(()=>b.textContent=o,1400)}));
document.querySelectorAll('.filters button[data-p]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.filters button[data-p]').forEach(x=>x.classList.remove('on'));b.classList.add('on');f.p=b.dataset.p;apply()}));
const ps=document.getElementById('fprio'),rs=document.getElementById('freg'),hd=document.getElementById('fhide'),as=document.getElementById('faud');
as&&as.addEventListener('change',()=>{f.aud=as.value;apply()});
ps&&ps.addEventListener('change',()=>{f.prio=ps.value;apply()});rs&&rs.addEventListener('change',()=>{f.reg=rs.value;apply()});hd&&hd.addEventListener('change',()=>{f.hide=hd.checked;apply()});
"""


def e(s):
    return html.escape("" if s is None else str(s), quote=True)


def place_label(loc, lang):
    bits = [b for b in (loc["town"], loc["region"]) if b]
    if loc["country"]:
        bits.append(country_name(loc["country"], lang))
    return ", ".join(bits)


def write_html(path, rows, insights, biz, ui, lang, today, delete_by, run_id):
    name = biz.get("name") or biz.get("website") or "your business"
    per_platform, per_prio, regions = {}, {"A": 0, "B": 0, "C": 0}, {}
    per_aud = {a: sum(1 for r in rows if r["audience"] == a) for a in AUDIENCES}
    both = all(per_aud.values())
    for r in rows:
        per_platform[r["platform"]] = per_platform.get(r["platform"], 0) + 1
        per_prio[r["prio"]] += 1
        reg = r["loc"]["region"] or r["loc"]["town"] or ""
        if reg:
            regions[reg] = regions.get(reg, 0) + 1
    o = ["<!doctype html><html lang='%s'><head><meta charset='utf-8'>"
         "<meta name='viewport' content='width=device-width,initial-scale=1'><meta name='robots' content='noindex'>" % lang,
         "<title>%s: %s</title><style>%s</style></head><body data-run='%s'><main>" % (
             e(ui["title"].format(n=len(rows))), e(name), CSS, e(run_id)),
         "<h1>%s</h1>" % e(ui["title"].format(n=len(rows))),
         "<p class='sub'>%s%s &middot; %s</p>" % (e(name), (" &middot; " + e(biz.get("sells"))) if biz.get("sells") else "",
                                                 e(ui["found"].format(date=fmt_date(today, lang)))),
         "<div class='stats'>%s%s</div>" % (
             "".join("<span class='stat'>%s %s: <b>%d</b></span>" % (e(ui["prio"]), p, n) for p, n in per_prio.items() if n),
             "".join("<span class='stat'>%s: <b>%d</b></span>" % (e(ui["platforms"].get(p, PLATFORMS[p])), n) for p, n in per_platform.items())
             + ("".join("<span class='stat'>%s: <b>%d</b></span>" % (e(ui["aud"][a]), n) for a, n in per_aud.items()) if both else "")),
         "<div class='note'>%s</div>" % ui["nothing_sent"],
         "<div class='note priv'>%s</div>" % ui["privacy"].format(date=e(fmt_date(delete_by, lang)))]
    flt = ["<div class='filters'><button class='on' data-p='all'>%s (%d)</button>" % (e(ui["all"]), len(rows))]
    flt += ["<button data-p='%s'>%s (%d)</button>" % (p, e(ui["platforms"].get(p, PLATFORMS[p])), n) for p, n in per_platform.items()]
    flt.append("<select id='fprio'><option value='all'>%s</option>%s</select>" % (
        e(ui["any_prio"]), "".join("<option value='%s'>%s %s</option>" % (p, e(ui["prio"]), p) for p, n in per_prio.items() if n)))
    if regions:
        flt.append("<select id='freg'><option value='all'>%s</option>%s</select>" % (
            e(ui["any_region"]), "".join("<option value='%s'>%s (%d)</option>" % (e(k), e(k), v) for k, v in sorted(regions.items()))))
    if both:
        flt.append("<select id='faud'><option value='all'>%s</option>%s</select>" % (
            e(ui["any_aud"]), "".join("<option value='%s'>%s (%d)</option>" % (a, e(ui["aud"][a]), n) for a, n in per_aud.items())))
    flt.append("<label><input type='checkbox' id='fhide'> %s</label></div>" % e(ui["hide_done"]))
    o.append("".join(flt))

    for r in rows:
        loc = r["loc"]
        who = ("<a href='%s' target='_blank' rel='noopener noreferrer'>%s</a>" % (e(r["author_url"]), e(r["author"] or ui["no_name"]))
               if r["author_url"] else e(r["author"] or ui["no_name"]))
        when = fmt_date(r["posted"], lang) if r["posted"] else (r["posted_raw"] or ui["date_unknown"])
        badge = r["site"] if r["platform"] in NEEDS_SITE else PLATFORMS[r["platform"]]
        o.append("<article class='card' data-id='%s' data-p='%s' data-prio='%s' data-reg='%s' data-aud='%s'>" % (
            e(r["id"]), r["platform"], r["prio"], e(loc["region"] or loc["town"] or ""), r["audience"]))
        if r["audience"] == "business":
            cname = r["company"] or r["author"]
            clink = ("<a href='%s' target='_blank' rel='noopener noreferrer'>%s</a>" % (e(r["company_site"]), e(cname))
                     if r["company_site"] else e(cname))
            o.append("<p class='biz'><span class='aud'>%s</span> %s</p>" % (e(ui["aud"]["business"]), clink))
        o.append("<div class='top'><span class='prio %s' title='%s %d'>%s</span><span class='badge %s'>%s</span>"
                 "<span class='who'>%s</span><span class='when'>%s &middot; %s &middot; %s</span></div>" % (
                     r["prio"], e(ui["prio"]), r["score"], r["prio"], r["platform"], e(badge.upper()), who,
                     e(ui["kind"].get(r["kind"], r["kind"])), e(when), e(ui["intent"][r["intent"]])))
        place = place_label(loc, lang)
        if place:
            conf = ui["conf"].get(loc["confidence"], "")
            ev = ("; %s: &ldquo;%s&rdquo;" % (e(ui["evidence"]), "&rdquo;, &ldquo;".join(e(x) for x in loc["evidence"]))
                  if loc["evidence"] else "")
            o.append("<p class='place'><b>%s</b> <small>(%s%s)</small></p>" % (e(place), e(conf), ev))
        else:
            o.append("<p class='place'><small>%s</small></p>" % e(ui["unknown_place"]))
        ctx = []
        if r["group"]:
            ctx.append("%s %s" % (e(ui["in_group"]), e(r["group"])))
        if r["kind"] == "comment" and (r["on_author"] or r["on_text"]):
            ctx.append("%s %s%s" % (e(ui["commented_on"]),
                                    e(ui["post_by"].format(a=r["on_author"])) if r["on_author"] else e(ui["a_post"]),
                                    (": &ldquo;%s&rdquo;" % e(r["on_text"][:160])) if r["on_text"] else ""))
        if ctx:
            o.append("<p class='ctx'>%s</p>" % " &middot; ".join(ctx))
        if r["sensitive"]:
            o.append("<p class='sens'>%s</p>" % e(ui["sensitive"]))
        for key in QUOTE_KEYS:
            if r[key]:
                o.append("<div class='q'><h3>%s</h3>%s</div>" % (
                    e(ui[key]), "".join("<blockquote>&ldquo;%s&rdquo;</blockquote>" % e(q) for q in r[key])))
        if r["why"]:
            o.append("<p class='why'>%s: %s</p>" % (e(ui["why"]), e(r["why"])))
        o.append("<div class='msg'><h4>%s</h4><div class='msgtext m1'>%s</div>" % (e(ui["message"]), e(r["message"])))
        if r["short"]:
            o.append("<h4>%s</h4><div class='msgtext m2'>%s</div>" % (e(ui["short"]), e(r["short"])))
        o.append("</div>")
        if r["send_how"]:
            o.append("<p class='how'>%s: %s</p>" % (e(ui["how"]), e(r["send_how"])))
        o.append("<details><summary>%s</summary><p>%s</p></details>" % (e(ui["full"]), e(r["text"])))
        btns = ["<a class='btn' href='%s' target='_blank' rel='noopener noreferrer'>%s</a>" % (e(r["url"]), e(ui["open"])),
                "<button class='btn ghost copy' data-t='.m1' data-ok='%s'>%s</button>" % (e(ui["copied"]), e(ui["copy"]))]
        if r["short"]:
            btns.append("<button class='btn ghost copy' data-t='.m2' data-ok='%s'>%s</button>" % (e(ui["copied"]), e(ui["copy_short"])))
        btns.append("<label class='chk'><input type='checkbox' class='sent'> %s</label>" % e(ui["sent"]))
        btns.append("<label class='chk'><input type='checkbox' class='skip'> %s</label>" % e(ui["skip"]))
        o.append("<div class='btns'>%s</div>" % "".join(btns))
        o.append("<textarea class='notes' placeholder='%s'></textarea>" % e(ui["note"]))
        if r["verified"] is not None:
            o.append("<p class='ver%s'>%s</p>" % ("" if r["verified"] else " bad", e(ui["verified" if r["verified"] else "unverified"])))
        o.append("</article>")

    if insights:
        o.append("<section class='ins'><h2>%s</h2>" % e(ui["insights"]))
        for t in insights:
            o.append("<h3>%s</h3>" % e(t["theme"]))
            for q in t["quotes"]:
                link = (" <a href='%s' target='_blank' rel='noopener noreferrer'>&#8599;</a>" % e(q["url"])) if q["url"] else ""
                o.append("<blockquote>&ldquo;%s&rdquo;%s</blockquote>" % (e(q["quote"]), link))
        o.append("</section>")
    o.append("<footer>%s</footer><script>%s</script></main></body></html>" % (e(ui["footer"]), JS))
    Path(path).write_text("\n".join(o), encoding="utf-8")


# ---------------------------------------------------------------- main

def main(argv=None):
    # Windows consoles default to a legacy code page; Slovenian letters and emoji in
    # quotes would be garbled or crash the run. Always speak UTF-8.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Check leads.json and build the Web_Lead Finder list.")
    ap.add_argument("folder")
    ap.add_argument("--strict", action="store_true", help="every person's text must be found in a capture")
    ap.add_argument("--keep-captures", action="store_true", help="don't delete captures/ after a successful build")
    ap.add_argument("--csv-sep", default=";", choices=[";", ","], help="CSV separator (default ; for European Excel)")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD), for tests")
    args = ap.parse_args(argv)

    folder = Path(args.folder)
    path = folder / "leads.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        die("Can't find %s" % path)
    except json.JSONDecodeError as ex:
        die("%s is not valid JSON: %s" % (path, ex))
    if not isinstance(data, dict):
        die("%s must hold one JSON object" % path)

    biz = data.get("business") or {}
    today = parse_date(args.today or data.get("run_date") or "") or dt.date.today()
    lang = "sl" if (biz.get("language") or "").lower().startswith("sl") else "en"
    ui = UI[lang]
    try:
        max_age = int(biz.get("max_age_days") or 365)
        retention = int(biz.get("retention_days") or 30)
    except (TypeError, ValueError):
        die("business.max_age_days and business.retention_days must be whole numbers")
    area = service_area(biz)
    corpus = load_captures(folder)

    problems, drops, warnings, rows, seen = Problems(), [], [], [], {}
    for i, lead in enumerate(data.get("leads") or [], 1):
        row = check_lead(i, lead, area, today, max_age, corpus, args.strict, problems, drops, warnings)
        if not row:
            continue
        key = (row["platform"], row["site"].casefold(), row["author"].casefold())
        if row["author"] and key in seen:
            other = seen[key]
            better = (row["score"], sum(len(row[k]) for k in QUOTE_KEYS)) > \
                     (other["score"], sum(len(other[k]) for k in QUOTE_KEYS))
            print("note: %s appears twice on %s; keeping the stronger entry" % (row["author"], row["site"]))
            if better:
                rows[rows.index(other)] = row
                seen[key] = row
            continue
        seen[key] = row
        rows.append(row)
    insights = check_insights(data, problems)

    if problems:
        print("Fix these and run again (nothing was written):", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        sys.exit(2)
    for d in drops:
        print("dropped: " + d)
    for w in warnings:
        print("warning: " + w)
    if not rows:
        die("Nobody is left on the list, so there is nothing to build. Tell the user honestly who was found, "
            "why they didn't fit, and what to try next.", code=3)

    rows.sort(key=lambda r: (-r["score"], -(r["posted"].toordinal() if r["posted"] else 0)))
    delete_by = today + dt.timedelta(days=retention)
    run_id = hashlib.sha1(("%s|%s" % (folder.resolve().name, today)).encode("utf-8")).hexdigest()[:10]
    write_csv(folder / "lead-list.csv", rows, args.csv_sep, lang)
    write_html(folder / "lead-list.html", rows, insights, biz, ui, lang, today, delete_by, run_id)

    if corpus is not None and not args.keep_captures:
        shutil.rmtree(folder / "captures", ignore_errors=True)
        captures_note = "captures checked and deleted"
    elif corpus is not None:
        captures_note = "captures kept (--keep-captures)"
    else:
        captures_note = "NO captures found: quotes were checked against leads.json only"

    prio = {p: sum(1 for r in rows if r["prio"] == p) for p in "ABC"}
    plat = {}
    for r in rows:
        plat[r["site"]] = plat.get(r["site"], 0) + 1
    unverified = sum(1 for r in rows if r["verified"] is False)
    print("Lead list: %d people (priority A %d, B %d, C %d)" % (len(rows), prio["A"], prio["B"], prio["C"]))
    print("By source: " + ", ".join("%s %d" % kv for kv in plat.items()))
    print("Dropped: %d; insight themes: %d; %s%s" % (
        len(drops), len(insights), captures_note,
        ("; %d people NOT found in captures" % unverified) if unverified else ""))
    print("Delete the list by: %s" % delete_by.isoformat())
    print("Open: %s" % (folder / "lead-list.html"))
    print("Spreadsheet: %s" % (folder / "lead-list.csv"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
