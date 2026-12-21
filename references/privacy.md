# Privacy and the law (EU and Slovenia)

This is practical guidance, not legal advice. When the user asks a legal question, answer from this page in plain words and suggest a lawyer or the Slovenian Information Commissioner (Informacijski pooblaščenec, ip-rs.si) for anything specific.

## Why it matters

A lead list holds **personal data** about private people: their name, profile, what they wrote and where they live. The business that uses the list is the **controller** under the GDPR (in Slovenia, the GDPR plus the national act ZVOP-2). Posts being public doesn't make the data free to use for anything. The skill is built so that a small business can stay on the safe side.

## What the skill does by design

1. **Data minimisation (GDPR Art. 5).** Store only: name or handle, public profile link, post link, the person's text, the location evidence and the message. Never collect e-mail addresses, phone numbers, street addresses, photos, family members, employer, or anything else from their profile.
2. **One purpose.** The list is for **one** relevant, personal contact about what the person asked for. It's not for a mailing list, retargeting, profiling, selling or sharing.
3. **Short retention.** The list shows a "delete by" date: 30 days after the run by default (`business.retention_days`). Remind the user to delete the folder after that. If someone says no or doesn't reply, they should be deleted from the list.
4. **Transparency and the right to object (Art. 14 and 21).** People whose data comes from public posts must be told who is contacting them, why and where the data came from, at the latest at the first contact. They must also be able to object to direct marketing at any time. The first direct message therefore:
   - says where you saw their post ("v skupini ...", "pod videom ...");
   - is signed with the business or owner's name;
   - ends with the opt-out line from `messages.md`.

   If the person asks, the user must explain what was saved and delete it.
5. **Captures are deleted.** The raw page captures hold other people's comments too, so the builder deletes them once the quotes are checked.
6. **Nothing is sent automatically.** Sending stays a human, one-by-one act.

## Special categories (GDPR Art. 9): handle with care

These are data about **health** (illness, pregnancy, disability, mental health, weight-loss struggles...), **religion**, **political opinions**, **sexual orientation or sex life**, **ethnic origin**, **trade-union membership**, and **genetic or biometric data**.

- If the person's fit for the business depends on such information (for example, a physiotherapist finding people who wrote about back pain):
  - include them only if they made it **public themselves**, in a public place (Art. 9(2)(e));
  - set `"sensitive": true`;
  - keep only the quotes you need;
  - write the message with extra care (no repeating their diagnosis back to them in a public reply; support first).
- Never infer a special category from indirect signs (a name, a photo, a group they're in).
- Never use posts from private or closed support groups (illness, addiction, grief...), even if you can see them.
- If the user's business is mainly built on such data (clinics, therapists, pregnancy services), say once that they should check with their data protection adviser before contacting anyone.

## Children

Leave out anyone who seems to be under 18 (school-age talk, "moja mami mi ne pusti", school class, profile clearly of a child). For services for children (tutoring, kids' sport), the lead is the **parent** who posted, never the child.

## Unsolicited messages (ePrivacy and Slovenia's ZEKom-2)

- E-mail and SMS marketing to private people needs **prior consent** under EU ePrivacy rules and Slovenia's electronic communications act (ZEKom-2). That's another reason the skill never collects e-mail addresses or phone numbers.
- Social-media direct messages and public replies are a grey area. The skill stays on the careful side:
  - one personal, relevant message to someone who asked for this kind of help;
  - no bulk sending and no copy-paste campaigns;
  - no follow-up chains;
  - stop at the first "no".
- Classifieds and craftsman portals: answer a wanted ad only through the site's own messaging, and only with what was asked for. Many sites' terms forbid unrelated advertising.

## Platform terms

Meta (Facebook, Instagram), TikTok, LinkedIn and most classifieds sites forbid automated data collection. Reading slowly, in the user's own browser, a limited number of public pages lowers the risk but doesn't remove it. Tell the user once, plainly, if they ask: the platform could restrict their account if it thinks the browsing is automated. That's why the skill keeps to the page limits and never runs in the background.

## A short privacy notice the business can link to

If the user asks what to put on their website, offer this (adapt it to the business, and translate it if needed):

> **Kako vas kontaktiramo prek družbenih omrežij.** Kadar nekdo v javni objavi ali skupini napiše, da išče storitev, ki jo nudimo, mu lahko enkrat osebno pišemo. Pri tem uporabimo le njegovo javno ime ali vzdevek, povezavo do objave in vsebino te objave (vir: javna objava na [omrežje]). Namen je odgovor na njegovo povpraševanje (zakoniti interes, člen 6(1)(f) GDPR). Podatke hranimo največ 30 dni oziroma jih izbrišemo takoj, ko stika ne želite več. Kadar koli lahko ugovarjate, zahtevate dostop ali izbris: [e-pošta]. Pritožbo lahko vložite pri Informacijskem pooblaščencu (www.ip-rs.si). Upravljavec: [ime podjetja, naslov].

In English, the notice says:

> **How we contact people on social media.** When someone writes in a public post or group that they are looking for a service we offer, we may message them personally, once. We only use their public name or handle, the link to the post and what the post says (source: a public post on [network]). We do this to answer their request (legitimate interest, GDPR Art. 6(1)(f)). We keep the data for at most 30 days, or delete it straight away if you don't want to be contacted. You can object, or ask for access or deletion, at any time: [e-mail]. You can complain to the Information Commissioner (www.ip-rs.si). Controller: [company name, address].
