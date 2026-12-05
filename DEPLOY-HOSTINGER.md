# Putting *Grief On Free TV This Week* on your site (Hostinger Website Builder)

Fifteen minutes, no code beyond one copy and paste.

---

## Before you start

You need:

- Owner access to the GriefFest.com site in Hostinger Website Builder.
  (Hostinger blocks custom code while impersonating another user, so you have
  to be signed in as the site owner, not as an agency acting on their behalf.)
- Your feed URL from the GitHub Pages setup in `README.md`. It looks like
  `https://<account>.github.io/grieffest-ota-feed/feed/listings.json`.
  Open it in a browser first and confirm it returns JSON.

The widget ships in six languages — English, Spanish, French, Portuguese,
Chinese and Hindi. It picks one from the visitor's browser on first visit, and
a chooser sits at the top right so they can change it. Their choice is
remembered on their own device. You do not configure any of this.

---

## You can do this in two stages

**You do not have to set up GitHub before the page goes live.**

The widget has two modes, and it chooses between them by itself:

| | What you paste | What visitors see |
| --- | --- | --- |
| **Stage 1 — library mode** | The widget alone, no config line | The 14-title curated library, headed *Grief on Free TV*. No weekly listings, no error message, no network requests at all. It reads as a finished, deliberate page. |
| **Stage 2 — weekly mode** | The widget plus one config line carrying your feed URL | Everything above, plus *this week's* broadcasts, headed *Grief On Free TV This Week*, refreshed every Sunday. |

Going from stage 1 to stage 2 is adding one line to the same embed element. The
widget notices and switches: the heading gains "This Week", a *This week* filter
appears, and the weekly cards arrive.

