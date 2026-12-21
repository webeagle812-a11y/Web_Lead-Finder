# Web_Lead Finder

**A Claude skill that finds local customers in Slovenia and the rest of Europe.**

Type `/web-lead-finder` with your website, and optionally your town, region or country. Claude then:

1. reads your site to work out what you sell and where you can serve customers;
2. searches **local Facebook groups, Instagram, TikTok, YouTube, local forums and "wanted" ads**, in the local language, in your own browser;
3. finds real people who have publicly asked for what you offer.

For each person you get:

- **where they are** (town, region, country) and the exact words that show it;
- their **problem**, **what they wish for** and **what's stopping them**, in their own words, with a link;
- a **personal message in their language** (Slovenian, German, Croatian, Italian, English...), plus a short public reply;
- a **priority** (A, B or C) based on how urgently they need it, how close they are, and how recent the post is.

**Business customers too (B2B mode).** Add `delodajalci`, `podjetja` or `B2B` and it looks for businesses that show the problem instead, for example employers who keep reposting a job ad or write "ne najdemo delavcev". It skips competitors such as other job portals and agencies, writes formal messages, and never collects e-mail addresses or phone numbers.

**It never sends anything.** You get a list page with "Copy message" buttons, and you send each message yourself.

> 🇸🇮 **Na kratko:** Vpišite `/web-lead-finder vasa-stran.si Celje`. Claude v vašem brskalniku pregleda lokalne skupine na Facebooku, Instagram, TikTok, YouTube, forume (npr. med.over.net, Slo-Tech) in oglase »iščem« (npr. Bolha). Poišče ljudi iz vašega kraja, ki iščejo to, kar ponujate, in vsakemu napiše osebno sporočilo v slovenščini (z vikanjem). Nič ne pošlje sam: sporočila pošljete vi.
>
> 📖 **Navodila v slovenščini (delodajalci in kandidati):** [NAVODILA.md](NAVODILA.md)

## What's better than the original lead-finder

| | lead-finder | Web_Lead Finder |
|---|---|---|
| Where people are | not considered | town, region and country, with evidence; Slovenian regions, place-name forms (v Celju, na Ptuju), plate codes (LJ, MB, CE...); other European countries |
| Sources | TikTok, YouTube, Instagram, Facebook (in English) | local Facebook groups first, plus Slovenian and European forums and wanted ads (Bolha, willhaben, Njuškalo...), searched in the local language |
| Messages | English | the person's language, with the right form of address (vi / Sie / Vi) and Slovenian grammar rules |
| Quote check | against text Claude typed | also against a saved copy of the page; matching keeps letter case; very short quotes are rejected |
| Ranking | none | priority from intent, place and how recent the post is; posts older than 12 months and people outside the area are dropped |
| Privacy | none | GDPR-minded: as little data as possible, a delete-by date, page copies deleted, care with special categories, opt-out line in messages, a privacy notice template |
| Spreadsheet | comma CSV, `@names` break Excel | semicolon CSV for European Excel; formula cells neutralised |
| List page | "sent" ticks clash between people on the same post | each person has their own id; notes, "not a fit", filters by priority and region; Slovenian or English |
| Business customers | always skipped | B2B mode: employers and other businesses that show the problem, with company name and website, and a people/business filter |
| Tests | none | 28 automated tests |

## Install

In the Claude desktop app, open **Code** and say:

```
Install the skill from https://github.com/webeagle812-a11y/Web_Lead-Finder
```

Or install it yourself (Git Bash, macOS or Linux):

```bash
git clone https://github.com/webeagle812-a11y/Web_Lead-Finder ~/.claude/skills/web-lead-finder
```

The file must end up at `~/.claude/skills/web-lead-finder/SKILL.md`. Start a new Code chat so Claude sees the skill.

## Use it

```
/web-lead-finder servis-novak.si Celje
/web-lead-finder mojaspletna.si Slovenija
/web-lead-finder shop.at "Avstrija, Slovenija"
/web-lead-finder jobflick.com Slovenija delodajalci
```

A run takes a few minutes. The list is saved in a `web-lead-finder/<site>-<date>/` folder in the folder Claude is working in.

## What you need

- **Claude's Code tab** in the Claude desktop app.
- **A browser Claude can use:** the Claude in Chrome extension (recommended, since you're probably already logged in to Facebook and Instagram there), or the browser built into the desktop app. Facebook and Instagram search need you to be logged in. TikTok, YouTube, forums and ads usually work without a login.
- **Python 3**, to check the quotes and build the list page. On Windows, Claude can install it for you (with your permission): `winget install -e --id Python.Python.3.12 --scope user`.

## Good to know

- **Read only.** Claude reads public pages at a human pace, within page limits. It never likes, follows, joins groups, comments or sends anything, and never types your password.
- **Privacy.** The list holds personal data. Use it for one relevant contact per person, delete it by the date shown on the page, and remove anyone who says no. The skill never collects e-mail addresses or phone numbers. See `references/privacy.md` (not legal advice).
- **Platform rules.** Facebook, Instagram, TikTok and many ad sites forbid automated collection. Slow, limited reading in your own browser lowers the risk to your account but doesn't remove it.
- **Not included:** Reddit (it blocks Claude's tools) and LinkedIn (it restricts automated reading).

## Files

- `NAVODILA.md`: short user guide in Slovenian (employers and job seekers, what to watch out for).
- `SKILL.md`: the steps Claude follows.
- `references/locality.md`: service area, location evidence, Slovenian regions and towns, telling languages apart, European cues.
- `references/local-sources.md`: where locals ask for help, in Slovenia and the rest of Europe.
- `references/browsing.md`: how to read each site, including its Slovenian interface.
- `references/messages.md`: writing messages in the person's language.
- `references/privacy.md`: GDPR, ZVOP-2, ZEKom-2 and a privacy-notice template.
- `references/business-leads.md`: business (B2B) mode: who counts, where to look, intent and messages.
- `references/leads-format.md`: the `leads.json` format and how people are ranked.
- `scripts/build_list.py`: checks everything and builds `lead-list.html` and `lead-list.csv` (Python standard library only).
- `tests/` and `examples/sample-run/`: tests and a sample run. Run the tests with `python -m unittest discover -s tests`.

MIT licence. Parts are adapted from [lead-finder](https://github.com/maverickmaltin/lead-finder) by Maverick Maltin (MIT); see `LICENSE`.
