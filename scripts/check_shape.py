#!/usr/bin/env python3
"""Check the site's shape rules, mechanically.

A convention nobody can verify drifts straight back, which is why this file exists instead
of a paragraph asking you to count by eye. Run it after editing any page:

    python scripts/check_shape.py

Rules, all of them from CLAUDE.md:
  work.html   8 entries, each a 33 to 48 word lead, exactly 4 points, 6 tags
  index.html  10 cards, each one line of 12 to 24 words with at least one measured figure
  notes.html  16 field logs, each 2 paragraphs and 3 tags, no project twice in a row
  all pages   every tag closed, every internal anchor resolving, no em or en dashes
              (experience.html has no counted shape; it is checked for those three)
  the docs    README.md and CLAUDE.md may not state a page count that is not the real one
"""
import html
import io
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ("index.html", "work.html", "notes.html", "experience.html")
VOID = {"img", "br", "hr", "meta", "link", "input", "source", "path", "circle", "rect", "use"}

fail = []


def bad(page, msg):
    fail.append("%s: %s" % (page, msg))


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def words(fragment):
    return len(text(fragment).split())


class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []

    def handle_startendtag(self, tag, attrs):
        # `<meta />` closes itself. The default implementation calls both handlers,
        # which made every self-closed void tag look like a stray close tag.
        pass

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            self.errors.append("</%s> closed out of order" % tag)
            del self.stack[self.stack.index(tag):]
        else:
            self.errors.append("stray </%s>" % tag)


src = {}
for page in PAGES:
    path = os.path.join(ROOT, page)
    if not os.path.exists(path):
        bad(page, "missing")
        continue
    src[page] = io.open(path, encoding="utf-8").read()

    p = Balance()
    p.feed(src[page])
    for e in p.errors:
        bad(page, e)
    if p.stack:
        bad(page, "unclosed tags: %s" % ", ".join(p.stack))

    # Aayush's standing rule: no em or en dashes in anything written for him.
    for dash in ("–", "—"):
        if dash in src[page]:
            i = src[page].index(dash)
            bad(page, "dash %r near: %s" % (dash, src[page][max(0, i - 50):i + 30].strip()))

if not src:
    print("no pages found")
    sys.exit(1)

# ---- work.html: 8 entries, 33 to 48 word lead, exactly 4 points, 6 tags ----
if "work.html" in src:
    w = src["work.html"]
    w = w[w.index('<section id="work"'):]
    entries = list(re.finditer(
        r'<span class="project-num">(\d+)</span>.*?<h3 class="project-title">(.*?)</h3>(.*?)'
        r'(?=<div class="project"|<div class="also">)', w, re.S))
    if len(entries) != 8:
        bad("work.html", "expected 8 full entries, found %d" % len(entries))
    for m in entries:
        num, title, body = m.group(1), text(m.group(2)).strip(), m.group(3)
        lead = re.search(r'<p class="project-desc">(.*?)</p>', body, re.S)
        if not lead:
            bad("work.html", "%s %s: no lead" % (num, title))
            continue
        n = words(lead.group(1))
        if not 33 <= n <= 48:
            bad("work.html", "%s %s: lead is %d words, must be 33 to 48" % (num, title, n))
        points = len(re.findall(r"<li>", body))
        if points != 4:
            bad("work.html", "%s %s: %d points, must be exactly 4" % (num, title, points))
        tags = re.search(r'project-tags">(.*?)</div>', body, re.S)
        count = len(re.findall(r"<span>", tags.group(1))) if tags else 0
        if count != 6:
            bad("work.html", "%s %s: %d tags, must be 6" % (num, title, count))
    if len(re.findall(r'class="also-item"', w)) != 2:
        bad("work.html", "expected 2 Also entries")

# ---- index.html: 10 cards, 12 to 24 word line, a figure on every one ----
if "index.html" in src:
    i = src["index.html"]
    cards = list(re.finditer(
        r'<h3 class="card-title"><a href="work\.html#([a-z0-9-]+)">(.*?)</a>.*?'
        r'<p class="card-line">(.*?)</p>\s*<p class="card-fig">(.*?)</p>', i, re.S))
    if len(cards) != 10:
        bad("index.html", "expected 10 cards, found %d" % len(cards))
    for m in cards:
        name, line, fig = text(m.group(2)).strip(), m.group(3), m.group(4)
        n = words(line)
        if not 12 <= n <= 24:
            bad("index.html", "%s: card line is %d words, must be 12 to 24" % (name, n))
        if not text(fig).strip():
            bad("index.html", "%s: no measured figure, which is what a card is for" % name)
    rows = len(re.findall(r'class="log-project"', i))
    if rows != 16:
        bad("index.html", "expected 16 field log titles, found %d" % rows)

