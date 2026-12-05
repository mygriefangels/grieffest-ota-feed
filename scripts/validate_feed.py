#!/usr/bin/env python3
"""
validate_feed.py - the gate that stands between the curator and the public page.

This is the enforcement half of the curation policy. build_feed.py applies the
rules; this script independently re-checks the finished artifact and FAILS THE
BUILD if anything slipped through. A failed validation means the previously
published feed stays live, which is the safe outcome.

Checks:
  1. The feed is well-formed JSON matching the expected schema.
  2. Every item sits on an allowlisted free over-the-air network.
  3. No item matches any exclusion term (horror, crime/procedural, graphic
     violence, partisan politics, sectarian proselytizing) unless it carries an
     explicit, human-approved exemption.
  4. No item matches the title blocklist.
  5. Every item is English or explicitly English-subtitled/dubbed.
  6. The non-endorsement and sensitive-content disclaimer is present and intact.
  7. Required third-party attribution is present.
  8. Documentaries and true stories sort ahead of narrative drama.
  9. The evergreen fallback library is non-empty.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_feed as bf  # noqa: E402  reuse the exact same matchers

FEED = os.path.join(ROOT, "docs", "feed", "listings.json")

REQUIRED_DISCLAIMER_PHRASES = [
    "not affiliated",
    "not suitable for children",
    "subject to change",
    "not a substitute",
]


def fail(errors):
    print("\nVALIDATION FAILED - the feed was NOT published.\n")
    for e in errors:
        print("  x " + e)
    print("\n%d problem(s). The previously published feed remains live.\n" % len(errors))
    sys.exit(1)


def main():
    errors, warnings = [], []

    if not os.path.exists(FEED):
        fail(["docs/feed/listings.json does not exist"])

    with open(FEED, "r", encoding="utf-8") as fh:
        try:
            feed = json.load(fh)
        except json.JSONDecodeError as err:
            fail(["listings.json is not valid JSON: %s" % err])

    rules = bf.load_json("curation-rules.json")

    if feed.get("schema") != "grieffest-ota-feed/v1":
        errors.append("unexpected schema: %r" % feed.get("schema"))

    disclaimer = (feed.get("disclaimer") or "").lower()
    for phrase in REQUIRED_DISCLAIMER_PHRASES:
        if phrase not in disclaimer:
            errors.append("disclaimer is missing the required phrase: %r" % phrase)

    credits = {c.get("source") for c in feed.get("credits", [])}
    for required in rules["attribution_required"]:
        if required["source"] not in credits:
            errors.append("missing required attribution for %s (%s)"
                          % (required["source"], required["license"]))

    items = feed.get("items", [])
    evergreen = feed.get("evergreen", [])

    if not evergreen:
        errors.append("evergreen fallback library is empty; the widget would have "
                      "nothing to show during an outage")

    for group_name, group in (("weekly", items), ("evergreen", evergreen)):
        for item in group:
            title = item.get("title", "<untitled>")
            label = "%s/%s" % (group_name, title)

            if group_name == "weekly":
                if bf.network_tier(item.get("network", ""), rules) is None:
                    errors.append("%s: network %r is not an allowlisted free "
                                  "over-the-air network" % (label, item.get("network")))

            blocked = bf.title_blocked(title, rules)
            if blocked:
                errors.append("%s: matches the title blocklist entry %r" % (label, blocked))

            haystack = " ".join(bf.norm(item.get(k, "")) for k in
                                ("title", "episode_title", "synopsis", "why_included"))
            haystack += " " + " ".join(bf.norm(t) for t in item.get("themes", []))
            vetoes = bf.exclusion_hits(haystack, title, rules)
            if vetoes:
                errors.append("%s: exclusion term(s) present -> %s"
                              % (label, ", ".join("%s:%s" % v for v in vetoes)))

            lang = bf.norm(item.get("language", "english"))
            if "english" not in lang and not any(
                    k in haystack for k in ("subtitle", "dubbed", "english dub")):
                errors.append("%s: language %r without an English subtitle or dub note"
                              % (label, item.get("language")))

            if item.get("audience") == "excluded":
                errors.append("%s: carries an excluded audience rating" % label)

            if not item.get("synopsis"):
                warnings.append("%s: no synopsis, the card will look thin" % label)
            if not isinstance(item.get("content_notes"), list):
                errors.append("%s: content_notes must be a list" % label)

    tiers = [i.get("priority_tier", 2) for i in items if not i.get("editorial")]
    if tiers != sorted(tiers):
        errors.append("priority order broken: documentaries and true stories must "
                      "appear before narrative drama")

    if errors:
        fail(errors)

    print("VALIDATION PASSED")
    print("  weekly items ........ %d" % len(items))
    print("  tier-1 (doc/true) ... %d" % sum(1 for i in items if i.get("priority_tier") == 1))
    print("  evergreen fallback .. %d" % len(evergreen))
    print("  exclusions ........ clean (horror, crime/procedural, graphic violence,")
    print("                      partisan political, sectarian proselytizing)")
    print("  disclaimer ........ present")
    print("  attribution ....... present (%s)" % ", ".join(sorted(credits)))
    for w in warnings:
        print("  ! " + w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
