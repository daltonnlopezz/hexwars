"""Copy the shared menu bar and footer into every new-style page.

The site is plain static HTML, so the shared parts live in partials/ and this
script writes them into each page between marker comments:

    <!-- layout:header active=factions -->  ...  <!-- /layout:header -->
    <!-- layout:footer -->                   ...  <!-- /layout:footer -->

active can be factions, diary, about or home. Run from the repo root after
editing a partial:  python3 scripts/sync-layout.py
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
PARTS = {n: (ROOT / "partials" / f"{n}.html").read_text(encoding="utf-8").strip() for n in ("header", "footer")}
PATTERN = re.compile(r"(<!-- layout:(header|footer)([^>]*)-->)(.*?)(<!-- /layout:\2 -->)", re.S)

def fill(match):
    start, name, args, _, end = match.groups()
    active = re.search(r"active=(\w+)", args)
    html = PARTS[name]
    for key in ("factions", "diary", "about"):
        html = html.replace("{{%s}}" % key, ' aria-current="page"' if active and active.group(1) == key else "")
    return f"{start}\n{html}\n{end}"

changed = 0
for page in sorted(PUBLIC.glob("*.html")):
    text = page.read_text(encoding="utf-8")
    if "<!-- layout:" not in text:
        continue
    new = PATTERN.sub(fill, text)
    if new != text:
        page.write_text(new, encoding="utf-8")
        changed += 1
        print("updated", page.name)
print(f"{changed} page(s) updated")
