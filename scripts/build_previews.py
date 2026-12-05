#!/usr/bin/env python3
"""
build_previews.py - regenerate docs/preview-*.html from the widget source.

The preview pages inline a copy of embed/grieffest-ota-widget.html so they can be
opened straight from GitHub Pages. Run this after editing the widget so the
previews do not drift away from the real thing.

    python3 scripts/build_previews.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDGET = os.path.join(ROOT, "embed", "grieffest-ota-widget.html")
DOCS = os.path.join(ROOT, "docs")

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Preview - {label}</title>
<style>
 body{{margin:0;background:#fff;color:#26222B;
      font:16px/1.6 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}}
 .host{{max-width:1240px;margin:0 auto;padding:24px 14px 50px}}
 h1{{font-size:1.05rem;color:#55505C;font-weight:600;margin:0 0 6px}}
 p.note{{font-size:.88rem;color:#7A737F;margin:0 0 18px}}
</style>
</head>
<body>
<div class="host">
  <h1>Preview: {label}</h1>
  <p class="note">{note}</p>
  <script>window.GFOTA_CONFIG = {config};</script>
{widget}
</div>
</body>
</html>
"""

VARIANTS = [
    ("preview-live.html", "live feed",
     "The widget reading the published feed, exactly as it will behave on GriefFest.com.",
     '{ feedUrl: "./feed/listings.json" }'),
    ("preview-fallback.html", "feed unreachable",
     "The feed URL is deliberately broken here, so you can see the evergreen fallback "
     "a visitor would get during an outage.",
     '{ feedUrl: "https://feed.unreachable.invalid/listings.json", timeoutMs: 1500 }'),
    ("preview-library.html", "library mode, no feed configured",
     "No feedUrl at all. This is exactly what a visitor sees if you paste the widget "
     "and never connect the GitHub feed.",
     '{}'),
]


def main():
    with open(WIDGET, "r", encoding="utf-8") as fh:
        widget = fh.read()
    for name, label, note, config in VARIANTS:
        out = PAGE.format(label=label, note=note, config=config, widget=widget)
        with open(os.path.join(DOCS, name), "w", encoding="utf-8") as fh:
            fh.write(out)
        print("wrote docs/%s" % name)


if __name__ == "__main__":
    main()
