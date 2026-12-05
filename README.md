# Grief On Free TV This Week — free over-the-air grief & healing listings

A zero-maintenance weekly curation pipeline and embeddable widget for
**MyGriefAngels.org** and **GriefFest.com**, a free service of
*Grief Fest: The Grief Film Festival*.

It finds television that is **free over the air** — PBS, World Channel, Create,
MeTV, Bounce, Grit, Movies!, Start TV, local digital subchannels — and that deals
honestly with grief, mourning, caregiving, anticipatory bereavement and healing.
No cable subscription. No streaming subscription. An antenna is enough.

The widget reads in **English, Spanish, French, Portuguese, Chinese and Hindi**.
Interface, themes, content notes, the disclaimer, the crisis note and the whole
standing library are translated and embedded in the page, so a visitor who has
chosen Hindi still reads Hindi when the feed is unreachable.

---

## How it works

```
GitHub Actions (cron, Sundays)
        │
        ├─ scripts/build_feed.py      pulls the week's US broadcast schedule,
        │                             applies the curation rules, writes JSON
        │
        ├─ scripts/validate_feed.py   independently re-checks the output and
        │                             FAILS the build if anything slipped through
        │
        ├─ git commit  ──▶  docs/feed/listings.json
        │
        └─ GitHub Pages serves that file as a static JSON feed
                     │
                     ▼
     Hostinger Website Builder → Embed Code element
                     │
                     ▼
          embed/grieffest-ota-widget.html  (plain HTML/CSS/JS, no build step)
```

Nothing runs on Hostinger but the widget itself. There is no Node.js, no PHP,
no database and no API key anywhere in the system.

### The widget does not depend on any of this to work

Paste it with no configuration and it runs in **library mode**: the 14-title
curated library, no weekly listings, no error message, and no network request
at all. It is a finished page on its own.

Give it a `feedUrl` and it switches to **weekly mode**, adding this week's
broadcasts and refreshing every Sunday. That is the only difference, and it is
one line in the embed element — so the page can go live before the pipeline
exists, and gain the weekly listings later without being touched again.

Why the listings are not fetched straight from the schedule API in the
visitor's browser, which would be fewer moving parts: that endpoint returns
*every* US broadcast entry for a day, with full show records, and eight days of
it would be megabytes downloaded by every visitor on every visit, most of it
discarded. It would also move the content-safety filtering into the page, where
it could not be guaranteed. Curating once a week on a trusted machine and
shipping a small static file is the right trade for this audience.

### Why a static JSON file instead of calling the schedule API from the browser

Three reasons, all of them practical:

1. **The browser never talks to a third-party API**, so there is no CORS problem,
   no rate limit shared across every visitor, and no key to leak in page source.
2. **Curation happens once a week on a trusted machine**, not thousands of times
   in untrusted browsers. The exclusion rules cannot be bypassed client-side.
3. **If everything upstream fails, the page still works.** GitHub Pages keeps
   serving the last good file, the widget keeps a local copy for 21 days, and the
   evergreen library is compiled into the widget itself.

---

## Repository layout

| Path | What it is |
| --- | --- |
| `embed/grieffest-ota-widget.html` | The copy-paste block for Hostinger. Built, not hand-edited. |
| `scripts/build_feed.py` | The curator. Standard library only. |
| `scripts/validate_feed.py` | The gate. Fails the build rather than publish bad content. |
| `scripts/build_widget.py` | Assembles the embed from the template and the data files. |
| `scripts/build_previews.py` | Regenerates the preview pages after you rebuild the widget. |
| `embed/widget.template.html` | The widget source. Edit this, not the built file. |
| `data/i18n.json` | Every translated string, in six languages. |
| `data/curation-rules.json` | Networks, inclusion signals, hard exclusions, thresholds. |
| `data/evergreen.json` | Human-reviewed standing library, with verified free-to-watch links. |
| `OUTREACH-PBS.md` | Draft request for a PBS TVSS API key, the route to real weekly listings. |
| `data/editorial-picks.json` | Optional hand-picked additions. Empty by default. |
| `docs/feed/listings.json` | The published feed. Written by the workflow, served by Pages. |
| `docs/feed/review-queue.json` | Borderline titles held back for a human. |
| `docs/index.html` | Maintainer status page. |
| `docs/preview-*.html` | Local previews of the live and fallback states. |
| `.github/workflows/weekly-curation.yml` | The schedule. |

---

## First-time setup (about fifteen minutes, once)

1. **Create the repository.** On GitHub, create a repository named
   `grieffest-ota-feed` under the account that will own this (an organization
   account is tidier than a personal one). Upload the contents of this folder,
   or push it with git.

