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
UPDATED = "2026-12-28"
# pack.json can be ahead of what is on sale. These are the figures on the public itch page.
PUBLIC = {"gun": {"presets": 58, "p3d": 48, "p2d": 10}}
# Hand-written section of the catalog, inserted before "The packs".
MEASURED = Path(__file__).with_name("index_measured.inc")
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
           "sRGB and no HDR: measured differences on 4.4.1, 4.7.2 and 4.8 (vertex colours, shadowed lights, glow, stacked particles) and the shader code that makes them match."),
          ("best-godot-4-vfx-packs.html", "Best Godot 4 VFX packs in 2026 (free and paid)",
           "23 packs from 12 authors compared by use: price, 2D or 3D, Godot version, free versions and browser demos. Mine are in the list, said up front.")]
# How-to pages added 2026-12-23 (file, title, one line).
GUIDES_1223 = [
    ('dissolve-shader-godot-4.html',
     'How to make a dissolve shader in Godot 4 (3D and 2D)',
     'A dissolve shader with a glowing burn edge for 3D meshes and 2D sprites, using procedural noise and no textures.'),
    ('energy-shield-force-field-godot-4.html',
     'How to make an energy shield (force field) in Godot 4',
     'A shield with a fresnel rim glow, ripples from each hit point and a bright line where it cuts the ground.'),
    ('fireflies-effect-godot-4.html',
     'How to make fireflies in Godot 4 (blinking particles and floating dust)',
     'Fireflies with GPUParticles3D and a small blink shader, plus a floating dust emitter, with full code.'),
    ('fog-effect-godot-4.html',
     'Fog in Godot 4 and a fake ground fog for Mobile and Web',
     'Which Godot 4 fog works on which renderer, plus shader code for a drifting fake ground fog.'),
    ('footsteps-dust-footprints-godot-4.html',
     'Footstep dust and footprints in Godot 4 with a pooled script',
     'Dust puffs and fading footprints with full code, plus what drew and what did not on each renderer.'),
    ('laser-beam-godot-4.html',
     'How to make a laser beam in Godot 4',
     'A 3D beam with RayCast3D that stops where it hits, with sparks, a light at the tip, flicker and glow.'),
    ('laser-beam-2d-godot-4.html',
     'How to make a 2D pixel-art laser beam in Godot 4',
     'A pixel-art beam with RayCast2D and Line2D that stops at walls, snaps to the pixel grid and flickers in steps.'),
    ('lava-shader-godot-4.html',
     'How to make a lava shader in Godot 4 (flowing surface, emission, cooled crust)',
     'Warped noise plates, emissive molten rock and a cool slider for the crust, with the full shader code.'),
    ('pixel-art-explosion-2d-godot-4.html',
     'How to make a pixel art explosion in Godot 4 (2D, AnimatedSprite2D)',
     'An AnimatedSprite2D explosion with code that draws its own frames, plus project settings for crisp integer scaling.'),
    ('shockwave-heat-distortion-godot-4.html',
     'Shockwave and heat distortion in Godot 4 (with Compatibility renderer numbers)',
     'A screen-space shockwave ring and heat haze shader, with measured differences between Forward+, Mobile and Compatibility.'),
    ('smoke-effect-godot-4.html',
     'How to make a smoke effect in Godot 4 (column, explosion smoke, soft particles)',
     'A rising column, smoke after an explosion and soft particles that fade against geometry, with full shader and script.'),
    ('snow-effect-godot-4.html',
     'How to make a snow effect in Godot 4 (falling snow and snow on surfaces)',
     'Falling snow that follows the camera, plus a shader that settles snow on upward faces, with full code.'),
    ('trail3d-godot-4-8.html', 'Trail3D in Godot 4.8: a sword trail on Forward+, Mobile and Compatibility', 'A sword trail script for the new node, the alignment setting, colours on each renderer and the SDR limit.'),
    ('outline-highlight-3d-object-godot-4.html', 'Outline or highlight a 3D object in Godot 4: five ways compared', 'Inverted hull, stencil, rim glow, a depth pass and Sprite3D, with code, the gaps each one leaves at box corners and a hover script.'),
    ('particles-gaps-fast-moving-godot-4.html', 'Godot 4 particles leave gaps when moving fast: how to fill them', 'Why a fast emitter leaves holes between puffs, with measured gap sizes and code for four ways to fill them.'),
]
# Troubleshooting and measurement pages.
FIXES_1223 = [
    ('glow-bloom-not-working-godot-4.html',
     'Godot 4 glow or bloom not working: what I tested on 3 renderers and 2 versions',
     'Why WorldEnvironment glow shows nothing: emission energy, the HDR threshold, use_hdr_2d for 2D and renderer differences.'),
    ('gpu-vs-cpu-particles-godot-4.html',
     'GPUParticles vs CPUParticles in Godot 4: measured on 3 renderers',
     'Frame times at 1,000, 10,000 and 100,000 particles on three renderers, plus a table for choosing between them.'),
    ('particles-stutter-first-time-godot-4.html',
     'Godot 4 particles stutter the first time they play: measured, and how to warm them up',
     'First-play frame spikes from GPUParticles3D, measured against the second play, plus a cover screen that removed them.'),
]
# Free browser tools (site/tool/).
TOOLS = [
    ('tool/fire-gradient-to-godot.html',
     'Fire gradient to Godot 4',
     'Pick a fire or explosion color ramp, preview it on a particle flame and copy a .tres or GDScript lines.'),
    ('tool/godot-3-to-4-shader-converter.html',
     'Godot 3 to Godot 4 shader converter',
     'Paste a Godot 3 shader to get Godot 4 syntax, with every changed line listed.'),
    ('tool/godot-dissolve-shader-generator.html',
     'Godot 4 dissolve shader generator',
     'Generate a dissolve shader for 3D or 2D with a live preview of edge glow, noise size and direction.'),
    ('tool/godot-noise-texture-designer.html',
     'Godot 4 noise texture designer',
     "Set up FastNoiseLite noise, preview it (close to Godot's, not identical) and download a NoiseTexture2D .tres."),
    ('tool/godot-particle-preset-builder.html',
     'Godot 4 particle preset builder',
     'Set amount, lifetime, spread, gravity, speed and a size curve, then download a ParticleProcessMaterial .tres.'),
    ('tool/godot-shader-error-lookup.html',
     'Godot 4 shader error lookup',
     'Paste a Godot 4 shader compile error and get the cause, a fix and working code.'),
    ('tool/godot-vfx-performance-budget.html',
     'Godot VFX Performance Budget Calculator',
     'Estimate the frame time of particles, emitters and see-through layers from measured numbers, and see what to cut first.'),
    ('tool/hit-stop-hit-flash-timing.html',
     'Hit-Stop and Hit-Flash Timing for Godot 4',
     'Set the freeze length, slow-down and flash color of a hit, preview it, then copy the GDScript and shader.'),
    ('tool/pixel-art-explosion-palette.html',
     'Pixel art explosion palette maker',
     'Build a 4 to 8 color palette for explosions and smoke, then export a PNG, Gradient .tres or shader array.'),
    ('tool/screen-shake-tuner.html',
     'Screen Shake Tuner for Godot 4',
     'Tune screen shake in the browser, then copy a GDScript for Camera2D or Camera3D, no addon needed.'),
]
# Pages added 2026-12-15 (and the 4.8 decals page).
HOWTO_1215 = [
    ('gun-muzzle-flash-bullet-hole-godot-4.html', 'How to make a muzzle flash and bullet holes in Godot 4', 'A flash, tracer, dust and sparks and a bullet hole that stays on the wall: one script and three small shaders.'),
    ('ground-crack-dust-godot-4.html', 'How to make a dust cloud and a ground crack in Godot 4', 'A ground slam with one script and one shader: a ring of dust, growing cracks and flying rubble.'),
    ('god-rays-light-shafts-godot-4.html', 'How to make god rays and light shafts in Godot 4', 'A light shaft from a cylinder and two small shaders: soft edges, a pool of light and drifting dust.'),
    ('water-splash-ripple-godot-4.html', 'How to make a water splash and ripples in Godot 4', 'One script and one shader: expanding rings, a crown of drops and loose drops.'),
    ('magic-circle-spell-bolt-godot-4.html', 'How to make a magic circle and a spell bolt in Godot 4', 'A circle that draws itself and a spell bolt with a trail, from one script and one shader.'),
]
DECALS = [
    ('decals-compatibility-web-godot-4.html', 'Decals on Compatibility and Web in Godot 4.8: the limits and a bullet hole script', 'What happens past 8 decals on a mesh or 64 in a view, and how to get around it.'),
]
FIXES_1215 = [
    ('particles-not-showing-web-export-godot-4.html', 'Particles or shaders missing in a Godot 4 Web export', 'Why a Web build looks wrong: the Compatibility renderer, unsupported particle features and texture compression.'),
    ('transparent-vfx-sorting-godot-4.html', 'Transparent VFX drawn in the wrong order in Godot 4', 'render_priority, sorting_offset, depth draw mode and transparency modes, tested.'),
    ('shader-works-in-editor-not-export-godot-4.html', 'A shader works in the Godot 4 editor but disappears after export', 'Export mode, include and exclude filters and file name case.'),
    ('godot-4-4-to-4-7-shader-errors.html', "Godot 4.4 to 4.7 gdshader errors: what changed and what didn't", 'Shader code that compiles on 4.7 but fails on 4.4.'),
]
MORE_PAGES = [
    ('unity-to-godot-4-vfx.html', 'Unity to Godot 4 VFX map', 'Where each Unity VFX feature lives in Godot 4, with short GDScript and gdshader examples.'),
    ('free-godot-4-vfx.html', 'Free Godot 4 VFX: 23 free pages by effect type', 'An index of free Godot 4 VFX pages by effect type, each linking to its itch.io page.'),
]
GUIDES = GUIDES[:7] + HOWTO_1215 + GUIDES_1223 + DECALS + GUIDES[7:]
FIXES_1223 = FIXES_1215 + FIXES_1223 + MORE_PAGES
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
        pj = ROOT / vfx.PACK_DIR.get(k, k) / "pack.json"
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
            p.update(PUBLIC.get(k, {}))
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


