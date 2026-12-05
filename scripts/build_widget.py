#!/usr/bin/env python3
"""
build_widget.py - assemble the paste-ready embed from the template and the data.

    python3 scripts/build_widget.py

Reads   embed/widget.template.html
        data/i18n.json          (interface, taxonomy, disclaimer, evergreen text)
        data/evergreen.json     (the standing library)
Writes  embed/grieffest-ota-widget.html

The data is inlined rather than fetched, so the widget works in every failure
mode: a visitor who has chosen Hindi still reads Hindi when the feed is down.

Run this after editing the template, the translations or the evergreen library,
then re-paste the output into the Hostinger embed element.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "embed", "widget.template.html")
OUTPUT = os.path.join(ROOT, "embed", "grieffest-ota-widget.html")
DATA = os.path.join(ROOT, "data")

# Fields the widget actually reads. Everything else stays out of the payload.
EVERGREEN_FIELDS = ("id", "title", "kind", "priority_tier", "network", "audience",
                    "themes", "content_notes", "source_url", "runtime_min", "year",
                    "watch", "watch_note")


def load(name):
    with open(os.path.join(DATA, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def compact(obj):
    """Minified JSON, non-ASCII left as real characters so the file stays readable."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def main():
    for path in (TEMPLATE, os.path.join(DATA, "i18n.json"),
                 os.path.join(DATA, "evergreen.json")):
        if not os.path.exists(path):
            raise SystemExit("missing input: " + path)

    with open(TEMPLATE, "r", encoding="utf-8") as fh:
        tpl = fh.read()

    i18n = load("i18n.json")
    evergreen = load("evergreen.json")

    # The widget gets descriptions from the i18n pack, so strip the English
    # prose out of the evergreen array and avoid shipping it twice.
    slim = []
    for item in evergreen["items"]:
        row = {k: item[k] for k in EVERGREEN_FIELDS if k in item}
        slim.append(row)

    missing = []
    for item in slim:
        for code in i18n["evergreen"]:
            if item["id"] not in i18n["evergreen"][code]:
                missing.append("%s/%s" % (code, item["id"]))
    if missing:
        raise SystemExit("evergreen translations missing for: " + ", ".join(missing))

    payload = {
        "languages": i18n["languages"],
        "ui": i18n["ui"],
        "themes": i18n["themes"],
        "notes": i18n["notes"],
        "evergreen": i18n["evergreen"],
    }

    out = tpl.replace("/*{{I18N}}*/", compact(payload))
    out = out.replace("/*{{EVERGREEN}}*/", compact(slim))

    leftovers = re.findall(r"/\*\{\{[A-Z_]+\}\}\*/", out)
    if leftovers:
        raise SystemExit("unfilled placeholders: " + ", ".join(sorted(set(leftovers))))

    with open(OUTPUT, "w", encoding="utf-8") as fh:
        fh.write(out)

    size = len(out.encode("utf-8"))
    print("built embed/grieffest-ota-widget.html")
    print("  languages ......... %s" % ", ".join(l["code"] for l in i18n["languages"]))
    print("  interface strings . %d per language" % len(i18n["ui"]["en"]))
    print("  themes / notes .... %d / %d terms" % (len(i18n["themes"]["en"]),
                                                   len(i18n["notes"]["en"])))
    print("  evergreen titles .. %d, translated into every language" % len(slim))
    print("  payload ........... %.1f KB (about %.0f KB over the wire, gzipped)"
          % (size / 1024.0, size / 1024.0 * 0.26))
    return 0


if __name__ == "__main__":
    sys.exit(main())