2. **Turn on GitHub Pages.** Repository → **Settings → Pages**. Under *Build and
   deployment*, set **Source** to `Deploy from a branch`, **Branch** to `main`,
   and the folder to **`/docs`**. Save. After a minute your feed is live at:

   ```
   https://<your-account>.github.io/grieffest-ota-feed/feed/listings.json
   ```

   Open that URL in a browser to confirm it returns JSON. GitHub Pages serves
   static files with `Access-Control-Allow-Origin: *`, which is what lets the
   widget on grieffest.com read it.

3. **Allow the workflow to commit.** Repository → **Settings → Actions → General
   → Workflow permissions** → choose **Read and write permissions**. Save.
   Without this the weekly run will build the feed but fail to push it.

4. **Run it once by hand.** Repository → **Actions** → *Weekly OTA grief-viewing
   curation* → **Run workflow**. Watch it finish green, then reload the feed URL.

5. **Point the widget at your feed.** You do not have to edit any file. In
   Hostinger, paste this one line immediately above the widget block:

   ```html
   <script>window.GFOTA_CONFIG = { feedUrl: "https://<your-account>.github.io/grieffest-ota-feed/feed/listings.json" };</script>
   ```

   Doing it this way means a rebuilt widget never loses your setting. If you
   would rather bake it in, change `FEED_URL` in `embed/widget.template.html`
   and run `python3 scripts/build_widget.py`.

6. **Paste the widget into Hostinger.** See `DEPLOY-HOSTINGER.md`.

After that, nobody has to do anything. The workflow runs every Sunday at about
4:23 a.m. Eastern, plus a mid-week accuracy pass on Wednesday.

---

## Running it locally

```bash
python3 scripts/build_feed.py       # writes docs/feed/listings.json
python3 scripts/validate_feed.py    # exits non-zero if anything is wrong
python3 scripts/build_widget.py     # after editing the template or translations
python3 scripts/build_previews.py   # after rebuilding the widget
python3 -m http.server 8765 --directory docs
# then open http://localhost:8765/preview-live.html
```

No dependencies to install. Python 3.9 or newer.

### Changing or adding a language

Everything a reader sees lives in `data/i18n.json`:

- **Reword something** — edit the string under `ui.<code>` and rebuild the widget.
- **Add a language** — add an entry to `languages`, then copy the `en` blocks of
  `ui`, `themes`, `notes` and `evergreen` under the new code and translate them.
  The build fails if an evergreen title has no translation, and at runtime any
  single missing string falls back to English rather than rendering blank.

Program titles and the weekly descriptions stay in English, because the
broadcasts themselves are in English. Each non-English view says so in one line
under the heading, so nobody is left wondering.

---

## Tuning the curation without touching code

Everything editorial lives in `data/curation-rules.json`:

- **Add a network** → `network_allowlist`. Free over-the-air only.
- **Block a show for good** → `title_blocklist`.
- **Trust a documentary strand** → `title_allowlist`. Those publish at high
  confidence but still face every exclusion test on the episode synopsis.
- **Tighten or loosen the filter** → `thresholds.auto_publish_confidence`.
  Higher means fewer, safer listings. `0.72` is deliberately conservative.
- **Add a content note** → `content_note_triggers`. Notes inform, they never exclude.

Commit the change and the next run picks it up. The validator runs against your
edit too, so a mistake fails the build instead of reaching a grieving reader.

---

## What gets excluded, and how that is enforced

Horror and supernatural terror, murder and true crime, police and forensic
procedurals, graphic violence, partisan political content, and sectarian or
proselytizing religious media are **hard vetoes**. A single match removes the
program; it is never weighed against a good score.

The rules are applied twice, by two different scripts. `build_feed.py` filters,
and `validate_feed.py` independently re-checks the finished file and fails the
build if anything got through. A failed build means the previous week's feed
stays live — the safe outcome, never a broken or unsafe page.

See `CURATION-POLICY.md` for the full policy and the verification evidence.

---

## Data source and attribution

Broadcast schedule data comes from the free public [TVmaze](https://www.tvmaze.com/api)
REST API, licensed **CC BY-SA 4.0**. That licence requires crediting TVmaze and
linking back. The credit is written into every generated feed, rendered in the
widget footer, and checked by `validate_feed.py`. **Do not remove it.**

TVmaze covers national broadcast networks and PBS well. Coverage of smaller
digital subchannels is uneven, which is exactly why the evergreen library and the
optional editorial picks exist: a thin week still produces a useful page.

---

## Licence

Code in this repository: MIT. Editorial content in `data/evergreen.json` and the
curation rules: free to reuse with attribution to Grief Fest.
