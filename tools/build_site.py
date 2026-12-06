"""Rebuild site/index.html and site/README.md from shop_footer.json and each pack.

Run:  python -I site/tools/build_site.py
Facts come from the catalog (live packs only), pack.json (preset counts, Godot
versions, renderers) and the READMEs (sprite packs). Nothing is guessed: a value
that cannot be read is left out and printed as MISSING.
"""
import json, re, html, importlib.util, subprocess, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]      # C:\gennai
SITE = ROOT / "site"
CATALOG = ROOT / "tools/vfxpack/listing/shop_footer.json"
WHICH = ROOT / "ユーザ用/39_WhichPack_1020/which_pack.md"
BASE = "https://kai777123.github.io/gennai-vfx/"
SHOP = "https://gennai.itch.io"
BLUESKY = "https://bsky.app/profile/gennaivfx.bsky.social"
UTM = "?utm_source=github_pages&utm_medium=catalog"
H1 = "Godot 4 VFX Packs by gennai"
# Shown as "Updated" on the catalog. Change by hand when the catalog's content changes.
UPDATED = "2026-12-06"
# Guide pages (file, title, one line). Added by hand when a page is written.
GUIDES = [("fire-effect-godot-4.html", "How to make a fire effect in Godot 4",
           "A campfire in about 60 lines of GDScript, variations, where particles stop being enough, and the pack."),
          ("lightning-effect-godot-4.html", "How to make a lightning effect in Godot 4",
           "A bolt in about 80 lines: midpoint displacement, camera-facing ribbons, branches, and the pack."),
          ("ice-effect-godot-4.html", "How to make a freeze and frost effect in Godot 4",
           "Frost over any mesh with a next_pass shader in about 75 lines, an ice shell, thawing, and the pack."),
          ("rain-effect-godot-4.html", "How to make rain in Godot 4",
           "Rain that follows the camera in about 40 lines, snow and fog, shelter and splashes, and the pack."),
          ("explosion-effect-godot-4.html", "How to make an explosion effect in Godot 4",
           "Flash, fireball, smoke, dust ring and debris in one script and three small shaders, the timing, variations, and the pack."),
          ("hit-flash-godot-4.html", "How to make a hit flash and blood effect in Godot 4",
           "A white hit flash, a squash and a blood spray in 3D and 2D, the timing that sells the impact, and the pack."),
          ("sword-trail-godot-4.html", "How to make a sword trail and slash effect in Godot 4",
           "A fading ribbon from the blade's base and tip in about 45 lines, smoothing, slashes and hits, and the pack."),
          ("compatibility-renderer-vfx-godot-4.html", "Why effects look different in Godot 4's Compatibility renderer and Web exports",
           "sRGB and no HDR: measured differences on 4.4.1 and 4.7.2 (vertex colours, shadowed lights, glow, stacked particles) and the shader code that makes them match."),
          ("best-godot-4-vfx-packs.html", "Best Godot 4 VFX packs in 2026 (free and paid)",
           "23 packs from 12 authors compared by use: price, 2D or 3D, Godot version, free versions and browser demos. Mine are in the list, said up front.")]
