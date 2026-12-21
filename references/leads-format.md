# leads.json format

Save it as `<run folder>/leads.json` (UTF-8). The builder (`scripts/build_list.py`) checks it and explains anything that needs fixing.

```json
{
  "version": 2,
  "run_date": "2026-12-21",
  "business": {
    "name": "Servis Novak",
    "website": "https://servis-novak.si",
    "sells": "Popravila gospodinjskih aparatov na domu",
    "buyers": "Gospodinjstva v Celju z okolico",
    "audiences": ["people", "business"],
    "language": "sl",
    "owner_first_name": "Marko",
    "retention_days": 30,
    "max_age_days": 365,
    "service_area": {
      "type": "local",
      "countries": ["SI"],
      "regions": ["Savinjska"],
      "towns": ["Celje", "Žalec", "Vojnik", "Štore", "Laško"]
    }
  },
  "leads": [
    {
      "source": {
        "platform": "facebook",
        "site": "Facebook",
        "kind": "post",
        "author": "Ana K.",
        "author_url": "https://www.facebook.com/ana.k.123",
        "author_location": "",
        "group": "Celje in okolica",
        "url": "https://www.facebook.com/groups/123/posts/456/",
        "posted": "2026-12-14",
        "posted_raw": "1 t",
        "text": "their whole post or comment, copied exactly from the capture",
        "on": {"author": "", "text": ""}
      },
      "language": "sl",
      "location": {
        "country": "SI",
        "region": "Savinjska",
        "town": "Celje",
        "confidence": "high",
        "evidence": ["v Celju"]
      },
      "intent": 3,
      "sensitive": false,
      "problem": ["spet pušča spodaj"],
      "wish": ["A kdo priporoča koga za popravilo pralnega stroja"],
      "objection": ["prejšnji serviser je samo zaračunal pa nič popravil"],
      "why": "Asks for a washing-machine repairer in Celje right now; had a bad experience before.",
      "message": "Pozdravljeni! ...",
      "short_reply": "...",
      "send_how": "Odgovorite pod objavo v skupini ..."
    },
    {
      "audience": "business",
      "company": {"name": "Gostilna Primer", "website": "https://gostilna-primer.si"},
      "source": {"platform": "facebook", "kind": "job_ad", "author": "Gostilna Primer",
                 "author_url": "https://www.facebook.com/gostilnaprimer", "group": "Delo Celje in okolica",
                 "url": "https://www.facebook.com/groups/789/posts/1011/", "posted": "2026-12-18", "posted_raw": "3 d",
                 "text": "Še vedno iščemo kuharja/kuharico za takojšnjo zaposlitev v Celju. Nujno! Na prejšnji oglas se ni nihče javil."},
      "language": "sl",
      "location": {"country": "SI", "region": "Savinjska", "town": "Celje", "confidence": "high", "evidence": ["v Celju"]},
      "intent": 2,
      "problem": ["Na prejšnji oglas se ni nihče javil"],
      "wish": ["Še vedno iščemo kuharja/kuharico"],
      "objection": [],
      "why": "Restavracija ne najde kuharja; ponovljen nujni oglas.",
      "message": "Pozdravljeni! ...",
      "short_reply": "",
      "send_how": "Pošljite zasebno sporočilo strani restavracije na Facebooku."
    }
  ],
  "insights": [
    {
      "theme": "Serviserji ne povedo cene vnaprej",
      "quotes": [
        {"quote": "cene nam ni povedal vnaprej", "source_text": "the whole review, copied exactly", "url": "https://maps.google.com/...", "platform": "reviews"}
      ]
    }
  ]
}
```

## Fields

**business**
- `language`: the language of the lead list page: `sl` gives a Slovenian page, anything else gives English.
- `retention_days`: how many days until the list should be deleted (default 30).
- `max_age_days`: posts older than this are dropped (default 365).
- `service_area.type`:
  - `local`: give `towns` and/or `regions`; people in the same country but elsewhere rank lower.
  - `national`: give `countries`.
  - `europe`: give `countries`, or `["EU"]` for all 27 member states, or `["EUROPE"]` for no country filter.
- People whose known country isn't in `countries` are dropped and reported.
- `audiences` (optional): `["people"]`, `["business"]` or both; shown on the list page.

**source**
- `platform`: one of `facebook`, `instagram`, `tiktok`, `youtube`, `forum`, `classifieds`, `other`.
- `site`: the display name, for example "med.over.net", "Bolha", "willhaben". Needed for `forum`, `classifieds` and `other`.
- `kind`: `post`, `comment`, `wanted_ad`, `forum_post` or `job_ad` (a job advert, in business mode).
- `url` and `author_url`: must start with `http://` or `https://`. `author_url` may be empty.
- `posted`: an ISO date (`YYYY-MM-DD`, or `YYYY-MM` if only the month is known), or empty if it's unknown. `posted_raw` is the text the page showed.
- `text`: exactly what the person wrote (copied from a capture). For a comment, `on` describes the post it was under.
- `group` and `author_location`: only when they exist. They are allowed as location evidence.

**lead**
- `audience`: `person` (default) or `business` (business mode, see `business-leads.md`).
- `company` (business leads): `{"name": "Gostilna Primer d.o.o.", "website": "https://..."}`. `website` is the company's own site, may be empty, and must be an http(s) link. Never put a personal e-mail address or phone number here.
- `intent`: `3` asking for it now, `2` has the problem, `1` mentions the topic.
- `location.confidence`: `high`, `medium`, `low` or `unknown`. Each `evidence` string must appear in the text, `on.text`, `group`, `author_location` or the url. `country` is a two-letter code.
- `problem`, `wish`, `objection`: exact quotes from `source.text`, at least one in total. Each quote is at least two words. Surrounding quotation marks and a leading or trailing "..." are allowed. Changes in letter case are not.
- `message` (required) and `short_reply`: no placeholders such as `[ime]` or `{name}`.
- `id` (optional): the builder makes a stable id from the platform, author, link and text.

**insights** (optional): quotes with no names, used only to show the business what locals say. Each `quote` must appear in its `source_text`.

## How the list is ranked

Each person gets points:

- **intent:** twice the `intent` value (2 to 6);
- **place:** 2 for in the service area's towns or regions (or anywhere in the country for national and European businesses), 1 for the same country but outside the listed towns, 0 if unknown; low confidence caps it at 1;
- **recency:** 2 for 30 days or less, 1 for 120 days or less, otherwise 0.

The total gives the priority: **A** at 8 or more, **B** at 6 or 7, **C** below 6. Within a priority, the newest posts come first.
