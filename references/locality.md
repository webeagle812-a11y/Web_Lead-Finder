# Recognising where people are

Two jobs: set the **business's service area**, and find each **lead's location** with evidence you can point to.

## 1. The business's service area

Use the strongest signal you find, in this order:

1. What the user typed after the website ("Celje", "Gorenjska", "Slovenija", "Avstrija in Slovenija").
2. What the site says about where it works: an address, "Celje z okolico", "na območju Gorenjske", "dostava po vsej Sloveniji", "pošiljamo v vse države EU", "Lieferung nach Österreich und Deutschland".
3. Technical hints (weaker):
   - a phone number starting with +386 or 0 plus a Slovenian area code (01 Ljubljana, 02 Maribor/Štajerska/Koroška/Prekmurje, 03 Celje/Savinjska, 04 Gorenjska, 05 Primorska/Goriška, 07 Dolenjska/Posavje);
   - a VAT number starting `SI` (ID za DDV);
   - a `.si`, `.at`, `.hr`, `.de` or `.it` domain;
   - prices with VAT;
   - the languages the site is written in.

Set the `service_area` in `leads.json`:

- `local`: the towns and/or regions the business really serves (for a shop or service with an address, default to its town plus its statistical region, unless the site says more).
- `national`: whole countries (`["SI"]`).
- `europe`: EU-wide (`["EU"]`), or a list of countries. For a run, pick at most 3 countries: the home country plus the ones the site mentions or is translated into.

## 2. A lead's location: evidence, not guesses

Only these count as evidence. The strongest is first.

| Evidence | Example | Confidence |
|---|---|---|
| Their own words name a place | "v Celju", "smo iz Kranja", "okolica MB", "Ich wohne in Graz" | high |
| Their own words name a local landmark or district that you are sure of | "Šiška", "Tabor", "Lent", "Bežigrad" | high |
| Public "lives in" field on their profile | "Živi v: Novo mesto" | high |
| The post is in a group or forum section for one place | group "Celje in okolica", forum section "Gorenjska" | medium |
| A wanted ad lists a location | Bolha ad "Lokacija: Ptuj" | high |
| Only the language (Slovenian, with Slovenian-only words) | "rabim", "kje dobim", "a kdo ve" | low (country only, `SI`) |
| Nothing | | unknown |

Never use a name, surname, photo, profile picture, the time of posting or the person's friends to guess a place. Put the exact words you relied on in `location.evidence`. The builder checks that they appear in their text, the post or group title (`on.text`), the group name (`group`), their public profile location (`author_location`) or the link.

Language alone gives a **country**, never a town. In national and European runs that's often enough. In a local run, a person with only a language signal stays only if the source itself is local (a town's group).

## 3. Slovenia: regions, towns and how people write them

People write places in different cases and short forms, so search for and recognise all of them. Slovenian puts many towns after "v" (in) and some after "na" (on): *v Ljubljani*, *v Mariboru*, *v Celju*, *v Kranju*, *v Kopru*, *v Novem mestu*, but *na Ptuju*, *na Jesenicah*, *na Bledu*, *na Vrhniki*, *na Ravnah*, *na Koroškem*, *na Primorskem*, *na Gorenjskem*, *na Štajerskem*, *na Dolenjskem*. "Iz" (from) uses another form: *iz Ljubljane*, *iz Celja*, *iz Kranja*, *s Ptuja*, *z Jesenic*.

Car-plate abbreviations are used as shorthand: **LJ** Ljubljana, **MB** Maribor, **CE** Celje, **KR** Kranj, **KP** Koper, **NM** Novo mesto, **GO** Nova Gorica, **MS** Murska Sobota, **SG** Slovenj Gradec, **KK** Krško, **PO** Postojna. You'll see "okolica LJ", "MB z okolico", "CE in okolica".

### The 12 statistical regions (use these names in `location.region`)

