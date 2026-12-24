"""Write the favicon and link-preview tags into every page's <head>.

Link previews on Discord, Reddit, X and Instagram come from Open Graph and
Twitter card tags. This script builds them from each page's <title> and
<meta name="description">, plus the preview image listed below, and writes
them between marker comments:

    <!-- meta -->  ...  <!-- /meta -->

The markers are added after the description the first time. Preview images
are 1200 x 630 and live in public/static/images/og/. Run from the repo root
after adding a page or changing a title or description:

    python3 scripts/sync-meta.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = "https://warforge.onrender.com/"

# page: (preview image in static/images/og/, alt text, og:type)
PAGES = {
    "index.html": ("home.jpg", "Armies on the WARFORGE board, with the WARFORGE name", "website"),
    "factions.html": ("factions.jpg", "The six factions' castles on the WARFORGE board", "website"),
    "faction-vanguard.html": ("vanguard.jpg", "A Vanguard castle on the WARFORGE board", "website"),
    "faction-empire.html": ("empire.jpg", "The six factions' castles on the WARFORGE board", "website"),
    "faction-ironborne.html": ("ironborne.jpg", "An Ironborne siege in WARFORGE", "website"),
    "faction-raiders.html": ("raiders.jpg", "A naval battle in WARFORGE", "website"),
    "faction-horde.html": ("horde.jpg", "A HORDE siege in WARFORGE", "website"),
    "faction-damned.html": ("damned.jpg", "A host of the Damned in WARFORGE", "website"),
    "updates.html": ("dev-diary.jpg", "The WARFORGE board on the war table", "website"),
    "dev-diary-1.html": ("dev-diary-1.jpg", "The WARFORGE title screen", "article"),
    "dev-diary-2.html": ("dev-diary-2.jpg", "The WARFORGE board on the war table", "article"),
    "dev-diary-3.html": ("dev-diary-3.jpg", "A HORDE army fighting the Ironborne in WARFORGE", "article"),
    "dev-diary-4.html": ("dev-diary-4.jpg", "Knights and an enemy army facing each other on the WARFORGE board", "article"),
    "dev-diary-5.html": ("dev-diary-5.jpg", "A battle beside a Vanguard castle in WARFORGE", "article"),
    "about.html": ("about.jpg", "The WARFORGE board game on the table", "website"),
    "press.html": ("press.jpg", "The WARFORGE board from above the war table", "website"),
    "tools.html": ("tabletop.jpg", "The WARFORGE board game on the table", "website"),
    "battle-calculator.html": ("tabletop.jpg", "The WARFORGE board game on the table", "website"),
    "resources.html": ("tabletop.jpg", "The WARFORGE board game on the table", "website"),
}

ICONS = """<link rel="icon" href="{p}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{p}favicon-32.png">
<link rel="apple-touch-icon" href="{p}apple-touch-icon.png">
<meta name="theme-color" content="#0f0e0d">"""

BLOCK = re.compile(r"\n?<!-- meta -->.*?<!-- /meta -->", re.S)


def attr(text):
    return html.escape(html.unescape(text), quote=True)


def build(page, head):
    if page.name == "404.html":
        return ICONS.format(p="/")
    title = re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', head).group(1)
    image, alt, kind = PAGES[page.name]
    url = SITE if page.name == "index.html" else SITE + page.name
    img = f"{SITE}static/images/og/{image}"
    t, d, a = attr(title), attr(desc), attr(alt)
    return "\n".join([
        ICONS.format(p=""),
        f'<link rel="canonical" href="{url}">',
        '<meta property="og:site_name" content="WARFORGE: Realms at War">',
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{a}">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:site" content="@HeirsoftheWolf">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{img}">',
        f'<meta name="twitter:image:alt" content="{a}">',
    ])


changed = 0
for page in sorted(PUBLIC.glob("*.html")):
    if page.name != "404.html" and page.name not in PAGES:
        print("no preview image listed for", page.name, "- add it to PAGES")
        continue
    text = page.read_text(encoding="utf-8")
    head_end = text.index("</head>")
    head = text[:head_end]
    # Drop older hand-written preview tags; this script owns them now.
    head = re.sub(r'\n<meta (?:property="og:|name="twitter:)[^>]*>', "", BLOCK.sub("", head))
    block = f"<!-- meta -->\n{build(page, head)}\n<!-- /meta -->"
    anchor = re.search(r'<meta name="(?:description|robots)"[^>]*>', head)
    head = head[:anchor.end()] + "\n" + block + head[anchor.end():]
    new = head + text[head_end:]
    if new != text:
        page.write_text(new, encoding="utf-8")
        changed += 1
        print("updated", page.name)
print(f"{changed} page(s) updated")
