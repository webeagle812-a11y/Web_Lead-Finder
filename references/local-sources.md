# Where local people ask for help

Big social sites are good for broad interest. Local buyers, though, mostly ask their neighbours: in town Facebook groups, on national forums, and in "wanted" ads. Use the sources below in the order that fits the service area. Everything is **read only**, and all rules from `SKILL.md` apply. If a site's layout differs from what's described here, read the page text and adapt. If a site blocks you or wants a login the user doesn't do, skip it.

Some sites are for **leads** (a person you can reply to where they posted). Some are only for **insights** (what locals complain about, with no names kept). Never contact anyone outside the place where they posted.

## Slovenia

### 1. Local and regional Facebook groups (best lead source)

Slovenia has very active public Facebook groups per town, region and topic. People ask "a kdo priporoča...", "iščem...", "rabim nujno...".

- Find groups by searching Facebook groups (`https://www.facebook.com/search/groups?q=...`), for example:
  - place names: "Celje", "Celje in okolica", "Kranj", "Gorenjska", "Maribor";
  - recommendation groups: "priporočila", "priporočam", plus a place;
  - topic plus place: "obnova hiše Gorenjska", "mamice Ljubljana", "vrt in okolica Štajerska".
- Open only groups marked **Javna skupina** / **Public group**. Skip **Zasebna skupina** / **Private group**, and never press **Pridruži se** / **Join**.
- Inside a public group, use its search (the magnifier in the group; or `https://www.facebook.com/groups/<id>/search/?q=...`) with need words plus the service: "priporoča vodovodarja", "iščem inštruktorja", "kdo dela fasade".
- A group named after a place gives each member's post `medium` location confidence (country and region or town). The group name goes in `source.group`.
- Group rules often forbid advertising. `send_how` must say "check the group rules first" and prefer a short, helpful reply or a direct message over a sales pitch.

### 2. National forums (lead source)

- **med.over.net**: Slovenia's big forum (family, health, home, pets, money, law, education). Threads are public, posts show a username and date. Health sections hold special-category data: see `privacy.md` before using anything from them.
- **Slo-Tech** (slo-tech.com/forum): technology, computers, phones, IT services and IT jobs.
- **Other topic forums** exist for cars, renovation, gardening, fishing, hunting, parenting and so on. Find them by searching the web for "forum" plus the topic in Slovenian, and use them if they are public.

On a forum the lead is the thread author (or a reply author) asking for help. `send_how` is "Reply in the thread" or "Send a private message on the forum", if the forum has messages and the user has an account there.

### 3. "Wanted" ads (very high intent)

People who post a wanted ad have asked to receive offers, so they are the best leads.

- **Bolha.com** (Slovenia's biggest classifieds site): search for the service or product plus "iščem", "kupim" or "potrebujem". Many ads show a location.
- **Craftsman-request portals** (such as mojmojster.net): people post jobs ("povpraševanja") for builders, plumbers, cleaners and others. Requests are usually answered **through the portal** (the business registers as a provider). Read the public requests to show demand and location, and tell the user that the way to answer them is to register on the portal. Never use these requests to contact someone outside the portal.
- `send_how` is "Reply to the ad through the site's own messaging".

### 4. Instagram and TikTok with local words (lead source)

Search in Slovenian plus a place or region: "frizerka Celje", "poroka Gorenjska", "obnova kopalnice Ljubljana", or hashtags without diacritics: #ljubljana, #celje, #mariborcity, #gorenjska, #slovenija, #obnovakopalnice. The commenters under local creators' posts are often local. Location comes only from their own words or a public profile field.

### 5. YouTube (lead source, weaker locally)

Good for "how to" topics with Slovenian-language videos ("kako ...", "navodila", "test"). Comments in Slovenian give country `SI` (low confidence) unless they name a place.

### 6. Google Maps reviews of competitors (insights only)

1. Search Google Maps for the service plus the town ("vodovodar Celje").
2. Open two or three competitors and go to **Mnenja** / **Reviews**.
3. Sort by lowest rating.

The complaints there are the local buyer's problems and objections in their own words. Save **up to 10 short quotes, without names**, as `insights` in `leads.json` (see `leads-format.md`). Never treat a reviewer as a lead: they can't be contacted there, and messaging a competitor's reviewers elsewhere would be intrusive.

### 7. Not used

- **Reddit:** blocks Claude's tools; skip it.
- **LinkedIn:** bans automated reading even in a logged-in browser and can restrict the user's account; skip it unless the user insists. Even then, only read the public posts the user could see and stay well within the page limits.
- **News comment sections** (24ur, RTV, Delo...): mostly opinions, rarely buyers; skip them.
- **Telephone directories and company registers** (Bizi, AJPES...): these list businesses, not people who asked for help. Use them only for B2B runs, and then only for company names, never personal contact details.

## Other European countries

The same pattern works everywhere: **local Facebook groups → national forums → wanted ads → Instagram/TikTok with local words → YouTube**, always in the country's language. Well-known classifieds sites with "wanted" or "search" ads, to check while logged out:

| Country | Classifieds | Need words |
|---|---|---|
| Austria | willhaben.at | suche, brauche, wer kann empfehlen |
| Germany | kleinanzeigen.de | suche, Gesuch, wer kennt |
| Croatia | njuskalo.hr (also forum.hr for questions) | tražim, trebam, preporuka |
| Italy | subito.it | cerco, consigliate |
| Hungary | jofogas.hu | keresek, ajánlást kérek |
| Czechia | bazos.cz | hledám, sháním, doporučte |
| Slovakia | bazos.sk | hľadám, odporučte |
| Poland | olx.pl | szukam, polecicie |
| Netherlands | marktplaats.nl | gezocht, zoek, aanrader |
| France | leboncoin.fr | recherche, cherche, vous conseillez |
| Spain | wallapop.com, milanuncios.com | busco, recomendáis |

If a site blocks you or requires a login, skip it and say so. Many of these sites forbid using their ads for unsolicited advertising, so only reply to an ad that asks for exactly what the business offers, and only through the site's own messaging.