| Region | Main towns (municipalities), with the "in" form where useful |
|---|---|
| Osrednjeslovenska | Ljubljana (v Ljubljani; districts: Center, Bežigrad, Šiška, Vič, Moste, Fužine, Rudnik, Črnuče, Šentvid, Polje), Domžale (v Domžalah), Kamnik (v Kamniku), Grosuplje (v Grosuplju), Vrhnika (na Vrhniki), Logatec (v Logatcu), Litija (v Litiji), Medvode (v Medvodah), Mengeš, Trzin, Škofljica, Ig, Ivančna Gorica, Brezovica, Horjul, Komenda, Vodice, Lukovica, Moravče, Dol pri Ljubljani, Velike Lašče, Šmartno pri Litiji |
| Gorenjska | Kranj (v Kranju), Škofja Loka (v Škofji Loki), Jesenice (na Jesenicah), Radovljica (v Radovljici), Bled (na Bledu), Tržič (v Tržiču), Kranjska Gora, Bohinj, Žiri, Železniki, Gorenja vas-Poljane, Cerklje na Gorenjskem, Šenčur, Naklo, Preddvor, Žirovnica, Gorje, Jezersko |
| Podravska | Maribor (v Mariboru; districts: Tabor, Tezno, Studenci, Pobrežje, Lent, Magdalena), Ptuj (na Ptuju), Slovenska Bistrica, Lenart (v Lenartu), Ormož (v Ormožu), Ruše, Kidričevo, Hoče-Slivnica, Miklavž na Dravskem polju, Rače-Fram, Starše, Duplek, Selnica ob Dravi, Pesnica, Šentilj |
| Savinjska | Celje (v Celju), Velenje (v Velenju), Žalec (v Žalcu), Laško (v Laškem), Šentjur (v Šentjurju), Rogaška Slatina, Slovenske Konjice, Šoštanj, Mozirje, Šmarje pri Jelšah, Vojnik, Štore, Prebold, Polzela, Braslovče, Zreče |
| Pomurska | Murska Sobota (v Murski Soboti), Ljutomer (v Ljutomeru), Gornja Radgona, Lendava (v Lendavi), Radenci, Beltinci, Moravske Toplice, Črenšovci, Turnišče |
| Koroška | Slovenj Gradec (v Slovenj Gradcu), Ravne na Koroškem (na Ravnah), Dravograd, Prevalje, Radlje ob Dravi, Mežica, Muta, Vuzenica, Črna na Koroškem |
| Zasavska | Trbovlje (v Trbovljah), Zagorje ob Savi (v Zagorju), Hrastnik (v Hrastniku) |
| Posavska | Krško (v Krškem), Brežice (v Brežicah), Sevnica (v Sevnici), Kostanjevica na Krki, Bistrica ob Sotli |
| Jugovzhodna Slovenija | Novo mesto (v Novem mestu), Kočevje (v Kočevju), Črnomelj (v Črnomlju), Metlika (v Metliki), Trebnje (v Trebnjem), Ribnica, Semič, Šentjernej, Straža, Dolenjske Toplice, Mirna Peč, Žužemberk, Mokronog-Trebelno, Mirna, Škocjan |
| Primorsko-notranjska | Postojna (v Postojni), Ilirska Bistrica, Cerknica (v Cerknici), Pivka, Loška dolina, Bloke |
| Goriška | Nova Gorica (v Novi Gorici), Ajdovščina (v Ajdovščini), Idrija (v Idriji), Tolmin (v Tolminu), Vipava, Šempeter-Vrtojba, Kanal ob Soči, Bovec, Kobarid, Cerkno, Brda, Renče-Vogrsko, Miren-Kostanjevica |
| Obalno-kraška | Koper (v Kopru; Capodistria), Izola (v Izoli; Isola), Piran (v Piranu; Pirano, with Portorož and Lucija), Ankaran, Sežana (v Sežani), Divača, Hrpelje-Kozina, Komen |

### Traditional regions people use in everyday speech

People often say these instead of the statistical names. Map them like this:

