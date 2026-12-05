# Requesting a PBS TVSS API key

The TV Schedules Service (TVSS) API is the only route we found to genuine
forward-looking PBS listings. It is read-only, returns roughly two weeks of
future schedule data sourced from Gracenote, and is available to PBS stations,
producers and **approved partners** — which is the door this letter knocks on.

Keys are requested from the **PBS Digital Support team**; the current
instructions live at <https://docs.pbs.org/display/tvsapi/TV+Schedules+Service+(TVSS)+API>.
Check that page before sending, in case the process has changed.

**Your strongest move is to ask a member station to introduce you.** A station
that already knows Grief Fest can vouch for the use, and station-sponsored
requests are the normal path. Send this to the station first if you have a
relationship; send it to PBS Digital Support directly if you do not.

---

## Draft letter

> **Subject:** TVSS API key request — nonprofit grief-support viewing guide (MyGriefAngels.org)
>
> Hello,
>
> I am writing on behalf of MyGriefAngels.org, a 501(c)(3) public charity, and
> Grief Fest: The Grief Film Festival, to request access to the TV Schedules
> Service API.
>
> We publish a free weekly guide that helps bereaved people find television
> about grief, loss, caregiving and healing that they can watch at no cost. It
> is aimed squarely at people who cannot afford cable or streaming
> subscriptions — a group that overlaps heavily with the newly bereaved, who
> are often managing a sudden drop in household income alongside their loss.
> The guide is free, carries no advertising, sells nothing, and is published in
> English, Spanish, French, Portuguese, Chinese and Hindi.
>
> Public television is by far the most important source of the programming our
> audience needs. Strands such as Independent Lens, POV, FRONTLINE, American
> Masters and the WORLD Channel series America ReFramed and Stories from the
> Stage carry more honest work on bereavement, hospice and caregiving than the
> rest of the free dial combined. We would like to point people to those
> programs before they air, in their own market, rather than after.
>
> We have built the guide already and it is running. What we cannot do is tell
> anyone what is coming: no free data source we could find carries
> forward-looking PBS or member-station schedules. That is the single gap
> between what we have and what our audience needs.
>
> **What we would do with a key**
>
> - Query listings for a small number of station call signs, once or twice a
>   week, from a scheduled job — not per page view.
> - Filter results editorially for programs about grief, loss, caregiving and
>   bereavement, and publish only those: title, episode, station, date and time.
> - Credit PBS and the originating station on every listing, and link viewers to
>   the station's own schedule page.
> - Never expose the key in client-side code. It would live as an encrypted
>   secret in our build system, which publishes a small static file. The key
>   would not be shared, logged or committed.
> - Honour any caching, attribution or rate-limit terms you set, and remove or
>   change anything on request.
>
> We are not a broadcaster and we compete with no one. The guide sends people
> to their local PBS station, at a moment in their lives when that station has
> something genuinely valuable to offer them.
>
> I am happy to provide our nonprofit documentation, a walkthrough of the
> system, or anything else that would help. If a member-station sponsor is
> required, we would welcome an introduction.
>
> With thanks,
>
> [Name]
> [Title], MyGriefAngels.org — a 501(c)(3) public charity
> [email] · [phone]
> grieftelevision.com · grieffest.com

---

## If a key is granted

1. Add it to the repository as an encrypted secret: **Settings → Secrets and
   variables → Actions → New repository secret**, named `PBS_TVSS_KEY`.
   Never put it in a file; never put it in the widget.
2. The API authenticates with an `X-PBSAUTH` header against `services.pbs.org/tvss`,
   and offers a per-callsign search endpoint that returns listings matching
   search terms — which maps almost exactly onto the inclusion signals already
   in `data/curation-rules.json`.
3. `scripts/build_feed.py` gains a second source alongside TVmaze. The exclusion
   rules, the validator and the widget need no changes at all: they operate on
   the finished feed, whatever filled it.

## If it is refused

Nothing breaks. The guide already works as a curated library of programs that
are free to watch now, which is the more useful product for someone grieving at
two in the morning. Revisit with a station sponsor later.
