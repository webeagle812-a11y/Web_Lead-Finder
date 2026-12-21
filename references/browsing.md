# Reading each site

Read only, one tab, a pause of a couple of seconds after each page loads.

- **Never click:** Like / Všeč mi je, Follow / Sledi, Join / Pridruži se, Reply / Odgovori, Share / Deli, Save / Shrani, Message / Sporočilo, or anything that sends. Never type in a comment or message box.
- **Fine to click:** a comment count, a "Comments / Komentarji" tab, "View more comments / Prikaži več komentarjev", "See more / Več", and sort menus. These only open what's already public.

The snippets below only read the page. Run them with the browser's JavaScript tool, then **save the result, unchanged, to `captures/NN-<site>.json`** (see SKILL.md Step 4).

Sites change their layouts often. If a snippet returns nothing or garbage, use `get_page_text` instead (or scroll and read) and save that text to `captures/NN-<site>.txt`. Some browser tools hide links that contain `?` and show `[BLOCKED: ...]` instead. That's why the snippets return ids you can build links from.

Each snippet returns a `meta` field with the text around the comment (time, "Odgovori", likes). Use it to read the date ("pred 2 tednoma", "3 t", "5 d", "1 l", "2w", "3 mes") and turn the date into `posted` (an ISO date). Keep the raw text in `posted_raw`.

## Facebook (groups first)

Facebook needs the user to be logged in to it in that browser.

- **Find public groups:** `https://www.facebook.com/search/groups?q=celje%20priporo%C4%8Dila`. A result shows **Javna skupina / Public group** or **Zasebna skupina / Private group**. Open only public ones.
- **Search inside a group:** open the group, then use its search, or go to `https://www.facebook.com/groups/<group id or name>/search/?q=i%C5%A1%C4%8Dem%20vodovodarja`.
- **Search all public posts:** `https://www.facebook.com/search/posts?q=...`. Use the "Recent posts / Nedavne objave" filter when it's there.
- **Open the comments:** click the post's comment count ("12 komentarjev" / "12 comments"). A box opens. The comments start sorted as **Najustreznejše / Most relevant**, which hides many. Click it and choose **Vsi komentarji / All comments**. Click "Prikaži več komentarjev / View more comments" 2 or 3 times.
- **Read the post and its comments:**
  ```js
  (() => {
    const box = document.querySelector('[role="dialog"]') || document;
    return [...box.querySelectorAll('[role="article"]')].slice(0, 80).map(a => {
      const links = [...a.querySelectorAll('a[href*="facebook.com/"]')];
      const prof = links.find(l => !/\/(groups|photo|watch|hashtag|events)\b/.test(l.href) && l.innerText.trim());
      const time = links.find(l => /comment_id|\/posts\/|\/permalink\//.test(l.href));
      return {
        name: prof ? prof.innerText.trim() : '',
        profile: prof ? prof.href.split('?')[0] : '',
        link: time ? time.href.split('&__')[0] : '',
        meta: a.innerText.replace(/\s+/g, ' ').trim().slice(0, 600)
      };
    });
  })()
  ```
  Each `meta` reads like "Ime Priimek · 3 t · comment text Odgovori": the name is before the first "·", then comes the time, then the comment. "Odgovori / Reply" and "Všeč mi je / Like" are buttons, not part of what they wrote. Copy `source.text` exactly from the comment part of `meta`.
