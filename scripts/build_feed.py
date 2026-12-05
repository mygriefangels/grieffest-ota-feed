#!/usr/bin/env python3
"""
build_feed.py - Weekly curation pipeline for the GriefFest free over-the-air viewing guide.

Pure Python standard library. No pip installs, no API keys, no server.
Runs on a GitHub Actions schedule, writes a static JSON feed into docs/feed/,
which GitHub Pages serves to the embedded widget.

Design rules this file enforces:
  1. Deny by default. Nothing publishes unless it passes every gate.
  2. Any exclusion match is a hard veto, never a score penalty.
  3. True stories and documentaries outrank narrative drama.
  4. The feed is NEVER left broken. If the upstream source fails, the script
     still writes a valid feed built from the editorial and evergreen libraries.
"""

import json
import os
import re
import sys
import time
import hashlib
import datetime as dt
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "docs", "feed")

TVMAZE_SCHEDULE = "https://api.tvmaze.com/schedule?country=US&date={date}"
USER_AGENT = "GriefFestOTACurator/1.0 (+https://grieffest.com; nonprofit grief-support listing)"

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------

def log(msg):
    print("[curator] " + msg, flush=True)


def load_json(name, default=None):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        if default is not None:
            log("missing %s, using default" % name)
            return default
        raise SystemExit("required data file missing: " + path)
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def clean_text(value):
    if not value:
        return ""
    text = TAG_RE.sub(" ", str(value))
    text = (text.replace("&nbsp;", " ").replace("&amp;", "&")
                .replace("&quot;", '"').replace("&#39;", "'")
                .replace("&lt;", "<").replace("&gt;", ">"))
    return WS_RE.sub(" ", text).strip()


def norm(value):
    return clean_text(value).lower()