# One repository per free effect (listed in README.md since 057679b)
REPO_LIST = [
 "- [Fire and explosion (PYROLUX Lite)](https://github.com/kai777123/godot-4-free-fire-vfx)",
 "- [Lightning and laser (ARCFLUX Lite)](https://github.com/kai777123/godot-4-free-lightning-vfx)",
 "- [Rain (NIMBLUX Lite)](https://github.com/kai777123/godot-4-free-rain-vfx)",
 "- [Smoke (from PYROLUX)](https://github.com/kai777123/godot-4-free-smoke-vfx)",
 "- [Sword trail and slash (EDGEFLUX Lite)](https://github.com/kai777123/godot-4-free-sword-vfx)",
 "- [Ice Lance (GLACILUX Lite)](https://github.com/kai777123/godot-4-free-ice-lance-vfx)",
 "- [Bullet Impact (MUZZLUX Lite)](https://github.com/kai777123/godot-4-free-gun-vfx)",
 "- [Dark Magic Bolt (GLYPHLUX Lite)](https://github.com/kai777123/godot-4-free-magic-bolt-vfx)",
 "- [Dissolve Shader (from CINELUX)](https://github.com/kai777123/godot-4-free-dissolve-vfx)",
 "- [Fireball (from PYROLUX)](https://github.com/kai777123/godot-4-free-fireball-vfx)",
 "- [Fireflies (ATMOLUX Lite)](https://github.com/kai777123/godot-4-free-fireflies-vfx)",
 "- [Fog (from NIMBLUX)](https://github.com/kai777123/godot-4-free-fog-vfx)",
 "- [Footstep and Landing Dust (TERRALUX Lite)](https://github.com/kai777123/godot-4-free-footstep-dust-vfx)",
 "- [Water Bolt (UNDALUX Lite)](https://github.com/kai777123/godot-4-free-water-bolt-vfx)",
 "- [Shockwave (from ARCFLUX)](https://github.com/kai777123/godot-4-free-shockwave-vfx)"
]
# gennai's single shaders on godotshaders.com (group, [(title, url)]). Added by hand when one is posted.
SHADER_INTRO = 'Some effects are also posted on godotshaders.com as one shader each, under MIT. They are smaller than the packs: one effect and its settings in a single shader file.'
SHADERS = [
 ('Fire and explosions', [('Torch Flame Shader (Fire on One Quad)', 'https://godotshaders.com/shader/torch-flame-shader-fire-on-one-quad/'), ('Explosion Fireball Shader', 'https://godotshaders.com/shader/explosion-fireball-shader/'), ('Shockwave Ring Shader (Expanding Ground Blast)', 'https://godotshaders.com/shader/shockwave-ring-shader-expanding-ground-blast/'), ('Muzzle Flash Shader (Random Shape per Shot)', 'https://godotshaders.com/shader/muzzle-flash-shader-random-shape-per-shot/'), ('Pixel Art Explosion Shader (2D)', 'https://godotshaders.com/shader/pixel-art-explosion-shader-2d/'), ('Smoke Shader (Rising Column on One Quad)', 'https://godotshaders.com/shader/smoke-shader-rising-column-on-one-quad/')]),
 ('Lightning, beams and sci-fi', [('Laser Beam and Lightning Shader', 'https://godotshaders.com/shader/laser-and-lightning-beam/'), ('Pixel Art Laser Beam Shader (2D)', 'https://godotshaders.com/shader/pixel-art-laser-beam-shader-2d/'), ('Energy Shield Shader with Hit Ripple', 'https://godotshaders.com/shader/energy-shield-with-hit-ripple/'), ('Hologram Shader (Scanlines, Flicker and Glitch)', 'https://godotshaders.com/shader/hologram-shader-scanlines-flicker-and-glitch/')]),
 ('Magic and status effects', [('Magic Circle Shader (Procedural Runes)', 'https://godotshaders.com/shader/procedural-magic-circle-2/'), ('Portal Shader (Swirling Vortex)', 'https://godotshaders.com/shader/portal-shader-swirling-vortex/'), ('Dissolve Shader with Glowing Edge', 'https://godotshaders.com/shader/dissolve-shader-with-glowing-edge/'), ('Poison Effect Shader for Any Mesh', 'https://godotshaders.com/shader/poison-effect-shader-for-any-mesh/'), ('Frost Shader Overlay for Any Mesh', 'https://godotshaders.com/shader/frost-overlay-for-any-mesh/'), ('Level Up Light Shader (Rising Rings and Sparkles)', 'https://godotshaders.com/shader/level-up-light-shader-rising-rings-and-sparkles/')]),
 ('Combat and items', [('Sword Slash Shader (Arc Trail)', 'https://godotshaders.com/shader/sword-slash-arc/'), ('Blood Splatter Decal Shader', 'https://godotshaders.com/shader/blood-splatter-decal-shader/'), ('Ground Crack Shader (Spreading Decal)', 'https://godotshaders.com/shader/ground-crack-shader-spreading-decal/'), ('Loot Beam Shader (Rarity Light Pillar)', 'https://godotshaders.com/shader/loot-beam-shader-rarity-light-pillar/'), ('Outline Highlight Shader (Pulsing Item Glow)', 'https://godotshaders.com/shader/outline-highlight-shader-pulsing-item-glow/')]),
 ('Weather and scenery', [('Rain Ripples Shader for Wet Floors', 'https://godotshaders.com/shader/rain-ripples-on-a-wet-floor/'), ('Wet Floor Shader with Puddles', 'https://godotshaders.com/shader/wet-floor-shader-with-puddles/'), ('Ground Fog Shader (Drifting Low Mist, No Fog Volumes)', 'https://godotshaders.com/shader/ground-fog-shader-drifting-low-mist-no-fog-volumes/'), ('God Rays Shader (Fake Light Shafts, No Volumetric Fog)', 'https://godotshaders.com/shader/fake-god-rays-light-shafts-no-volumetric-fog/'), ('Grass Wind Shader (Swaying Blades with Moving Gusts)', 'https://godotshaders.com/shader/grass-wind-shader-swaying-blades-with-moving-gusts/'), ('Fireflies Shader (Blinking Lights, No Particles)', 'https://godotshaders.com/shader/fireflies-shader-blinking-lights-no-particles/')]),
]
# itch public titles that differ from the catalog name (catalog starts with a coined word)
TITLE_OVERRIDE = {"fx2": "Pixel Art Laser Beam & Lightning VFX (ARCBIT)"}
# sprite packs without a pack.json: README that states Godot / Unity support
SPRITE_README = {"fx2": "fx2/docs/README_full.md",
                 "px_explosion": "px_explosion/pack/full/ARCBIT_Explosion/README.md"}
