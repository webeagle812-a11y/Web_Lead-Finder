# Business customers (B2B mode)

Use this mode when the business sells to **other businesses**: a hiring platform selling to employers, an accountant selling to small firms, a software tool, a supplier, a cleaning service for offices. In this mode a lead is a **business owner, manager or recruiter at a business** who has shown, in public, the problem the user's business solves.

Some businesses sell to both sides. A job platform like JobFlick, for example, serves job seekers (people) and employers (businesses). For a site like that:

- If the user's words name one side ("delodajalci", "podjetja", "B2B", "employers"), search only that side.
- If they name "iskalci", "posamezniki" or "job seekers", search only people.
- Otherwise do both in one run, with half the page limits for each, and set `audience` on every lead.

## Who counts

A business lead is someone speaking **for a business** who:

- asks for exactly what the user sells ("priporočite portal za zaposlovanje?", "kdo vodi knjigovodstvo za s.p.?");
- complains about the problem ("ne najdemo delavcev", "kandidati ne pridejo na razgovor", "na oglas se nihče ne javi", "računovodja nam ne odgovarja");
- shows the problem in what they post. For hiring, these are signs a business is struggling to hire:
  - the same job ad posted again and again;
  - "še vedno iščemo", "nujno", "takoj";
  - "iščemo kogarkoli".

  For other businesses, think about what a struggling buyer posts.

## Who doesn't

- **Competitors.** For a hiring platform that means other job portals and job boards, and **recruitment and temp agencies** (they sell the same thing). For other businesses, anyone selling what the user sells.
- **Businesses that are only advertising themselves,** with no sign of the problem. A single, normal job ad from a large company with an HR department is not a lead. Keep it only when there is a sign of struggle (see above) or the company is small.
- **The user's own customers or partners,** if the website lists them (for example "they trust us" logos). Skip them; the user already has a relationship.
- **Sole traders (s.p.) and contact people are natural persons under GDPR.** The privacy rules for people apply to them in full (see `privacy.md`): collect as little as possible and never collect e-mail addresses or phone numbers. You may record a **company name and the company's own website**, because those are public business details.

## Where to look (Slovenia)

| Source | What to search | Why |
|---|---|---|
| Local Facebook groups (town, region) | "iščemo", "zaposlimo", "nujno iščemo", "še vedno iščemo" plus a job or industry | Small businesses post job ads and complaints there |
| Facebook groups for job ads ("delo" or "zaposlitev" plus a town or region) | the same | Employers post there. Repeats and "nujno" show a struggle |
| Entrepreneur groups on Facebook (podjetniki, samostojni podjetniki, s.p., gostinci, obrtniki...) | "ne najdemo ljudi", "kako najti delavce", "pomanjkanje kadra", "izkušnje z zaposlovanjem", "kateri portal za oglase" | Owners ask each other for advice there |
| Slo-Tech forum | "zaposlovanje", "iščemo razvijalca", "kje objaviti oglas" | IT companies, and complaints about hiring developers |
| Bolha, Zaposlitev section, "ponujam delo" (offering work) | the job plus a town; check the same ad's history | Repeated ads show a struggle to hire |
| Instagram / TikTok | "#zaposlujemo", "#iščemosodelavca", "zaposlujemo celje" | Small businesses (catering, beauty, trades) recruit there |

Not used: LinkedIn (it restricts automated reading; the user can search it themselves), company registers for collecting contacts (they list companies, not people with the problem), and e-mail harvesting of any kind.

### Search words by country

- **Slovenia:** iščemo, zaposlimo, nujno, še vedno iščemo, ne najdemo delavcev, pomanjkanje kadra, kandidati ne pridejo
- **Croatia:** tražimo, zapošljavamo, hitno, nedostatak radnika, ne možemo naći radnike
- **Austria / Germany:** wir suchen, ab sofort, dringend, Fachkräftemangel, finden keine Mitarbeiter
- **Italy:** cerchiamo, assumiamo, urgente, non troviamo personale

## Intent for business leads

- `3`: asks for exactly what the user sells, or for advice on how to solve the problem ("kateri portal priporočate?", "kako najti kuharja?").
- `2`: complains about the problem, or clearly struggles (repeated ads, "še vedno iščemo", "nujno").
- `1`: a normal job ad, or a mention, from a small business with no sign of struggle.

## Location

Use the same rules as `locality.md`. A job ad's place of work ("delo v Celju", "lokacija: Koper") is good evidence. For a business, record where **the business or the job** is, not where the person lives.

## Messages to businesses

Follow `messages.md`, with these changes:

- **Always use the formal form:** *vi*, *Sie*, *Vi*, *Lei*. Business to business, no emoji, no "Živjo".
- **Start from their post,** quoting a short phrase ("ste napisali: »na oglas se nihče ne javi«").
- **One useful tip first**, specific to their case. For hiring, for example:
  - put the pay range in the ad;
  - say which shift and where;
  - shorten the application to a few clicks;
  - answer every candidate within 48 hours.
- **Then one honest line about the user's business,** using only what its website says. For JobFlick, for example: "JobFlick pri vsakem kandidatu pokaže, kako se ujema po veščinah, kulturi in osebnosti." Never invent prices, free trials or results.
- **An easy question at the end:** "Vam lahko pošljem, kako to deluje?"
- **The opt-out line** in direct messages (sole traders are people): "Če ne želite, da vam še pišem, mi samo odpišite."
- **Public replies (`short_reply`)** under a job ad must not advertise in the group unless its rules allow it. Usually leave `short_reply` empty for job ads, and use a direct message to the page or person.

### Example (Facebook group "Delo Celje in okolica")

Their post (a restaurant page): "Še vedno iščemo kuharja/kuharico za takojšnjo zaposlitev v Celju. Nujno! Na prejšnji oglas se ni nihče javil."

message: Pozdravljeni! V skupini Delo Celje in okolica ste napisali: »Na prejšnji oglas se ni nihče javil.« Pri kuharjih se odziv pogosto opazno poveča, če je v oglasu razpon plače in delovni čas (izmene, vikendi). JobFlick je slovenski portal za zaposlovanje, ki pri vsakem kandidatu pokaže, kako se ujema po veščinah, kulturi in osebnosti. Vam lahko pošljem, kako bi to delovalo za vaš oglas? Če ne želite, da vam še pišem, mi samo odpišite.

short_reply: (empty: group rules usually forbid advertising under job ads)

send_how: Pošljite zasebno sporočilo strani restavracije na Facebooku (najprej preverite pravila skupine).