def fetch_json(url, attempts=4):
    """GET with polite backoff. Returns parsed JSON or None."""
    for attempt in range(1, attempts + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 429:
                wait = 6 * attempt
                log("rate limited, sleeping %ss" % wait)
                time.sleep(wait)
                continue
            if err.code == 404:
                return []
            log("HTTP %s on attempt %s for %s" % (err.code, attempt, url))
        except Exception as err:  # noqa: BLE001 - network layer is intentionally broad
            log("fetch error on attempt %s: %s" % (attempt, err))
        time.sleep(3 * attempt)
    return None


def explain(matched):
    """Plain-English reason, written for a grieving reader rather than an engineer."""
    if "__allowlist__" in matched:
        return ("From a documentary strand we follow because it returns often to "
                "loss, caregiving and remembrance.")
    seen, terms = set(), []
    for t in [x for x in matched if not x.startswith("__")]:
        stem = t[:5].lower()
        if stem in seen:
            continue
        seen.add(stem)
        terms.append(t)
        if len(terms) == 3:
            break
    if not terms:
        return "Selected for its treatment of loss and healing."
    if len(terms) == 1:
        return "Selected because this episode deals with %s." % terms[0]
    return ("Selected because this episode deals with %s and %s."
            % (", ".join(terms[:-1]), terms[-1]))


def stable_id(prefix, *parts):
    digest = hashlib.sha1("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:10]
    return "%s-%s" % (prefix, digest)


# ----------------------------------------------------------------------------
# gates
# ----------------------------------------------------------------------------

def network_tier(network_name, rules):
    """Return 'a', 'b', 'c' or None. Loose match so 'WXYZ-DT2 (MeTV)' still resolves."""
    hay = norm(network_name)
    if not hay:
        return None

    for bad in rules["network_blocklist"]["patterns"]:
        if re.search(r"\b" + re.escape(bad.lower()) + r"\b", hay):
            return None

    allow = rules["network_allowlist"]
    for name in allow["tier_a_documentary_and_public"]:
        if name.lower() in hay:
            return "a"
    for name in allow["tier_b_general_entertainment_diginets"]:
        if name.lower() in hay:
            return "b"
    for name in allow["tier_c_conditional"]["networks"]:
        if name.lower() in hay:
            return "c"
    return None


def title_blocked(title, rules):
    hay = norm(title)
    for blocked in rules["title_blocklist"]["entries"]:
        b = blocked.lower()
        if hay == b or hay.startswith(b + ":") or hay.startswith(b + " "):
            return blocked
        if len(b) > 6 and b in hay:
            return blocked
    return None


def title_allowlisted(title, rules):
    hay = norm(title)
    for good in rules["title_allowlist"]["entries"]:
        g = good.lower()
        if hay == g or hay.startswith(g + ":") or hay.startswith(g + " "):
            return True
    return False


def exemptions_for(title, rules):
    out = set()
    for entry in rules.get("exclusion_exemptions", {}).get("entries", []):
        if norm(entry.get("title_exact")) == norm(title):
            out.update(entry.get("overrides", []))
    return out


def exclusion_hits(haystack, title, rules):
    """Hard veto scan. Returns list of (category, term) that matched."""
    allowed_overrides = exemptions_for(title, rules)
    hits = []
    for category, terms in rules["exclusion_signals"].items():
        if category.startswith("_") or category in allowed_overrides:
            continue
        for term in terms:
            t = term.lower()
            pattern = r"\b" + re.escape(t) + r"\b" if t.isalpha() or " " in t else re.escape(t)
            try:
                if re.search(pattern, haystack):
                    hits.append((category, term))
                    break
            except re.error:
                if t in haystack:
                    hits.append((category, term))
                    break
    return hits


def format_of(show, haystack):
    show_type = norm(show.get("type"))
    genres = [norm(g) for g in (show.get("genres") or [])]
    if "documentary" in show_type or "documentary" in genres:
        return "documentary"
    if "news" in show_type or "news" in genres:
        return "news_magazine_segment"
    if "based on a true story" in haystack or "true story" in haystack:
        return "true_story"
    if "biography" in genres or "biographical" in haystack:
        return "biography"
    if "anthology" in genres or "anthology" in haystack:
        return "anthology"
    if "drama" in genres or "scripted" in show_type:
        return "drama"
    return "drama"


def inclusion_score(haystack, fmt, rules):
    sig = rules["inclusion_signals"]
    score = 0.0
    strong = moderate = 0
    matched = []

    for term in sig["strong"]["terms"]:
        if term.lower() in haystack:
            strong += 1
            matched.append(term)
    for term in sig["moderate"]["terms"]:
        if term.lower() in haystack:
            moderate += 1
            matched.append(term)
    supporting = sum(1 for t in sig["supporting"]["terms"] if t.lower() in haystack)

    # Gate: at least one strong signal, or two moderate ones.
    if strong == 0 and moderate < 2:
        return 0.0, matched

    score += min(strong, 2) * sig["strong"]["weight"]
    score += min(moderate, 3) * sig["moderate"]["weight"]
    score += min(supporting, 2) * sig["supporting"]["weight"]
    score += sig["format_bonus"].get(fmt, 0.0)
    return min(score, 1.0), matched


def language_ok(show, haystack, rules):
    lang = norm(show.get("language")) or "english"
    if "english" in lang:
        return True
    if rules["language_and_origin"]["accepted_if_subtitled_or_dubbed"]:
        return any(k in haystack for k in ("english subtitle", "subtitled", "english dub", "dubbed"))
    return False


def audience_for(rating, rules):
    key = (rating or "NR").upper().strip()
    return rules["audience_rating_map"].get(key, "adults")


def content_notes_for(haystack, rules):
    notes = []
    for label, triggers in rules["content_note_triggers"].items():
        if label.startswith("_"):
            continue
        if any(t.lower() in haystack for t in triggers):
            notes.append(label)
    return notes


def themes_for(haystack, rules):
    mapping = {
        "Loss of a spouse or partner": ["widow", "widower", "loss of a spouse", "late husband", "late wife"],
        "Loss of a parent": ["loss of a parent", "her father died", "his mother died", "after her father", "after his mother"],
        "Loss of a child": ["death of a child", "loss of a child", "their son died", "their daughter died"],
        "Pregnancy and infant loss": ["stillbirth", "miscarriage", "infant loss", "pregnancy loss"],
        "Anticipatory grief and caregiving": ["caregiver", "caregiving", "terminal", "anticipatory"],
        "Hospice and end-of-life care": ["hospice", "palliative", "end of life", "end-of-life"],
        "Dementia and the long goodbye": ["dementia", "alzheimer", "memory loss"],
        "Suicide loss": ["suicide"],
        "Overdose loss": ["overdose", "opioid", "fentanyl"],
        "Military and line-of-duty loss": ["gold star", "fallen", "killed in action", "veterans memorial"],
        "Pet loss": ["pet loss", "beloved dog", "beloved cat"],
        "Grief in later life": ["nursing home", "assisted living", "elder", "later life"],
        "Children and teens grieving": ["children grieving", "teen", "young people cope", "for kids"],
        "Memory, legacy and remembrance": ["legacy", "memorial", "remembering", "in memory of", "obituary", "eulogy"],
        "Rebuilding and finding meaning": ["healing", "resilience", "coping", "moving forward", "starting over"],
        "Collective and community grief": ["community", "neighborhood", "town", "collective"],
    }
    found = [label for label, terms in mapping.items() if any(t in haystack for t in terms)]
    return found[:4] or ["Rebuilding and finding meaning"]


# ----------------------------------------------------------------------------
# candidate construction
# ----------------------------------------------------------------------------

def build_candidate(entry, rules):
    show = entry.get("show") or entry.get("_embedded", {}).get("show") or {}
    if not show:
        return None, "no show object"

    show_title = clean_text(show.get("name"))
    ep_title = clean_text(entry.get("name"))
    if not show_title:
        return None, "no title"

    network = show.get("network") or {}
    network_name = clean_text(network.get("name"))
    if not network_name:
        web = show.get("webChannel") or {}
        network_name = clean_text(web.get("name"))

    tier = network_tier(network_name, rules)
    if tier is None:
        return None, "network not on OTA allowlist: %s" % (network_name or "unknown")

    blocked = title_blocked(show_title, rules)
    if blocked:
        return None, "title blocklist: %s" % blocked

    haystack = " ".join([
        norm(show_title), norm(ep_title),
        norm(show.get("summary")), norm(entry.get("summary")),
        " ".join(norm(g) for g in (show.get("genres") or [])),
        norm(show.get("type")),
    ])

    vetoes = exclusion_hits(haystack, show_title, rules)
    if vetoes:
        return None, "exclusion veto: " + ", ".join("%s/%s" % v for v in vetoes)

    if not language_ok(show, haystack, rules):
        return None, "language gate"

    rating_raw = (show.get("rating") or {}).get("name") or show.get("officialRating") or "NR"
    audience = audience_for(rating_raw if isinstance(rating_raw, str) else "NR", rules)
    if audience == "excluded":
        return None, "audience rating excluded"

    fmt = format_of(show, haystack)

    if title_allowlisted(show_title, rules):
        score, matched = 0.95, ["__allowlist__"]
    else:
        if tier == "c":
            return None, "tier C network requires an allowlisted title"
        score, matched = inclusion_score(haystack, fmt, rules)
    if score <= 0:
        return None, "no inclusion signal"

    airdate = entry.get("airdate") or ""
    airtime = entry.get("airtime") or ""
    image = (show.get("image") or {}).get("medium") or ""

    tier_rank = 1 if fmt in ("documentary", "true_story", "biography", "news_magazine_segment") else 2

    candidate = {
        "id": stable_id("wk", show_title, ep_title, airdate, airtime),
        "title": show_title,
        "episode_title": ep_title,
        "kind": fmt.replace("_", "-"),
        "priority_tier": tier_rank,
        "network": network_name,
        "network_note": "Free over-the-air. Channel number varies by market.",
        "airs": [{"date": airdate, "time": airtime, "tz": "local station time"}] if airdate else [],
        "runtime_min": entry.get("runtime") or show.get("runtime") or None,
        "year": int(str(show.get("premiered") or "0")[:4] or 0) or None,
        "country": clean_text(((show.get("network") or {}).get("country") or {}).get("name")) or "United States",
        "language": clean_text(show.get("language")) or "English",
        "audience": audience,
        "themes": themes_for(haystack, rules),
        "synopsis": clean_text(entry.get("summary")) or clean_text(show.get("summary")) or "",
        "why_included": explain(matched),
        "content_notes": content_notes_for(haystack, rules),
        "image": image,
        "source_url": show.get("url") or "https://www.tvmaze.com/",
        "source_credit": "TVmaze (CC BY-SA 4.0)",
        "confidence": round(score, 3),
    }
    if len(candidate["synopsis"]) > 420:
        candidate["synopsis"] = candidate["synopsis"][:417].rsplit(" ", 1)[0] + "..."
    return candidate, None


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main():
    rules = load_json("curation-rules.json")
    evergreen = load_json("evergreen.json")
    editorial = load_json("editorial-picks.json", default={"items": []})

    th = rules["thresholds"]
    today = dt.date.today()
    dates = [today + dt.timedelta(days=i) for i in range(th["lookahead_days"])]

    raw = []
    upstream_ok = False
    for day in dates:
        payload = fetch_json(TVMAZE_SCHEDULE.format(date=day.isoformat()))
        if payload is None:
            log("no data for %s" % day.isoformat())
            continue
        upstream_ok = True
        raw.extend(payload)
        time.sleep(0.8)  # stay well inside 20 calls / 10 seconds

    log("pulled %d scheduled entries across %d days (upstream_ok=%s)"
        % (len(raw), len(dates), upstream_ok))

    accepted, review, rejected_reasons = [], [], {}
    for entry in raw:
        cand, reason = build_candidate(entry, rules)
        if cand is None:
            key = (reason or "unknown").split(":")[0]
            rejected_reasons[key] = rejected_reasons.get(key, 0) + 1
            continue
        if cand["confidence"] >= th["auto_publish_confidence"]:
            accepted.append(cand)
        elif cand["confidence"] >= th["review_queue_floor"]:
            review.append(cand)

    # de-duplicate, cap repeats of the same title
    seen_ids, per_title, deduped = set(), {}, []
    accepted.sort(key=lambda c: (c["priority_tier"], -c["confidence"], c["title"]))
    for cand in accepted:
        if cand["id"] in seen_ids:
            continue
        count = per_title.get(cand["title"], 0)
        if count >= th["max_items_per_title_per_week"]:
            continue
        seen_ids.add(cand["id"])
        per_title[cand["title"]] = count + 1
        deduped.append(cand)
    deduped = deduped[: th["max_items_per_week"]]

    # editorial picks always lead; they are human-approved
    picks = []
    for item in editorial.get("items", []):
        item = dict(item)
        item.setdefault("confidence", 1.0)
        item.setdefault("priority_tier", 1)
        item.setdefault("source_credit", "GriefFest editorial")
        item["editorial"] = True
        picks.append(item)

    items = picks + deduped

    monday = today - dt.timedelta(days=today.weekday())
    sunday = monday + dt.timedelta(days=6)

    feed = {
        "schema": "grieffest-ota-feed/v1",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "week_of": monday.isoformat(),
        "week_label": "Week of %s - %s" % (monday.strftime("%B %-d"), sunday.strftime("%B %-d, %Y")),
        "upstream_ok": upstream_ok,
        "counts": {
            "weekly": len(items),
            "documentary_or_true_story": sum(1 for i in items if i.get("priority_tier") == 1),
            "review_queue": len(review),
            "evergreen": len(evergreen["items"]),
        },
        "timezone_note": "Times are those published by the source and are shown in your local station's time. Digital subchannel numbers differ in every market, so always confirm against your own on-screen guide.",
        "disclaimer": DISCLAIMER,
        "credits": rules["attribution_required"],
        "items": items,
        "evergreen": evergreen["items"],
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "listings.json"), "w", encoding="utf-8") as fh:
        json.dump(feed, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(OUT_DIR, "review-queue.json"), "w", encoding="utf-8") as fh:
        json.dump({"generated_at": feed["generated_at"], "items": review}, fh,
                  ensure_ascii=False, indent=2)

    log("published %d weekly items (%d tier-1), %d held for human review"
        % (len(items), feed["counts"]["documentary_or_true_story"], len(review)))
    log("top rejection reasons: %s"
        % sorted(rejected_reasons.items(), key=lambda kv: -kv[1])[:6])

    if not items:
        log("weekly list is empty; the widget will show the evergreen library. This is a valid state.")
    return 0


DISCLAIMER = (
    "Grief Fest and MyGriefAngels.org are not affiliated with, endorsed by, sponsored by, "
    "or compensated by any network, station, studio, distributor or program listed here. "
    "No listing is a paid placement and no link earns us a commission. Listings are gathered "
    "from publicly published schedules and are subject to change, preemption and market-by-market "
    "differences without notice; please confirm with your local station. Many of these programs "
    "deal directly with death, dying, serious illness and loss, and some contain mature themes "
    "that are not suitable for children or for every bereaved person. Please read the content "
    "notes, use your own judgment, and stop watching at any time. Nothing here is medical, "
    "psychological or therapeutic advice, and watching a program is not a substitute for care "
    "from a qualified professional."
)


if __name__ == "__main__":
    sys.exit(main())