# ---- notes.html: 16 logs, 2 paragraphs, 3 tags, no project twice in a row ----
if "notes.html" in src:
    n = src["notes.html"]
    logs = re.findall(r'<article class="note" id="(.*?)">(.*?)</article>', n, re.S)
    if len(logs) != 16:
        bad("notes.html", "expected 16 field logs, found %d" % len(logs))
    projects = []
    for slug, body in logs:
        meta = re.search(r"<span>Field log · (.*?)</span>", body)
        projects.append(meta.group(1) if meta else "?")
        title = re.search(r'note-title">(.*?)</h3>', body)
        label = text(title.group(1)).strip() if title else slug
        paras = len(re.findall(r"<p>", body))
        if paras != 2:
            bad("notes.html", "%s: %d paragraphs, must be 2" % (label, paras))
        tags = re.search(r'note-tags">(.*?)</div>', body, re.S)
        count = len(re.findall(r"<span>", tags.group(1))) if tags else 0
        if count != 3:
            bad("notes.html", "%s: %d tags, must be 3" % (label, count))
    for a, b in zip(projects, projects[1:]):
        if a == b:
            bad("notes.html", "%s appears twice in a row; interleave the logs" % a)

# ---- every internal anchor resolves ----
for page, body in src.items():
    for m in re.finditer(r'href="(index|work|notes|experience)\.html#([a-z0-9-]+)"', body):
        target = "%s.html" % m.group(1)
        if target not in src:
            bad(page, "link to missing page %s" % target)
        elif ('id="%s"' % m.group(2)) not in src[target]:
            bad(page, "anchor #%s does not exist in %s" % (m.group(2), target))

# Docs that count the pages go stale the moment a page is added, which happened within a
# day of the split: README.md and CLAUDE.md both still said "all three pages". A spelled
# number next to the word "pages" has to match reality. Specs are dated designs, so they
# are exempt.
SPELLED = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
for doc in ("README.md", "CLAUDE.md"):
    path = os.path.join(ROOT, doc)
    if not os.path.exists(path):
        continue
    prose = io.open(path, encoding="utf-8").read()
    for word, said in SPELLED.items():
        if said == len(PAGES):
            continue
        near = "(?i)(?<![a-z])" + word + "(?![a-z])[^.]{0,24}?(?<![a-z-])pages?(?![a-z])"
        for m in re.finditer(near, prose):
            bad(doc, 'says "%s" but there are %d pages' % (m.group(0).strip(), len(PAGES)))


# ---- styles.css: the two numeric floors DESIGN.md states ----
# Both were broken until 2026-11-26 with nothing to catch it: --muted sat at 4.3:1 on --bg-2
# (AA wants 4.5:1) and tags and labels were 9 to 10px. A rule in DESIGN.md alone is not
# re-read before the next colour or size tweak; this is.
css = io.open(os.path.join(ROOT, "styles.css"), encoding="utf-8").read()
# Comments out first: the --muted comment quotes "--bg-2: #726d67", which read as a token.
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

def luminance(hexcode):
    rgb = [int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

tokens = dict(re.findall(r"--([a-z0-9-]+):[ ]*#([0-9a-fA-F]{6})", css))
if "muted" in tokens and "bg-2" in tokens:
    hi, lo = sorted((luminance(tokens["muted"]), luminance(tokens["bg-2"])), reverse=True)
    ratio = (hi + 0.05) / (lo + 0.05)
    if ratio < 4.5:
        bad("styles.css", "--muted on --bg-2 is %.2f:1, below the 4.5:1 floor in DESIGN.md" % ratio)
else:
    bad("styles.css", "--muted or --bg-2 is no longer a hex token; update this check")
for px in re.findall(r"font-size:[ ]*([0-9.]+)px", css):
    if float(px) < 11:
        bad("styles.css", "font-size %spx is below the 11px floor in DESIGN.md" % px)

if fail:
    print("FAIL (%d)" % len(fail))
    for f in fail:
        print("  " + f)
    sys.exit(1)

for page in PAGES:
    body = src[page][src[page].index("<body"):]
    stripped = body
    for t in ("script", "style"):
        stripped = re.sub("<%s[^>]*>.*?</%s>" % (t, t), "", stripped, flags=re.S)
    print("  %-17s %5d words" % (page, len(text(re.sub(r"<[^>]+>", " ", stripped)).split())))
print("OK: 4 pages, 8 entries, 10 cards, 16 logs, every anchor resolving, no stray dashes")