missing = []
_spec = importlib.util.spec_from_file_location('vfx_pages', Path(__file__).with_name('vfx_pages.py'))
vfx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vfx)


def read_use_texts():
    """slug -> short use phrase from which_pack.md ('Fire, explosions: [..](url), 49 presets')."""
    out = {}
    if not WHICH.exists():
        missing.append("which_pack.md not found: use-phrases come from catalog blurbs")
        return out
    for line in WHICH.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(.+?):\s*\[.+?\]\(https://gennai\.itch\.io/([^)]+)\)", line)
        if m:
            out[m.group(2)] = m.group(1).strip()
    return out


def lc_first(s):
    return s[0].lower() + s[1:] if s and not s[:2].isupper() else s


def load():
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    uses = read_use_texts()
    packs = []
    for c in cat["catalog"]:
        if not c.get("live"):
            continue
        k = c["key"]
        p = {"key": k, "name": TITLE_OVERRIDE.get(k, c["name"]), "slug": c["slug"],
             "lite": c.get("lite_slug"), "blurb": c.get("blurb", "")}
        p["use"] = uses.get(c["slug"])
        if not p["use"]:
            missing.append(f"{k}: no use phrase in which_pack.md")
            p["use"] = p["blurb"].split(",")[0] if p["blurb"] else p["name"]
        pj = ROOT / k / "pack.json"
        if pj.exists() and not c.get("no_pack_json") and k not in SPRITE_README:
            d = json.loads(pj.read_text(encoding="utf-8"))
            cn = d.get("counts", {})
            p["presets"] = cn.get("presets")
            p["p3d"], p["p2d"] = cn.get("presets_3d"), cn.get("presets_2d")
            g = d.get("godot", {})
            p["tested"] = g.get("versions", [])
            p["renderers"] = g.get("renderers", [])
            p["sprite"] = False
            if p["presets"] is None:
                missing.append(f"{k}: counts.presets missing")
        else:
            p["sprite"] = True
            rd = ROOT / SPRITE_README[k] if k in SPRITE_README else None
            txt = rd.read_text(encoding="utf-8") if rd and rd.exists() else ""
            m = re.search(r"^(\d+)\s+(?:pixel-art|effects)", c.get("blurb", "")) or re.search(r"\b(\d+) effects", txt)
            p["effects"] = int(m.group(1)) if m else None
            if p["effects"] is None:
                missing.append(f"{k}: effect count not found")
            gm = re.search(r"Godot (4\.\d+)\+", txt)
            p["godot_min"] = gm.group(1) if gm else None
            tm = re.search(r"tested on (4\.\d+\.\d+) and (4\.\d+\.\d+)", txt)
            p["tested"] = list(tm.groups()) if tm else []
            p["unity"] = bool(re.search(r"Unity 20\d\d", txt))
            if not p["godot_min"]:
                missing.append(f"{k}: Godot minimum not found in README")
        packs.append(p)
    # Sales order (best sellers first), then the rest in catalog order.
    order = ["set_a_1004", "volt", "ice", "weather", "set_b_1004", "gun",
             "earth", "ambient", "px_explosion", "fx2"]
    packs.sort(key=lambda q: order.index(q["key"]) if q["key"] in order else len(order))
    return cat, packs


def count_text(p):
    if p["sprite"]:
        return f"{p['effects']} sprite effects" if p["effects"] else ""
    return f"{p['presets']} presets" if p["presets"] else ""


def desc_lines(p):
    """Two fact lines per pack (the third line is the link line)."""
    if p["sprite"]:
        l1 = re.sub(r",? (?:Godot|Unity)[^,]* included$", "", p["blurb"])
        l1 = l1[0].upper() + l1[1:] + "."
        eng = []
        if p.get("godot_min"):
            eng.append(f"a Godot {p['godot_min']}+ project")
        if p.get("unity"):
            eng.append("a Unity package")
        l2 = "Sprite sheets for any engine" + (", with " + " and ".join(eng) + " included." if eng else ".")
        return [l1, l2]
    blurb = p["blurb"] or f"{lc_first(p['use'])}, 3D + 2D, {p['presets']} presets"
    l1 = blurb[0].upper() + blurb[1:] + "."
    l2 = f"{p['p3d']} 3D and {p['p2d']} 2D presets, all made in code."
    return [l1, l2]


def url(slug):
    return f"{SHOP}/{slug}{UTM}"


def faq(packs):
    godot_packs = [p for p in packs if not p["sprite"]]
    common = set(godot_packs[0]["tested"])
    for p in godot_packs:
        common &= set(p["tested"])
    extra = sorted({v for p in godot_packs for v in p["tested"]} - common)
    tested = " and ".join(sorted(common))
    a1 = (f"The Godot packs need Godot 4.4 or newer and are tested on {tested}. "
          + (f"Ice & Frost was also tested on {', '.join(extra)}. " if extra and len([p for p in godot_packs if set(p['tested']) - common]) == 1 else (f"Some were also tested on {', '.join(extra)}. " if extra else ""))
          + "Versions in between should work too.")
    a2 = ("They're tested on Forward+, Mobile and Compatibility, and Web exports use Compatibility. "
          "The itch pages have browser demos you can try first.")
    a3 = ("You can use a pack in commercial or non-commercial games, apps and videos. It's royalty-free and needs no credit, "
          "and exported builds that contain it are fine. You can't resell or redistribute the pack itself. "
          "LICENSE.txt in the download has the full text.")
    a4 = ("A free version is a small slice of its pack, enough to try the look and the setup. "
          "The paid pack has the whole preset list and all the demo scenes. The itch page of each free version says what's in it.")
    uni = [p for p in packs if p.get("unity")]
    names = "; ".join(p["name"] for p in uni)
    a5 = (f"These ship with a Unity package: {names}. " if uni else "")
    a5 += "The other packs are Godot 4 only."
    return [("Godot 4.4 to 4.7", a1),
            ("Web exports and Compatibility", a2),
            ("License", a3),
            ("Free and paid versions", a4),
            ("Unity support", a5)]


def lastmod(rel):
    """The page's own content date (JSON-LD dateModified, or UPDATED for the catalog).
    Otherwise today if it differs from git HEAD, else its last commit date."""
    if rel == "index.html":
        return UPDATED
    m = re.search(r'"dateModified": "(\d{4}-\d\d-\d\d)"', (SITE / rel).read_text(encoding="utf-8"))
    if m:
        return m.group(1)
    def git(*a):
        return subprocess.run(["git", "-C", str(SITE), *a], capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "--", rel):
        return datetime.date.today().isoformat()
    return git("log", "-1", "--format=%cs", "--", rel) or datetime.date.today().isoformat()


def build():
    cat, packs = load()
    live_fx = vfx.build(cat, missing)
    ngod = sum(1 for p in packs if not p["sprite"])
    nspr = len(packs) - ngod
    intro = (f"I make VFX packs for Godot 4 and sell them on itch.io. {ngod} of them are made entirely in code, "
             "without textures. They're tested on Forward+, Mobile and Compatibility, which also covers Web exports. "
             f"The other {nspr} are pixel-art sprite packs with a Godot project and a Unity package. "
             "Below is what each pack is for and where to get it.")
    desc = (f"Catalog of {len(packs)} VFX packs for Godot 4 by gennai: fire, lightning, weather, ice, guns, "
            "sword trails, ground, light shafts and pixel-art sprites. What each one is for, preset counts, free versions.")
    q = faq(packs)
    e = html.escape

    items = []
    for i, p in enumerate(packs, 1):
        # Plain links: Google's product rich results only support single-product pages
        # (product-snippet docs). Search Console flagged 11 Product items without offers here.
        items.append({"@type": "ListItem", "position": i, "name": p["name"],
                      "url": f"{SHOP}/{p['slug']}", "description": p["use"]})
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": H1,
          "url": BASE, "itemListElement": items}

    rows = ""
    for p in packs:
        free = f'<a href="{e(url(p["lite"]))}">Free version</a>' if p["lite"] else ""
        rows += (f'<tr><td>{e(p["use"])}</td><td><a href="{e(url(p["slug"]))}">{e(p["name"])}</a></td>'
                 f'<td>{e(count_text(p))}</td><td>{free}</td></tr>\n')
    secs = ""
    for p in packs:
        lines = "".join(f"<p>{e(x)}</p>" for x in desc_lines(p))
        if p["lite"]:
            lines += f'<p><a href="{e(url(p["slug"]))}">Get the pack</a> or <a href="{e(url(p["lite"]))}">try the free version</a>.</p>'
        else:
            lines += f'<p><a href="{e(url(p["slug"]))}">Get the pack</a>.</p>'
        secs += f'<section><h3 id="{e(p["slug"])}">{e(p["name"])}</h3>{lines}</section>\n'
    faqh = "".join(f"<h3>{e(a)}</h3><p>{e(b)}</p>\n" for a, b in q)
    def _links(ss):
        a = [f'<a href="{e(u)}">{e(t)}</a>' for t, u in ss]
        return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]
    shaders = ''.join(f'<p>{e(g)}: {_links(ss)}.</p>\n' for g, ss in SHADERS)
    guides = "".join(f'<p><a href="{e(f)}">{e(t)}</a>. {e(d)}</p>\n' for f, t, d in GUIDES)
    tryfx = "".join(f'<p><a href="vfx/{e(x["file"])}.html">{e(x["h1"])}</a>. {e(x["short"])}</p>\n' for x in live_fx)
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-439CSY86RJ"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-439CSY86RJ');</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(H1)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(H1)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE}">
<style>
:root{{--bg:#fff;--fg:#1c1c20;--muted:#5b5b66;--link:#0b5cd5;--line:#d9d9e0;--head:#f2f2f6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#16161a;--fg:#e8e8ee;--muted:#a0a0ad;--link:#7db2ff;--line:#34343c;--head:#22222a}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:60rem;margin:0 auto;padding:24px 16px 48px}}
h1{{font-size:1.9rem;line-height:1.25;margin:0 0 .6em}}
h2{{font-size:1.35rem;margin:2em 0 .5em}}
h3{{font-size:1.05rem;margin:1.4em 0 .3em}}
p{{margin:.4em 0}}
a{{color:var(--link)}}
.t{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;min-width:34rem}}
th,td{{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}}
th{{background:var(--head)}}
footer{{margin-top:2.5em;color:var(--muted)}}
</style>
<script type="application/ld+json">
{json.dumps(ld, indent=1, ensure_ascii=False)}
</script>
</head>
<body>
<main>
<h1>{e(H1)}</h1>
<p>{e(intro)}</p>
<p>Updated {UPDATED}.</p>
<h2>Which pack do I need?</h2>
<div class="t"><table>
<thead><tr><th>You need</th><th>Pack</th><th>Size</th><th>Free version</th></tr></thead>
<tbody>
{rows}</tbody>
</table></div>
<h2>The packs</h2>
{secs}<h2>Free samples on GitHub</h2>
<p>The free versions of thirteen packs are also on GitHub under the MIT license: <a href="https://github.com/kai777123/godot-4-free-vfx">github.com/kai777123/godot-4-free-vfx</a>.</p>
<!-- gs-links -->
<h2 id="shaders">Single shaders on godotshaders.com</h2>
<p>{e(SHADER_INTRO)}</p>
{shaders}<h2>Guides</h2>
{guides}<h2>Try the effects in your browser</h2>
<p>One page per effect, with the code and a demo that runs in the page. <a href="vfx/">All effects</a>.</p>
{tryfx}<h2>FAQ</h2>
{faqh}<h2>Bundles</h2>
<p>Bundles and sales are on the author page: <a href="{SHOP}/{UTM}">{SHOP.replace('https://', '')}</a>.</p>
<footer>
<p>By gennai. <a href="{SHOP}/{UTM}">itch.io author page</a> | <a href="{BLUESKY}">Bluesky @gennaivfx.bsky.social</a></p>
</footer>
</main>
</body>
</html>
"""
    (SITE / "index.html").write_text(page, encoding="utf-8", newline="\n")

    md = [f"# {H1}", "", intro, "", f"Updated {UPDATED}.", "", "## Which pack do I need?", "",
          "| You need | Pack | Size | Free version |", "|---|---|---|---|"]
    for p in packs:
        free = f"[Free version]({url(p['lite'])})" if p["lite"] else ""
        md.append(f"| {p['use']} | [{p['name']}]({url(p['slug'])}) | {count_text(p)} | {free} |")
    md += ["", "## The packs", ""]
    for p in packs:
        md += [f"### {p['name']}", ""] + [x + "  " for x in desc_lines(p)]
        if p["lite"]:
            md.append(f"[Get the pack]({url(p['slug'])}) or [try the free version]({url(p['lite'])}).")
        else:
            md.append(f"[Get the pack]({url(p['slug'])}).")
        md.append("")
    md += ["## Free samples on GitHub", "", "The free versions of thirteen packs are also on GitHub under the MIT license: https://github.com/kai777123/godot-4-free-vfx. Each effect below also has its own repository:", ""]
    md += REPO_LIST + [""]
    md += ["## Single shaders on godotshaders.com", "", SHADER_INTRO, ""] + [f"{g}: " + ", ".join(f"[{t}]({u})" for t, u in ss) + ".  " for g, ss in SHADERS] + [""]
    md += ["## Guides", ""] + [f"[{t}]({BASE}{f}). {d}" for f, t, d in GUIDES] + [""]
    md += ["## Try the effects in your browser", "", f"One page per effect, with the code and a demo that runs in the page: [all effects]({BASE}vfx/)."] + [f"[{x['h1']}]({BASE}vfx/{x['file']}.html). {x['short']}" for x in live_fx] + [""]
    md += ["## FAQ", ""]
    for a, b in q:
        md += [f"### {a}", "", b, ""]
    md += ["## Bundles", "",
           f"Bundles and sales are on the author page: [{SHOP.replace('https://', '')}]({SHOP}/{UTM}).", "",
           f"By gennai. [itch.io author page]({SHOP}/{UTM}) | [Bluesky @gennaivfx.bsky.social]({BLUESKY})", ""]
    (SITE / "README.md").write_text("\n".join(md), encoding="utf-8", newline="\n")

    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n")
    paths = ["index.html"] + [f for f, _, _ in GUIDES] + ["vfx/index.html"] + [f"vfx/{x['file']}.html" for x in live_fx]
    locs = [""] + [f for f, _, _ in GUIDES] + ["vfx/"] + [f"vfx/{x['file']}.html" for x in live_fx]
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{BASE}{l}</loc><lastmod>{lastmod(q)}</lastmod></url>\n" for l, q in zip(locs, paths))
        + "</urlset>\n", encoding="utf-8", newline="\n")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(packs)} packs")
    for m in missing:
        print("MISSING:", m)


if __name__ == "__main__":
    build()
