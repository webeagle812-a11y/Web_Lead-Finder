# Web_Lead Finder za JobFlick: kratka navodila

Navodila za iskanje delodajalcev in kandidatov za [JobFlick](https://jobflick.com/). Za druga podjetja veljajo enako, le spletno stran in besede v ukazu zamenjaš.

## 1. Pred prvim iskanjem

- **Odpri nov pogovor** v zavihku Code v aplikaciji Claude. Veščina se pokaže samo v novih pogovorih.
- **V Chromu** imej razširitev Claude in Chrome in bodi **sam** prijavljen v Facebook in Instagram. Claude gesel ne vpisuje.
- **Izberi mapo** za pogovor. Če je ne izbereš, se seznam izbriše skupaj s pogovorom.
- **Python 3** mora biti nameščen, ker z njim orodje preveri citate in sestavi seznam. Če ga ni, ga Claude z tvojim dovoljenjem namesti.

## 2. Zagon

| Kaj iščeš | Ukaz |
|---|---|
| Delodajalce po vsej Sloveniji | `/web-lead-finder jobflick.com Slovenija delodajalci` |
| Delodajalce v enem kraju | `/web-lead-finder jobflick.com Celje delodajalci` |
| Kandidate | `/web-lead-finder jobflick.com Slovenija iskalci` |
| Tuje kandidate | `/web-lead-finder jobflick.com "Slovenija, BiH, Srbija" iskalci` (največ 3 države) |

- **Delodajalce in kandidate išči posebej.** Če iščeš oboje naenkrat, dobi vsaka stran samo polovico obsega iskanja.
- Iskanje traja nekaj minut. **Ne zapiraj zavihka**, ki ga odpre Claude.

## 3. Pregled seznama (`lead-list.html`)

1. **Začni pri prednosti A.**
2. **Klikni »Odpri objavo«** in preveri, ali oseba ali podjetje še išče: objava ni izbrisana, oglas ni zaprt in nihče ni napisal »sem že našla«.
3. **Pri oznaki »ni preverjeno s shranjeno kopijo strani«** citat primerjaj z objavo.
4. **Sporočilo prilagodi** in ga pošlji sam, nato označi **Poslano** ali **Ne ustreza**.

## 4. Delodajalci: na kaj paziti

- **Ne piši konkurentom.** To so drugi zaposlitveni portali ter kadrovske in posredniške agencije. Če kateri zdrsne na seznam, ga označi kot »Ne ustreza«.
- **Upoštevaj pravila skupine.** Pod oglas ne objavljaj reklame, raje pošlji zasebno sporočilo strani podjetja.
- **Vikaj in piši samo enkrat.** Ne pošiljaj opomnikov. Če kdo odkloni, ga izbriši s seznama.
- **Ne obljubljaj ničesar, česar ni na strani JobFlick:** ne cen, ne brezplačnega preizkusa in ne rezultatov.
- **Ne prepisuj e-poštnih naslovov in telefonskih številk iz oglasov.** Samostojni podjetniki so fizične osebe. Za trženjsko e-pošto ali SMS bi potreboval njihovo predhodno privolitev.

## 5. Kandidati: na kaj paziti

- **Ti so najbolj občutljivi.** Izguba službe, izgorelost in finančne težave zahtevajo, da najprej ponudiš podporo in nasvet (na primer vodič »Izguba službe, kaj storiti«), prodaje pa ne omenjaj. Če bi bilo sporočilo vsiljivo, ga ne pošlji.
- **Nič mladoletnim.** Pri študentskem delu pazi na dijake (15–18 let). Če kdo deluje mlajši od 18 let, ga preskoči.
- **Tujcem ne obljubljaj ničesar o delovnih dovoljenjih ali vizumih.**
- **Tikanje je v redu**, ker JobFlick na strani tika. Če pa oseba piše formalno, jo vikaj.
- **V javnem odgovoru ne omenjaj osebnih podrobnosti**, na primer da je ostal brez službe.

## 6. Velja za oboje

- **Pošiljaj ročno in po malem.** Previdna meja je okoli 10–20 sporočil na dan. Hitro zaporedje enakih sporočil lahko Facebook ali Instagram oceni kot neželeno pošto in ti omeji račun.
- **Isto področje ne preiskuj pogosteje kot enkrat na teden.** Vsako iskanje naredi nov seznam in si ne zapomni, komu si že pisal, zato to pred pošiljanjem preveri sam (pomagajo opombe na kartici).
- **Seznam izbriši do datuma, ki je napisan na strani** (30 dni), in ga ne deli naprej.
- **Na jobflick.com dodaj obvestilo o zasebnosti**, ki pove, da ljudi kontaktiraš na podlagi njihovih javnih objav. Predloga v slovenščini je v datoteki [`references/privacy.md`](references/privacy.md). To ni pravni nasvet: pri nejasnostih vprašaj pravnika ali Informacijskega pooblaščenca.