So: **paste it today** (Part B, skipping step B.4's config line) and the page is
live and useful this afternoon. **Do Part 0 whenever you have twenty minutes**,
add the line, and it starts updating itself.

> Only set the config line once your feed URL actually returns JSON. A widget
> told to use a feed that does not answer shows an amber "listings are not
> available" notice — which is correct behaviour for a broken feed, but looks
> like a fault to a visitor. With no config line at all there is no error,
> because nothing is broken.

---

## Part 0 — the feed (GitHub, about 20 minutes, once)

This is what makes the listings update themselves. Skip it for now if you want
the page live first — see the two stages above. No command line, no software to
install; all of it is clicking in a browser.

### 0.1 Unzip the file on your computer

Unzip `grieffest-ota-feed.zip`. You get a folder called `grieffest-ota-feed`
containing `README.md`, `scripts`, `data`, `docs`, `embed` and a few others.
**Open that folder** — you will be uploading what is inside it, not the folder
itself and not the zip.

### 0.2 Create the repository

1. Sign in at [github.com](https://github.com) (a free account is enough).
2. Click **+** at the top right → **New repository**.
3. Repository name: `grieffest-ota-feed`.
4. **Choose Public.** This matters: Actions and Pages are free on public
   repositories. On a private one, Pages needs a paid plan and this will not work.
5. Leave "Add a README file" **unticked**.
6. Click **Create repository**.

### 0.3 Upload the files

1. On the empty repository page, click **uploading an existing file**.
2. Open the unzipped `grieffest-ota-feed` folder, select everything inside it,
   and drag it onto the upload area. GitHub keeps the folder structure.
3. At the bottom click **Commit changes**.

You should now see `README.md`, `data`, `docs`, `embed` and `scripts` listed.

> **The `.github` folder will probably be missing, and that is expected.**
> Folders whose names start with a dot are hidden by Windows Explorer and macOS
> Finder, so they usually do not make it into a browser upload. The next step
> recreates it properly.

### 0.4 Create the workflow by hand

1. Click the **Actions** tab.
2. Click **set up a workflow yourself** (the small link under the suggested
   workflows).
3. GitHub opens an editor with a filename box at the top reading
   `main.yml`. Change it to **`weekly-curation.yml`**.
4. Delete the sample contents in the editor.
5. On your computer, open `.github/workflows/weekly-curation.yml` from the
   unzipped folder in any plain text editor (Notepad, TextEdit, VS Code), select
   all, copy, and paste it into the GitHub editor.
   *If you cannot see the `.github` folder, switch on hidden files: on Windows,
   View → Show → Hidden items; on a Mac, press Cmd+Shift+Period in Finder.*
6. Click **Commit changes** → **Commit changes**.

### 0.5 Let the workflow write to the repository

**Settings → Actions → General** → scroll to *Workflow permissions* → select
**Read and write permissions** → **Save**.

Without this the weekly run builds the feed correctly and then fails to publish it.

### 0.6 Turn on Pages

**Settings → Pages** → under *Build and deployment*:

- Source: **Deploy from a branch**
- Branch: **main**, folder: **/docs**
- **Save**

Wait a minute or two.

### 0.7 Run it once, by hand

1. **Actions** tab → **Weekly OTA grief-viewing curation** in the left sidebar.
2. **Run workflow** → **Run workflow**.
3. Refresh. When the tick turns green, click the run to see a summary of how
   many programs were published.

### 0.8 Confirm your feed URL

Open this in a browser, with your own GitHub username in place of `YOUR-ACCOUNT`:

```
https://YOUR-ACCOUNT.github.io/grieffest-ota-feed/feed/listings.json
```

A wall of JSON text means it worked. **Copy this URL — you need it in Part B
below.** A 404 means Pages is not serving from `main` `/docs` yet; re-check 0.6
and give it another minute.

There is also a human-readable status page at
`https://YOUR-ACCOUNT.github.io/grieffest-ota-feed/`, which shows what the
current feed contains.

From here the feed refreshes itself every Sunday. You never have to come back.

---

## Part B — the page (Hostinger, about 10 minutes)

### Step 1 — Create the page

1. Open the GriefFest.com site in Hostinger Website Builder.
2. In the left sidebar choose **Pages and navigation** → **Add page**.
3. Menu label **"Grief On Free TV This Week"** (or just **"This Week on Free TV"**
   if your navigation is tight), slug `/grief-on-free-tv-this-week`.
4. Start from a **blank** section layout. The widget brings its own styling and
   looks best without a competing hero block directly above it.

### Step 2 — Add a short introduction above the widget

Drop a **Text** element in and write two or three sentences in your own voice.
Something like:

> Every week we look through what is airing free over the antenna and gather the
> programs that deal honestly with grief, caregiving and healing. No cable bill,
> no subscription. Just the shows, when they air, and what they will ask of you.

This matters for search as much as for the reader: the crawler needs a sentence
of human context near the widget, because the listings themselves arrive by
JavaScript and will not be indexed.

### Step 3 — Insert the Embed Code element

1. Open the **Add elements** panel on the left.
2. Find **Embed code** and drag it onto the page, below your introduction.
3. Click the element, then click **Enter code**.
4. Open `embed/grieffest-ota-widget.html`, select **everything** — from the first
   `<!--` comment line to the last — copy it, and paste it into the dialog.
5. Click **Embed code**.

> **Paste the whole block.** Do not split the `<script>` out into
> *Website settings → Integrations*. The widget is written so that even if the
> builder discards the pasted `<div>` container, the script rebuilds it. Splitting
> it is what breaks other people's embeds, not what fixes them.

### Step 4 — Size the element

This is the step people skip, and it is the one that matters. The Hostinger embed
element is a **fixed-height frame**. It does not grow with its contents, so you set
the height yourself, per device.

Drag the element's handles, or use the sizing fields, to:

| View | Width | Height |
| --- | --- | --- |
| **Desktop** | Full section width (edge-to-edge of your content column) | **5,900 px** |
| **Tablet** | Full width | **7,800 px** |
| **Mobile** | Full width | **16,500 px** |

These are measured, not guessed: the widget was rendered in all six languages
at each width, and the figures clear the tallest of them (French) with room to
spare.

**They are large because every programme is shown at once, with nothing behind
a "show more" button.** That is deliberate: a grieving person should not have to
hunt. The cost is a very long page on a phone, where one column of 20 cards runs
to roughly 16,500 px.

If that is too long for you, add `pageSize` to the config line and the widget
goes back to paging, with a *Show more* button:

```html
<script>window.GFOTA_CONFIG = {
  feedUrl: "https://YOUR-ACCOUNT.github.io/grieffest-ota-feed/feed/listings.json",
  pageSize: 8
};</script>
```

With `pageSize: 8`, mobile drops to roughly 7,000 px and desktop to about
2,900 px. Re-measure after any change to the library, since every added title
makes the page taller.

Hostinger stores desktop and mobile layouts separately, so switch to the mobile
view in the top toolbar and set the mobile height there as well. Setting only the
desktop height is the single most common cause of a cut-off widget.

**If you would rather it were shorter:** the widget shows six cards on desktop and
three on mobile before a *Show more* button. To show fewer, add `pageSize` to the
config line you already pasted:

```html
<script>window.GFOTA_CONFIG = {
  feedUrl: "https://YOUR-ACCOUNT.github.io/grieffest-ota-feed/feed/listings.json",
  pageSize: 3
};</script>
```

Then reduce the heights above by roughly 300 px per card you removed.

**To open in one fixed language** instead of following the visitor's browser,
add `lang: "es"` (or `fr`, `pt`, `zh`, `hi`, `en`). The chooser stays visible
either way.

### Step 5 — Publish and check

1. Click **Update website** (top right). Changes made with custom code do not
   render inside the editor canvas — only in preview and on the live site. An
   empty grey box in the editor is normal and expected.
2. Open the live page in a real browser.
3. Walk through this list:

   - [ ] The heading, the week label and the filter buttons appear.
   - [ ] Program cards appear. If you see the amber notice *"This week's broadcast
         listings are not available right now"*, the widget could not reach your
         feed — check the `FEED_URL` line and that the Pages URL returns JSON.
   - [ ] Click each filter. The count line under the heading updates.
   - [ ] Click **Show more**. More cards appear and nothing is clipped at the bottom.
   - [ ] Expand a **Content notes** panel.
   - [ ] Change the language in the chooser at the top right. The whole
         interface, the content notes and the disclaimer all change. The
         program descriptions stay in English, with a line explaining why.
   - [ ] Reload. The language you chose is still selected.
   - [ ] Resize the browser narrow, or open it on a phone. Cards stack to one
         column, nothing scrolls sideways, nothing is cut off at the bottom.
   - [ ] Press <kbd>Tab</kbd> repeatedly. Every button and link gets a visible dark
         outline, in a sensible order.
   - [ ] The disclaimer and the TVmaze credit are both visible at the bottom.

### Step 6 — Tell search engines what the page is

In Hostinger: select the page → **Page settings** → **SEO**.

- **Page title:** `Grief On Free TV This Week: Free Films & Programs About Grief, Loss and Healing`
- **Description:** `A free weekly guide to television about grief, loss, caregiving
  and healing that you can watch free over the air — PBS, MeTV, World Channel and
  local digital subchannels. No cable or streaming subscription needed.`

Then in **Website settings → Integrations → Custom code**, add this to the
`<head>` so the page can win a rich result. Edit the two URLs to match your site.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebPage",
  "name": "Grief On Free TV This Week",
  "description": "A free weekly guide to over-the-air television about grief, loss, caregiving and healing.",
  "url": "https://grieftelevision.com/grief-on-free-tv-this-week",
  "isAccessibleForFree": true,
  "inLanguage": "en-US",
  "publisher": {
    "@type": "Organization",
    "name": "Grief Fest: The Grief Film Festival",
    "url": "https://grieffest.com"
  },
  "about": [
    {"@type":"Thing","name":"Grief"},
    {"@type":"Thing","name":"Bereavement"},
    {"@type":"Thing","name":"Over-the-air television"}
  ]
}
</script>
```

---

## If something goes wrong

| What you see | What it means | What to do |
| --- | --- | --- |
| Grey empty box in the editor | Normal. Hostinger does not run embedded code in the editor canvas. | Use **Preview**, or check the published page. |
| Widget appears but is cut off at the bottom | The element height is too short. | Step 4. Remember to set the mobile height separately. |
| Amber notice, evergreen titles showing | The feed could not be reached. | Open your feed URL directly. If it 404s, check Pages is serving from `main` `/docs`. If it loads, check `FEED_URL` for a typo. |
| Nothing at all, not even the heading | The builder stripped the script, or there is a syntax error from a partial paste. | Delete the element, add a fresh one, and paste the **entire** file again. |
| Code shows as visible text on the page | It was pasted into a Text element instead of an Embed code element. | Delete it and use **Add elements → Embed code**. |
| Fonts look wrong | Your Hostinger theme font is being inherited. | Intended — the widget inherits your site's sans-serif stack on purpose. To force its own, add `font-family` to the `.gfota` rule in the CSS array. |

The widget sets no cookies and loads nothing from a third-party CDN, so it will
not trip a cookie banner or a content-security policy.

---

## Which domain should this live on

You own three relevant addresses, and two of them are currently near-duplicates
of each other:

| Domain | What is there today | Platform |
| --- | --- | --- |
| **grieftelevision.com** | "Grief TV: Your Grief Support Television Channel". About 20 topic pages, a "Grief TV: On Air" section. Footer dated 2023. | not confirmed |
| **tvgrief.com** | "TV Grief - The Grief Support Television Channel". Topic pages, links to a YouTube channel, an AI grief FAQ, a link to Grief Fest. Footer dated 2023. | **Hostinger Website Builder** |
| **grieffest.com** | The film festival. | Hostinger Website Builder |

**Recommendation: make grieftelevision.com the home, and 301-redirect
tvgrief.com to it.**

Reasoning, in order of weight:

1. **Two near-identical sites compete with each other.** Both describe
   themselves as the grief support television channel, both are run by
   MyGriefAngels volunteers, both carry overlapping topic pages. Search engines
   have to choose between them for the same queries, and whichever they pick,
   the other's links and history are wasted. Consolidating is worth more than
   any domain-name advantage.
2. **Word order.** People say and type "grief television" far more naturally
   than "TV grief". In ordinary English "TV grief" reads as *trouble caused by
   the television*, which is not the association you want on a bereavement site.
3. **Exact-match domains are a weak signal now.** Neither name will rank on its
   own. One consolidated site with fresh weekly content, internal links and
   accumulated history will outrank two thin ones every time.

**The tiebreaker, if you want to check before committing:** open Google Search
Console for both properties and compare total impressions and linking domains
over the last 12 months. If tvgrief.com is materially ahead, redirect the other
way instead — existing authority beats a nicer name. The redirect must be a
permanent 301, not a frame or a meta refresh, or the authority does not pass.

**Either way, the weekly listings help.** Both footers currently read 2023 and
neither page shows a schedule. A section that rewrites itself every Sunday is
the strongest freshness signal either domain has.

### Keeping it clear of your own channel

grieftelevision.com already has a **Grief TV: On Air** section for programming
you host. The new page lists programs broadcast by *other* networks that you
have no relationship with. Two things keep that distinction honest:

- The page name says **Free TV**, which your own On Air section does not.
- The disclaimer at the foot of the widget states plainly that you are not
  affiliated with, endorsed by or compensated by any network or program listed.

Do not place the weekly listings inside the On Air section, and do not use the
Grief TV logo as the page header. Side by side under one brand is fine; nested
inside the channel is not.

### Cross-linking

From GriefFest.com and MyGriefAngels.org, link to the page with descriptive
anchor text — "Grief On Free TV This Week" or "free films and programs about
grief airing this week", never "click here". If you ever do publish the embed
on a second domain as well, add a canonical tag on the copy pointing at the
original, so the two pages do not compete:

```html
<link rel="canonical" href="https://grieftelevision.com/grief-on-free-tv-this-week">
```

---

## Routine upkeep

None, by design. The feed refreshes itself.

The one thing worth doing occasionally: if the GitHub Actions run opens an issue
titled **"Curation review queue"**, a few borderline titles were held back rather
than published. Skim it when you have a moment. Promoting one is a two-line edit
to `data/editorial-picks.json`; ignoring it is also a perfectly good answer.