- **Štajerska**: Podravska plus most of Savinjska.
- **Gorenjska**: Gorenjska.
- **Dolenjska**: Jugovzhodna Slovenija (except Bela krajina) plus parts of Osrednjeslovenska (Grosuplje, Ivančna Gorica).
- **Bela krajina**: Črnomelj, Metlika, Semič.
- **Notranjska**: Primorsko-notranjska plus Logatec and Vrhnika.
- **Primorska**: Goriška plus Obalno-kraška (and "Obala" = Koper, Izola, Piran, Ankaran).
- **Koroška**: Koroška.
- **Prekmurje**: Pomurska east of the Mura (Murska Sobota, Lendava). Prlekija is Ljutomer and Ormož.
- **Posavje**: Posavska.
- **Zasavje**: Zasavska.

When someone writes only a traditional region ("na Štajerskem"), put the matching statistical region if it's clear. Otherwise put the traditional name, with confidence `medium`.

### Border areas

Slovenia's border regions have bilingual towns: Italian on the coast (Koper/Capodistria), Hungarian in Prekmurje (Lendava/Lendva). There are Slovenian speakers in Italy (Trst/Trieste, Gorica/Gorizia), Austria (Celovec/Klagenfurt, Beljak/Villach) and Croatia. A Slovenian-speaking person in Trieste is country `IT`. If the business serves only Slovenia, check the site before keeping them.

## 4. Telling Slovenian apart from neighbouring languages

The language matters for the message and is a country hint. Use several words, never one.

| Language | Typical words and letters |
|---|---|
| Slovenian (`sl`) | kje, kaj (also "kva"), sem ("jaz sem", not "sam"), zelo, rabim, iščem, mam/imam, tud(i), že, še, ker, a kdo ve, a mi lahko, dual forms (midva, sva, sta). Letters č š ž, **no ć or đ**. |
| Croatian (`hr`) | gdje, što/šta, sam ("ja sam"), može, trebam, tražim, također, već, još, jako, molim. Has ć and đ. "ije" forms (lijepo, mlijeko). |
| Serbian Latin (`sr`) | gde, šta, sam, treba mi, lepo, mleko (no "ije"), often Cyrillic. Has ć and đ. |
| Bosnian (`bs`) | like Croatian with "ije" forms, plus h-forms such as "lahko", "kahva", so "lahko" alone does **not** prove Slovenian. |
| German (`de`) / Austrian | suche, brauche, kann jemand empfehlen, Erfahrungen mit. Austrian words: heuer, Jänner, Paradeiser, "Grüß Gott", "Servus". |
| Italian (`it`) | cerco, qualcuno conosce, consigliate, avete esperienza con. |
| Hungarian (`hu`) | keresek, tud valaki ajánlani, tapasztalat. |

## 5. Other European countries: quick cues

For a European run, search each country in its own language with a few big towns and their regions.

- **Austria (AT):** Bundesländer (Wien, Steiermark, Kärnten, Oberösterreich, Niederösterreich, Salzburg, Tirol, Vorarlberg, Burgenland). Big towns: Wien, Graz, Linz, Salzburg, Innsbruck, Klagenfurt, Villach.
- **Croatia (HR):** "u Zagrebu", "u Splitu", "u Rijeci", "u Osijeku", "u Zadru", "u Puli". Counties end in "-ska županija".
- **Italy (IT):** "a Trieste", "a Udine", "a Milano", "a Roma"; regions (Friuli Venezia Giulia, Veneto, Lombardia...).
- **Germany (DE):** "in Berlin", "in München", "Raum Stuttgart". Bundesländer (Bayern, Baden-Württemberg, NRW...).
- **Hungary (HU):** "Budapesten", "Szegeden", "Győrben" (a case ending, not a preposition).
- **Any country:** the national phone prefix, postcode formats ("1010 Wien", "10000 Zagreb", "1000 Ljubljana") and "okolica / Umgebung / dintorni / okolica" (surroundings).

Write `location.country` as a two-letter ISO code (SI, AT, HR, IT, DE, HU...).