- **The post's own text:** in a group post that is the question itself, `get_page_text` on the open post gives it. A post's address (`/groups/.../posts/NUMBER/` or `/permalink/NUMBER/`) is the link for the list. A comment's link may include `comment_id=` (the snippet's `link`). Use it when you have it.
- **Group name:** put it in `source.group` (it's location evidence when the group is named after a place).
- Close the box with Escape when you're done.

## Instagram

Instagram needs the user to be logged in to it in that browser.

- **Search:** `https://www.instagram.com/explore/search/keyword/?q=frizerka%20celje`, or a hashtag: `https://www.instagram.com/explore/tags/celje/`.
- **List the posts:**
  ```js
  [...new Set([...document.querySelectorAll('a[href*="/p/"], a[href*="/reel/"]')].map(a => a.href.split('?')[0]))].slice(0, 15)
  ```
- **Open one** and use `get_page_text`. The caption comes first, then each comment as: username, time ("3 t" / "3w"), comment, "Odgovori / Reply". Scroll the comments to load more, then read again.
- **Links:** the post URL. The profile is `https://www.instagram.com/<username>/`. A public profile's location appears in its bio only if the person wrote it there. Read it only if you're deciding about location, and quote it into `source.author_location`.

## TikTok

- **Search:** `https://www.tiktok.com/search?q=obnova%20kopalnice%20ljubljana`
- **List the videos:**
  ```js
  [...new Set([...document.querySelectorAll('a[href*="/video/"]')].map(a => a.href.split('?')[0]))].slice(0, 15)
  ```
- **Open one**, click the **Comments / Komentarji** tab on the right if it shows "You may like", and scroll inside the comment list 2 or 3 times.
- **Read the comments:**
  ```js
  [...document.querySelectorAll('[data-e2e="comment-level-1"]')].slice(0, 80).map(t => {
    let c = t; for (let i = 0; i < 8 && c && !c.querySelector('[data-e2e="comment-username-1"]'); i++) c = c.parentElement;
    const u = c && c.querySelector('[data-e2e="comment-username-1"]');
    const a = u && (u.closest('a') || u.querySelector('a'));
    return {name: u ? u.innerText.trim() : '', profile: a ? a.href.split('?')[0] : '', text: t.innerText,
            meta: c ? c.innerText.replace(/\s+/g, ' ').slice(0, 300) : ''};
  })
  ```
- **Links:** the video URL. The profile is `https://www.tiktok.com/@handle`.

## YouTube

- **Search:** `https://www.youtube.com/results?search_query=kako+zamenjati+tesnilo+pralni+stroj`. Add `&sp=CAI%253D` to sort by upload date.
- **List the videos:**
  ```js
  [...document.querySelectorAll('a#video-title')].slice(0, 12).map(a => ({id: new URL(a.href).searchParams.get('v'), title: a.title}))
  ```
- **Open one** at `https://www.youtube.com/watch?v=ID`, pause it, and scroll down about 10 times so the comments load. Use "Sort by / Razvrsti" → "Newest first / Najprej najnovejše" for recent buyers.
- **Read the comments:**
  ```js
  document.querySelector('video')?.pause();
  [...document.querySelectorAll('ytd-comment-thread-renderer')].slice(0, 80).map(t => {
    const a = t.querySelector('#author-text'), c = t.querySelector('#content-text'), p = t.querySelector('#published-time-text a');
    let lc = ''; try { lc = new URL(p.href).searchParams.get('lc') || ''; } catch (e) {}
    return {name: a ? a.innerText.trim() : '', channel: a ? a.getAttribute('href') : '', comment_id: lc,
            meta: p ? p.innerText : '', text: c ? c.innerText : ''};
  })
  ```
- **Links:** `https://www.youtube.com/watch?v=ID&lc=COMMENT_ID` goes straight to the comment. The profile is `https://www.youtube.com` plus the `channel` path.

## Forums (med.over.net, Slo-Tech and others)

- Search with the forum's own search box, or with a web search like `site:med.over.net iščem vodovodarja` (if the session has web search).
- Open the thread and use `get_page_text`. Each post shows a username, a date (often a full date such as "12. 11. 2026"), and the text. Save the page text as the capture.
- **Links:** the thread URL, or the post's own link if the forum has one ("#post12345"). The profile is the user's profile page if it's public. Otherwise leave `author_url` empty.

## Classifieds (Bolha and European sites)

- Search the site for the service or product plus "iščem" / "kupim" (or the country's word: "suche", "tražim", "cerco"). Filter by the "wanted / iščem" ad type if the site has one, and by region if it offers that.
- Open an ad and use `get_page_text`: the title, text, location and date are usually all there. Save it as the capture.
- **Kind:** `wanted_ad`. **Link:** the ad URL. Never copy the phone number or e-mail from an ad.

## Google Maps (insights only)

- Search `https://www.google.com/maps/search/vodovodar+celje`, open a competitor, then click **Mnenja / Reviews**, and **Razvrsti / Sort** → **Najnižja ocena / Lowest rating**.
- Read the review texts with `get_page_text`. Keep at most 10 short quotes, **without names**, as insights.

## Reddit

Reddit blocks Claude's tools (web search, page reading and Claude in Chrome). Skip it and don't try other ways in.