def split_text(p):
    """The small line under the count: how the presets split, or what the sprites ship with."""
    if p["sprite"]:
        eng = ["a Godot project"] * bool(p.get("godot_min")) + ["a Unity package"] * bool(p.get("unity"))
        return "sprite sheets" + (", " + ", ".join(eng) if eng else "")
    return f"{p['p3d']} in 3D, {p['p2d']} in 2D"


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


PAGE_CSS = re.compile(r"^(\.demo|\.cta|ul\.list|\.facts|\.links)")


def apply_design(rel):
    """Swap a generated page's inline <style> for site.css and add the shared top and bottom bars.
    Rules that only that kind of page needs (demo box, buttons, lists) stay inline."""
    f = SITE / rel
    h = f.read_text(encoding="utf-8")
    keep = []
    for blk in re.findall(r"<style>(.*?)</style>", h, flags=re.S):
        depth, cur = 0, ""
        for ch in blk:
            cur += ch
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    if PAGE_CSS.match(cur.strip()):
                        keep.append(cur.strip())
                    cur = ""
    up = "../" if "/" in rel else ""
    root = up or "./"
    h = re.sub(r"<style>.*?</style>\s*", "", h, flags=re.S)
    h = h.replace("</head>", f'<link rel="stylesheet" href="{up}site.css">\n</head>', 1)
    head = (f'<header class="site-head"><div class="in"><a class="brand" href="{root}">gennai<b>/</b>vfx-notes</a>'
            f'<nav><a href="{root}#guides">Guides</a><a href="{root}#fixes">Fixes</a>'
            f'<a href="{root}free-godot-4-vfx.html">Free</a><a href="{SHOP}/">Packs</a></nav></div></header>')
    foot = (f'<footer class="site-foot"><div class="in"><span>Godot 4 VFX notes by <a href="{up}about.html">gennai</a></span>'
            f'<a href="{root}">All pages</a><a href="{SHOP}/">itch.io</a>'
            f'<a href="https://github.com/kai777123/godot-4-free-vfx">Free on GitHub</a></div></footer>')
    h = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + head, h, count=1)
    h = h.replace("</body>", foot + "\n</body>", 1)
    if keep:
        pre = ""
        if any(x.startswith((".demo", ".cta")) for x in keep):
            pre = (":root{--btn:#0b5cd5;--btnfg:#fff;--head:var(--panel)}"
                   "@media (prefers-color-scheme:dark){:root{--btn:#3d7fe0}}\n")
        h = h.replace("</head>", "<style>/*page-specific*/\n" + pre + "\n".join(keep) + "\n</style>\n</head>", 1)
    f.write_text(h, encoding="utf-8", newline="\n")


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
            "sword trails and more. Uses, preset counts and free versions.")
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
        rows += (f'<tr id="{e(p["slug"])}"><td>{e(p["use"])}</td><td><a href="{e(url(p["slug"]))}">{e(p["name"])}</a></td>'
                 f'<td>{e(count_text(p))}<br><small>{e(split_text(p))}</small></td><td>{free}</td></tr>\n')
    faqh = "".join(f"<h3>{e(a)}</h3><p>{e(b)}</p>\n" for a, b in q)
    def _links(ss):
        a = [f'<a href="{e(u)}">{e(t)}</a>' for t, u in ss]
        return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]
    shaders = ''.join(f'<p>{e(g)}: {_links(ss)}.</p>\n' for g, ss in SHADERS)
    guides = "".join(f'<p><a href="{e(f)}">{e(t)}</a>. {e(d)}</p>\n' for f, t, d in GUIDES)
    fixes = "".join(f'<p{" id=\"fixes\"" if i == 0 else ""}><a href="{e(f)}">{e(t)}</a>. {e(d)}</p>\n' for i, (f, t, d) in enumerate(FIXES_1223))
    tools = "".join(f'<p><a href="{e(f)}">{e(t)}</a>. {e(d)}</p>\n' for f, t, d in TOOLS)
    tryfx = "".join(f'<p><a href="vfx/{e(x["file"])}.html">{e(x["h1"])}</a>. {e(x["short"])}</p>\n' for x in live_fx)
    measured = MEASURED.read_text(encoding="utf-8")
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
{measured}<h2>Free samples on GitHub</h2>
<p>The free versions of thirteen packs are also on GitHub under the MIT license: <a href="https://github.com/kai777123/godot-4-free-vfx">github.com/kai777123/godot-4-free-vfx</a>.</p>
<!-- gs-links -->
<h2 id="shaders">Single shaders on godotshaders.com</h2>
<p>{e(SHADER_INTRO)}</p>
{shaders}<h2 id="guides">Guides</h2>
{guides}{fixes}<h2 id="tools">Free browser tools</h2>
{tools}<h2>Try the effects in your browser</h2>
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
    md += ["## Guides", ""] + [f"[{t}]({BASE}{f}). {d}" for f, t, d in GUIDES + FIXES_1223] + [""]
    md += ["## Free browser tools", ""] + [f"[{t}]({BASE}{f}). {d}" for f, t, d in TOOLS] + [""]
    md += ["## Try the effects in your browser", "", f"One page per effect, with the code and a demo that runs in the page: [all effects]({BASE}vfx/)."] + [f"[{x['h1']}]({BASE}vfx/{x['file']}.html). {x['short']}" for x in live_fx] + [""]
    md += ["## FAQ", ""]
    for a, b in q:
        md += [f"### {a}", "", b, ""]
    md += ["## Bundles", "",
           f"Bundles and sales are on the author page: [{SHOP.replace('https://', '')}]({SHOP}/{UTM}).", "",
           f"By gennai. [itch.io author page]({SHOP}/{UTM}) | [Bluesky @gennaivfx.bsky.social]({BLUESKY})", ""]
    (SITE / "README.md").write_text("\n".join(md), encoding="utf-8", newline="\n")

    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n")
    for rel in ["index.html", "vfx/index.html"] + [f"vfx/{x['file']}.html" for x in live_fx]:
        apply_design(rel)
    paths = ["index.html", "about.html"] + [f for f, _, _ in GUIDES + FIXES_1223 + TOOLS] + ["vfx/index.html"] + [f"vfx/{x['file']}.html" for x in live_fx]
    locs = ["", "about.html"] + [f for f, _, _ in GUIDES + FIXES_1223 + TOOLS] + ["vfx/"] + [f"vfx/{x['file']}.html" for x in live_fx]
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
