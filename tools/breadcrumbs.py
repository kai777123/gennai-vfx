"""Breadcrumb line and BreadcrumbList data on every page, taken from the section of index.html that links it.

Run after build_site.py:  python -I site/tools/breadcrumbs.py   (safe to run again)
"""
import json, re
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
BASE = "https://kai777123.github.io/gennai-vfx/"
HOME = "Godot 4 VFX Packs by gennai"
SECT = {"guides": "Guides", "fixes": "Fixes", "tools": "Tools"}
MARK = re.compile(r'<script type="application/ld\+json" data-crumbs>.*?</script>\s*', re.S)
LINE = re.compile(r'<p class="meta"><a href="(?:\./|\.\./)">Godot 4 VFX Packs by gennai</a> (?:›|&rsaquo;) .*?</p>')


def main():
    idx = (SITE / "index.html").read_text(encoding="utf-8")
    pos = {k: idx.index(f'id="{k}"') for k in SECT}
    n = 0
    for f in sorted([*SITE.glob("*.html"), *SITE.glob("vfx/*.html"), *SITE.glob("tool/*.html")]):
        t = src = f.read_bytes().decode("utf-8")
        rel = f.relative_to(SITE).as_posix()
        if rel == "index.html" or not LINE.search(t):
            continue
        up = "../" if "/" in rel else "./"
        name = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)).strip()
        name = re.sub(r"&#x27;|&#39;", "'", name).replace("&amp;", "&")
        items = [(HOME, BASE)]
        if rel == "about.html":
            crumb = "About"
        elif rel == "free-godot-4-vfx.html":
            crumb = "Free"
        elif rel == "vfx/index.html":
            crumb = "Try the effects"
        elif rel.startswith("vfx/"):
            crumb = '<a href="./">Try the effects</a>'
            items.append(("Try the effects", BASE + "vfx/"))
        else:
            at = idx.find(f'href="{rel}"', pos["guides"])
            if at < 0:
                key = "tools" if rel.startswith("tool/") else "guides"
            else:
                key = max((k for k in SECT if pos[k] < at + 40), key=lambda k: pos[k])
            crumb = f'<a href="{up}#{key}">{SECT[key]}</a>'
            items.append((SECT[key], BASE + "#" + key))
        items.append((name, None))
        data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": a, **({"item": u} if u else {})} for i, (a, u) in enumerate(items)]}
        nl = "\r\n" if "\r\n" in t else "\n"
        t = MARK.sub("", t)
        t = LINE.sub(lambda m: f'<p class="meta"><a href="{up}">{HOME}</a> › {crumb}</p>', t, count=1)
        t = t.replace("</head>", f'<script type="application/ld+json" data-crumbs>{json.dumps(data, ensure_ascii=False)}</script>{nl}</head>', 1)
        if t != src:
            f.write_bytes(t.encode("utf-8"))
            n += 1
        print(rel, "|", re.sub(r"<[^>]+>", "", crumb))
    print("changed", n)


main()
