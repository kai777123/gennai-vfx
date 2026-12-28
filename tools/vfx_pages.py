"""Effect pages (site/vfx/*.html) and their list page (site/vfx/index.html).

Loaded by build_site.py. One static page per effect: an English title, a 100-150 word answer,
one GIF, the real call (1-5 lines from the pack's README / addon code), a button that loads the
pack's browser demo into an iframe only when pressed, and one link to the paid pack on itch.
Facts (preset counts, Godot versions, renderers) come from pack.json; nothing is guessed.
"""
import gzip, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
BASE = "https://kai777123.github.io/gennai-vfx/"
SHOP = "https://gennai.itch.io"
BUNDLE = "godot-4-vfx-complete-collection"
DATE = "2026-11-16"
MODIFIED = "2026-12-28"
PACK_DIR = {"dissolve": "gemini/dissolve", "cyberflux": "gemini/cyberflux"}          # packs whose folder is not <key>
e = html.escape

# slot = which scene of the pack's showcase the demo opens on (None = its first scene, with the
# demo's own loading screen). "scene" is what the visitor sees there.
# "to" = the effect now lives inside that article; the old address only forwards there.
# Each effect page carries its own wording on purpose: shared boilerplate made the pages read alike.
EFFECTS = [
    dict(file="burn-any-mesh-godot-4", key="set_a_1004", brand="PYROLUX", demo="pyrolux", slot=10, nscenes=18,
         scene="Set anything on fire", gif="pyrolux_burning_objects.gif",
         alt="PyroluxBurn3D spreading fire over crates and barrels in Godot 4, charring the surface",
         cap="From the pack's demo: fire spreads over a crate, a barrel and a figure, and the small crate burns away.",
         h1="Burn any mesh in Godot 4", short="Set a crate, barrel or character on fire from the point it was hit.",
         desc="Set a mesh on fire from the hit point with one PyroluxBurn3D node. The three lines I ran, with renderer captures and a demo.",
         lead="Setting a crate on fire in Godot 4 does not require placing an emitter on top of it by hand. PYROLUX has a PyroluxBurn3D node that you put under a MeshInstance3D. You call ignite() with the point that was hit, flames start there and crawl across the surface, and burned_out fires once it is over. This page is for trying that single node and reading the calls I ran myself. If you would sooner make a fire of your own from particles and a shader, the tutorial linked under this paragraph builds one from zero. PYROLUX carries {presets} fire, explosion, smoke and lava presets, {p3d} for 3D and {p2d} for 2D, with no texture files to import.",
         howto=('../fire-effect-godot-4.html', "Build it yourself instead: how to make a fire effect in Godot 4"),
         meta="Updated 2026-12-28. I ran these lines on Godot 4.8 in all three renderers and on 4.4.1 in Compatibility, on an RTX 4060 Ti.",
         code_h="The three lines",
         code=['$Crate/PyroluxBurn3D.ignite(hit.position)          # fire spreads over the mesh from the hit point',
               '$Crate/PyroluxBurn3D.burned_out.connect(_on_crate_burned)',
               'Pyrolux.wind = Vector3(2, 0, 0)                    # flames, smoke and embers lean with it'],
         code_note="The node burns its parent mesh unless you set its target property. burn_duration is 7 seconds by default. burn_away is off by default, so in my test the box stayed standing and charred. Pyrolux.wind is global, so one line leans every flame and smoke column together.",
         img="vfx_burn_three_renderers.jpg", img_w=1198, img_h=520, img_h2="My test box in each renderer",
         img_alt="A burning box in Forward+, Mobile and Compatibility, with the charred box underneath",
         img_cap="Top row while burning, bottom row after burned_out. Godot 4.8.",
         diff="The test was a 1.2 m box on a flat floor, ignited on one side. With the default duration, burned_out arrived about 14 seconds later in all four runs. Compatibility drew the flames a deeper red, and the scorched box ended close to black there, while Forward+ and Mobile left it brown. The smoke looked much the same.",
         demo_h="Light it in the page", btn="Start the fire demo",
         demo_note="About {mb} MB downloads on the first click. The demo {where}; arrow keys step through the rest. Give the first start a few seconds, longer on an older computer. Web builds always draw with Compatibility, the right-hand column above.",
         pack_h="Also in PYROLUX",
         pack="Campfires, torches, fire walls, a flamethrower, a meteor strike, explosions, smoke, sparks and lava come with it, plus a side-view 2D set and a pixel-art mode. It needs Godot 4.4 or later.",
         nxt='Other things to run: <a href="lightning-bolt-godot-4.html">a bolt between two points</a> and <a href="status-effects-godot-4.html">burn or shock on a body</a>.',
         bundle='PYROLUX is also part of <a href="{url}">the complete collection</a> of my Godot 4 packs.'),
    dict(file="blow-up-anything-godot-4", key="blast", brand="BLASTLUX", to="explosion-effect-godot-4.html",
         h1="Blow up anything in Godot 4"),
    dict(file="lightning-bolt-godot-4", key="volt", brand="ARCFLUX", demo="arcflux", slot=None, nscenes=None,
         scene="Lightning Bolt", gif="arcflux_bolt.gif",
         alt="A branching lightning bolt striking between two points in Godot 4 with a flash",
         cap="Three bolt presets in blue, purple and gold. Every strike has a new shape.",
         h1="Strike lightning between any two points in Godot 4", short="Draw a branching bolt, a chain or a laser from code.",
         desc="Strike a branching bolt between two points with ArcfluxBolt3D. Tested calls, a fix for leftover nodes, renderer captures and a demo.",
         lead="ARCFLUX draws a bolt between any two positions you hand it. Create an ArcfluxBolt3D, add it to the tree and call strike(from, to): a jagged arc flashes, fades and takes a different path next time. A continuous beam works through set_active(), so a held fire button turns into a single line. My longer tutorial shows how to make an arc yourself with a mesh and a shader, which suits you if one look is all you need. The pack is the quicker route when you also want chain hits, sky strikes, tesla coils, an EMP ring and auras that crawl over a mesh. It holds {presets} presets, {p3d} of them 3D and {p2d} 2D, in six colour palettes.",
         howto=('../lightning-effect-godot-4.html', "Write your own arc: how to make a lightning effect in Godot 4"),
         meta="Updated 2026-12-28. Checked by running the snippet below: Godot 4.8 (Forward+, Mobile, Compatibility) and 4.4.1 (Compatibility), RTX 4060 Ti.",
         code_h="Bolt and laser calls",
         code=['var bolt := ArcfluxBolt3D.new()',
               'bolt.free_on_finish = true                           # remove the node once the strike fades',
               'add_child(bolt)',
               'bolt.strike($Hand.global_position, $Enemy.global_position)',
               '$Laser.set_active(Input.is_action_pressed("fire"))     # $Laser is an ArcfluxLaser3D'],
         code_note="A bolt plays once, because one_shot is on by default, but the node stays in the tree unless free_on_finish is true. With that line it freed itself about 0.8 seconds after the strike in my run. A WorldEnvironment with glow helps bolts, though each one draws its own soft halo and reads fine without it.",
         img="vfx_lightning_three_renderers.jpg", img_w=1198, img_h=229, img_h2="One strike, three renderers",
         img_alt="A lightning bolt and a laser beam in Forward+, Mobile and Compatibility",
         img_cap="Captured just after the strike, Godot 4.8.",
         diff="I struck from a small box to a tall one, with a laser running underneath. The jagged path is random on every call, so ignore its shape when comparing. Forward+ gave the widest white bloom in this capture, Mobile the tightest, and Compatibility a bluer halo. The beam looked about the same in all three, with a slightly whiter core under Compatibility.",
         demo_h="Press it and watch", btn="Load the lightning demo",
         demo_note="The first press fetches roughly {mb} MB. Playback {where}; its on-screen buttons reach the chains and coils. Browser builds run on Compatibility.",
         pack_h="Sizing and requirements",
         pack="Scaling an effect node scales its geometry, glow, sparks and light together. Godot 4.4 is the minimum, and everything is generated at runtime, so there is no sprite sheet to manage.",
         nxt='Related pages you can run: <a href="sword-trail-and-slash-godot-4.html">blade trails and hit sparks</a> and <a href="rain-and-weather-godot-4.html">storm weather</a>.',
         bundle='The same bolts ship inside <a href="{url}">the complete collection</a>.'),
    dict(file="freeze-and-shatter-godot-4", key="ice", brand="GLACILUX", to="ice-effect-godot-4.html",
         h1="Freeze and shatter any mesh in Godot 4"),
    dict(file="rain-and-weather-godot-4", key="weather", brand="NIMBLUX", demo="nimblux", slot=None, nscenes=None,
         scene="Rain", gif="nimblux_rain.gif",
         alt="Rain falling in a Godot 4 scene, with ripples and splash crowns on the ground",
         cap="The pack's rain: ripples and splash crowns where drops land.",
         h1="Add rain, snow and storms to a Godot 4 scene", short="Rain that follows the camera, and weather you can blend from code.",
         desc="Fade rain in and blend into a blizzard with NIMBLUX nodes. Note the amount = 0 step. Tested calls, renderer captures and a demo.",
         lead="Weather that stays fixed in the world while your camera moves takes one NIMBLUX node. NimbluxRain3D handles drops, ripples and splash crowns, and NimbluxWeather3D blends a whole sky from one profile into another over however many seconds you choose. One detail matters: a new rain node already has amount at 1, so ramping to 1 shows no change. Set it to 0 first, as below, and the shower builds from nothing. If you want to write your own drops with GPUParticles3D, the rain tutorial covers that, while this page only drives the pack. It offers {presets} weather presets ({p3d} in 3D, {p2d} in 2D), covering snow, fog, wind and sandstorms too.",
         howto=('../rain-effect-godot-4.html', "Particles of your own: how to make rain in Godot 4"),
         meta="Updated 2026-12-28. Both calls were run in Godot 4.8 under three renderers, plus 4.4.1 under Compatibility (RTX 4060 Ti).",
         code_h="Fade in a shower, then change the sky",
         code=['var rain := NimbluxRain3D.new()',
               'rain.amount = 0.0                                  # it starts at 1.0, so lower it first',
               'add_child(rain)',
               'rain.set_amount_smooth(1.0, 5.0)                   # build up to full rain over 5 seconds',
               '$Weather.transition_to(load("res://addons/nimblux_fx/profiles/blizzard.tres"), 20.0)   # $Weather is a NimbluxWeather3D'],
         code_note="The folder addons/nimblux_fx/profiles holds fourteen weather profiles, such as drizzle, thunderstorm, blizzard and sandstorm, and transition_to() takes any of them. It emits transition_finished when the blend ends.",
         img="vfx_rain_weather_three_renderers.jpg", img_w=1198, img_h=480, img_h2="Rain and the blizzard blend side by side",
         img_alt="Rain and a half-finished blizzard transition in Forward+, Mobile and Compatibility",
         img_cap="Upper row is rain at full amount, lower row the blizzard blend about halfway.",
         diff="The amount read 0 right after add_child, about 0.5 midway and 1.0 at the end of the ramp, identical in all four runs, and the 20 second blend finished on time everywhere. Under Compatibility the streaks and ripples were a little fainter, and a thin line showed along the horizon partway through the blizzard change. Forward+ drew a few larger soft flakes near the camera that Compatibility did not.",
         demo_h="Stand in the rain", btn="Run the weather demo",
         demo_note="Expect a download of about {mb} MB. The scene player {where}, and arrows cycle onward to the other skies. On slow machines the first launch takes longer.",
         pack_h="What else falls from the sky",
         pack="Roofs and tunnels can shelter what is under them, and the set includes fog banks, ground fog, leaves and petals on the wind, cloud shadows and drops on a camera lens. Nothing in it relies on a texture, and it asks for Godot 4.4 or later.",
         nxt='You can also try <a href="lightning-bolt-godot-4.html">ARCFLUX strikes for a storm</a> or <a href="burn-any-mesh-godot-4.html">setting props alight</a>.',
         bundle='NIMBLUX comes bundled in <a href="{url}">the complete collection</a> as well.'),
    dict(file="sword-trail-and-slash-godot-4", key="set_b_1004", brand="EDGEFLUX", demo="edgeflux", slot=None, nscenes=None,
         scene="Weapon Trails", gif="edgeflux_weapon_trails.gif",
         alt="Sword trails in five looks following a swinging blade in Godot 4",
         cap="A trail that follows the blade, in five looks, and stays smooth on fast swings.",
         h1="Add sword trails and slashes to any weapon in Godot 4", short="A trail that follows the blade, slash arcs and hit sparks.",
         desc="Trail, slash arc and hit spark for a Godot 4 weapon using EDGEFLUX nodes. Settings I ran, a renderer comparison and a demo.",
         lead="EDGEFLUX adds the streak behind a swinging blade, the arc of a slash and the spark where it lands. The weapon trail follows two points on your sword, one near the guard and one at the tip, and begins emitting on its own once the blade moves faster than the speed you give it. slash() and hit() are separate one-off calls that you trigger from an attack animation. Building one ribbon by hand is a good exercise, and my sword trail tutorial walks through it with ImmediateMesh. Stay here if you would rather use finished nodes: {presets} presets, {p3d} for 3D and {p2d} for 2D, among them five different trail looks.",
         howto=('../sword-trail-godot-4.html', "Do it by hand: how to make a sword trail and slash effect in Godot 4"),
         meta="Updated 2026-12-28. I swung a test blade with these settings on Godot 4.8 and 4.4.1 (an RTX 4060 Ti).",
         code_h="Settings for a blade",
         code=['$Sword/WeaponTrail.base_offset = Vector3(0, 0.2, 0)',
               '$Sword/WeaponTrail.tip_offset = Vector3(0, 1.1, 0)',
               '$Sword/WeaponTrail.auto_emit_speed = 4.0            # draws by itself while you swing',
               '$Slash.slash()                                      # slash(true) sweeps the other way',
               '$Hit.hit(point, normal)                             # spark and flash where the blade lands'],
         code_note="WeaponTrail is an EdgefluxWeaponTrail3D parented to the sword, so both offsets are measured from it and move with your model. $Slash and $Hit are EdgefluxSlash3D and EdgefluxHit3D. hit() takes the contact point and the surface normal.",
         img="vfx_sword_three_renderers.jpg", img_w=1198, img_h=229, img_h2="Swing, slash and hit in one frame",
         img_alt="A sword trail, slash arc and hit spark in Forward+, Mobile and Compatibility",
         img_cap="Mid-swing, with the slash and hit fired together. Godot 4.8.",
         diff="The blade moved at about 7 m/s during the swing, past the 4.0 gate, and stayed near zero at rest, so the trail came and went on its own. I could not see a difference between Forward+, Mobile and Compatibility in the trail, the arc or the spark.",
         demo_h="Swing it", btn="Open the trail demo",
         demo_note="Clicking brings in around {mb} MB. It {where}, and the remaining scenes are an arrow press away. A desktop browser handles it best.",
         pack_h="Beyond the ribbon",
         pack="Four hit styles, parry and clash flashes, shields and a cel-shaded option are in there as well. Every shape comes from code, and the minimum engine version is 4.4.",
         nxt='Combine it with <a href="lightning-bolt-godot-4.html">electric strikes</a> or <a href="status-effects-godot-4.html">afflictions on the target</a>.',
         bundle='Sword effects from this pack are included in <a href="{url}">the complete collection</a>.'),
    dict(file="dissolve-to-ash-godot-4", key="dissolve", brand="CINELUX", to="dissolve-shader-godot-4.html",
         h1="Dissolve any mesh to ash or stone in Godot 4"),
    dict(file="status-effects-godot-4", key="status", brand="NOXALUX", demo="noxalux", slot=1, nscenes=11,
         date="2026-12-28", tested=["4.4.1", "4.7.2", "4.8"],   # as on the itch page
         free="A free version with the shock aura and the shock hit burst is on the same itch.io page, under Download demo at the bottom.",
         scene="Five attributes", gif="noxalux_five_attributes.gif",
         alt="Burn, freeze, shock, poison and petrify each on its own figure in Godot 4",
         cap="Burn, Freeze, Shock, Poison and Petrify, each on its own target, named at its feet.",
         h1="Put burn, freeze, shock, poison and petrify on any mesh in Godot 4", short="Status effects that crawl over a mesh from the hit and stay on it as it moves.",
         desc="Apply, stack and cleanse status effects on a mesh with NOXALUX. Corrected calls, renderer captures and an in-page demo.",
         lead="NOXALUX puts burn, freeze, shock, poison or petrify onto a mesh so it creeps outward from the point of impact and rides along as the character moves. Noxalux.afflict() is the short form, and it hands back the status nodes it used. Keep one of those and you can stack another kind on top or cleanse it later. Use that returned node, because a second one made by hand would not clear the first burn. Stacks go up to three, and a freeze landing on a fire turns into steam and puts it out. This is a ready-made system to try instead of a tutorial to copy: {presets} presets, {p3d} in 3D and {p2d} in 2D, for Godot 4.4 or later.",
         howto=('../hit-flash-godot-4.html', "Only need damage feedback? How to make a hit flash in Godot 4"),
         meta="Updated 2026-12-28. Run on a capsule in Godot 4.8 with each renderer, and in 4.4.1 Compatibility, using an RTX 4060 Ti.",
         code_h="Afflict, stack, cleanse",
         code=['var status: NoxaluxStatus3D = Noxalux.afflict($Enemy, Noxalux.Kind.BURN, hit_point, 4.0)[0]',
               'status.apply(Noxalux.Kind.SHOCK, hit_point, 5.0, 2)           # crawls out from the hit; 2 = a second stack',
               'status.cleanse(Noxalux.Kind.ALL)                              # later, or one kind, or let it expire'],
         code_note="The array from afflict() has one entry per mesh found under $Enemy. The ticked signal reports the kind and stack count about once a second, and the health you take off is up to you.",
         img="vfx_status_three_renderers.jpg", img_w=1198, img_h=668, img_h2="Two statuses, then the cure",
         img_alt="A capsule with burn and shock in Forward+, Mobile and Compatibility, and the marks left after cleanse",
         img_cap="Above: burn and shock together. Below: what remains after cleanse().",
         diff="I hit a capsule with burn and then two stacks of shock, and cleansed after about three seconds. Shock cleared within a second, while the burn left soot behind for about six more in all four runs. Under Compatibility that crust was darker, with thinner deep-red cracks where Forward+ and Mobile showed orange cracks and grey patches. The crack pattern itself differs from run to run.",
         demo_h="See all five", btn="Load the status demo",
         demo_note="Around {mb} MB the first time. The player {where}, five targets side by side, and keys or buttons move on.",
         pack_h="Two palettes and a 2D set",
         pack="Each kind comes in two colour schemes. Bolts can carry a status to a target, arcs jump between bodies and burning patches sit on the floor. No image files are involved.",
         nxt='Pair it with <a href="burn-any-mesh-godot-4.html">fire that spreads over a prop</a> or <a href="sword-trail-and-slash-godot-4.html">a weapon that lands the hit</a>.',
         bundle='It is one of the packs in <a href="{url}">the complete collection</a>.'),
]
CSS = """:root{--bg:#fff;--fg:#1c1c20;--muted:#5b5b66;--link:#0b5cd5;--line:#d9d9e0;--head:#f2f2f6;--code:#f5f5f8;--btn:#0b5cd5;--btnfg:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#16161a;--fg:#e8e8ee;--muted:#a0a0ad;--link:#7db2ff;--line:#34343c;--head:#22222a;--code:#1f1f26;--btn:#3d7fe0;--btnfg:#fff}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:46rem;margin:0 auto;padding:24px 16px 48px}
h1{font-size:1.9rem;line-height:1.25;margin:0 0 .4em}
h2{font-size:1.35rem;margin:2em 0 .5em}
p{margin:.6em 0}
a{color:var(--link)}
img{max-width:100%;height:auto;display:block;border-radius:6px}
figure{margin:1.2em 0}
figcaption{color:var(--muted);font-size:.9rem;margin-top:.4em}
pre{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:12px 14px;overflow-x:auto;font-size:.88rem;line-height:1.45}
code{font-family:ui-monospace,Consolas,"SF Mono",monospace}
p code{background:var(--code);padding:1px 4px;border-radius:3px;font-size:.9em}
.t{overflow-x:auto}
table{border-collapse:collapse;width:100%}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}
th{background:var(--head)}
.meta{color:var(--muted);font-size:.9rem;margin:0 0 1.5em}
.demo{position:relative;width:100%;aspect-ratio:16/9;background:#101014;border-radius:8px;overflow:hidden;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:.6rem;padding:12px;text-align:center}
.demo iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.demo:has(button){aspect-ratio:auto;min-height:14rem}
.demo button{font:600 1.05rem system-ui,sans-serif;background:var(--btn);color:var(--btnfg);border:0;border-radius:8px;padding:.8rem 1.4rem;cursor:pointer}
.demo button:focus-visible{outline:3px solid #fff;outline-offset:2px}
.demo .note{color:#b8b8c4;font-size:.85rem;margin:0;max-width:30rem}
.cta{border:1px solid var(--line);border-radius:8px;padding:14px 16px;background:var(--head);margin:1.2em 0}
.cta p{margin:.3em 0}
ul.list{padding-left:1.2rem}
ul.list li{margin:.5em 0}
footer{margin-top:2.5em;color:var(--muted);border-top:1px solid var(--line);padding-top:1em}"""
GA = ('<script async src="https://www.googletagmanager.com/gtag/js?id=G-439CSY86RJ"></script>\n'
      "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-439CSY86RJ');</script>")


def utm(slug, campaign):
    return f"{SHOP}/{slug}?utm_source=github_pages&utm_medium=vfx&utm_campaign={campaign}"


def gz_mb(path, cache={}):
    """gzip size (level 6, like a CDN) of a file, in MB."""
    if path not in cache:
        cache[path] = len(gzip.compress(Path(path).read_bytes(), 6)) / 1e6
    return cache[path]


def pack_info(key, catalog):
    c = next(x for x in catalog["catalog"] if x["key"] == key)
    pj = ROOT / PACK_DIR.get(key, key) / "pack.json"
    d = json.loads(pj.read_text(encoding="utf-8"))
    cn = d.get("counts", {})
    g = d.get("godot", {})
    return dict(c=c, presets=cn.get("presets"), p3d=cn.get("presets_3d"), p2d=cn.get("presets_2d"),
                tested=g.get("versions", []), renderers=g.get("renderers", []))


def words(s):
    return len(re.findall(r"[A-Za-z0-9_$.()'\"-]+", s))


def redirect_page(ef):
    """The old address of a page that was folded into an article (GitHub Pages has no 301)."""
    to, url = f"../{ef['to']}", f"{BASE}{ef['to']}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0; url={to}">
<title>{e(ef['h1'])}</title>
<link rel="canonical" href="{url}">
</head>
<body>
<p><a href="{to}">{e(ef['h1'])} now lives in this article</a>.</p>
</body>
</html>
"""


def build(catalog, missing, live_only_nav=True):
    out = SITE / "vfx"
    out.mkdir(exist_ok=True)
    pages = []
    for ef in EFFECTS:
        info = pack_info(ef["key"], catalog)
        ef["info"] = info
        ef["live"] = bool(info["c"].get("live"))
        ef["url"] = f"{BASE}vfx/{ef['file']}.html"
    for ef in EFFECTS:
        if ef.get("to"):
            (out / f"{ef['file']}.html").write_text(redirect_page(ef), encoding="utf-8", newline="\n")
            continue
        info = ef["info"]
        c = info["c"]
        lead = ef["lead"].format(presets=info["presets"], p3d=info["p3d"], p2d=info["p2d"])
        n = words(lead)
        if not 100 <= n <= 150:
            missing.append(f"vfx {ef['file']}: lead is {n} words (want 100-150)")
        ef["lead_text"] = lead
        name = c["name"]
        itch = utm(c["slug"], ef["file"])
        engine = "c"                                                    # every demo shares demo/_engine/c (prep_demos.py)
        demo_dir = SITE / "demo" / ef["demo"]
        # what the browser fetches on the first visit, gzipped (checked against the requests in headless Chrome)
        got = [SITE / "demo" / "_engine" / engine / n for n in ("index.wasm", "index.js")]
        got += [demo_dir / n for n in ("index.html", "index.pck", "index.png", "prelink.js", "preview.jpg", "preview.mp4")]
        total_mb = max(1, round(sum(gz_mb(f) for f in got if f.exists())))
        q = f"?slot={ef['slot']}" if ef["slot"] is not None else ""
        demo_url = f"../demo/{ef['demo']}/index.html{q}"
        if ef["slot"] is not None:
            where = f"opens on scene {ef['slot'] + 1} of {ef['nscenes']}, “{ef['scene']}”"
        else:
            where = f"opens on its first scene, “{ef['scene']}”"
        tv = ef.get("tested") or info["tested"]
        date = ef.get("date", DATE)
        free = f"<p>{e(ef['free'])}</p>\n" if ef.get("free") else ""
        code = "\n".join(ef["code"])
        title = ef["h1"]
        desc = ef["desc"]
        ld = {"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": desc,
              "url": ef["url"], "image": f"{BASE}img/{ef['gif']}", "datePublished": date, "dateModified": MODIFIED,
              "author": {"@type": "Person", "name": "gennai", "url": SHOP + "/"}, "dependencies": "Godot 4.4 or newer",
              "mentions": {"@type": "CreativeWork", "name": name, "url": f"{SHOP}/{c['slug']}", "creator": {"@type": "Person", "name": "gennai"}}}
        robots = "" if ef["live"] else '<meta name="robots" content="noindex">\n'
        note = ef["demo_note"].format(mb=total_mb, where=where)
        bundle = ef["bundle"].format(url=e(utm(BUNDLE, ef["file"])))
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
{GA}
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{ef['url']}">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{ef['url']}">
<meta property="og:image" content="{BASE}img/{e(ef['gif'])}">
<style>
{CSS}
</style>
<script type="application/ld+json">
{json.dumps(ld, indent=1, ensure_ascii=False)}
</script>
</head>
<body>
<main>
<p class="meta"><a href="../">Godot 4 VFX Packs by gennai</a> › <a href="./">Try the effects</a></p>
<h1>{e(title)}</h1>
<p class="meta">{e(ef['meta'])}</p>

<p>{e(lead)}</p>
<p><strong><a href="{ef['howto'][0]}">{e(ef['howto'][1])}</a></strong></p>

<figure>
<img src="../img/{e(ef['gif'])}" alt="{e(ef['alt'])}" width="960" height="540">
<figcaption>{e(ef['cap'])}</figcaption>
</figure>

<h2>{e(ef['code_h'])}</h2>
<pre><code>{e(code)}
</code></pre>
<p>{e(ef['code_note'])}</p>

<h2>{e(ef['img_h2'])}</h2>
<figure>
<img src="../img/{ef['img']}" alt="{e(ef['img_alt'])}" loading="lazy" width="{ef['img_w']}" height="{ef['img_h']}">
<figcaption>{e(ef['img_cap'])}</figcaption>
</figure>
<p>{e(ef['diff'])}</p>

<h2>{e(ef['demo_h'])}</h2>
<div class="demo" id="demo" data-src="{e(demo_url)}">
<button type="button" id="demo-go">{e(ef['btn'])}</button>
<p class="note">{e(note)}</p>
</div>
<noscript><p><a href="{e(demo_url)}">{e(ef['brand'])} demo on its own page</a>.</p></noscript>
<script>
(function(){{var b=document.getElementById('demo-go'),d=document.getElementById('demo');
b.addEventListener('click',function(){{var f=document.createElement('iframe');f.src=d.getAttribute('data-src');
f.title='{e(ef["brand"])} demo';f.allow='autoplay; fullscreen';f.setAttribute('allowfullscreen','');
d.textContent='';d.appendChild(f);if(window.gtag)gtag('event','demo_start',{{page:'{e(ef['file'])}'}});}});}})();
</script>

<h2>{e(ef['pack_h'])}</h2>
<p>{e(ef['pack'])}</p>
<p>{ef['nxt']}</p>

<div class="cta">
<p><a href="{e(itch)}">Get {e(name)} on itch.io</a></p>
{free}<p>{bundle}</p>
</div>
</main>
</body>
</html>
"""
        (out / f"{ef['file']}.html").write_text(page, encoding="utf-8", newline="\n")
        pages.append(ef)
    # list page
    live = [ef for ef in EFFECTS if ef["live"] and not ef.get("to")]
    items = "".join(f'<li><a href="{ef["file"]}.html">{e(ef["h1"])}</a>. {e(ef["short"])} ({e(ef["brand"])})</li>\n' for ef in live)
    ldl = {"@context": "https://schema.org", "@type": "ItemList", "name": "Godot 4 VFX you can try in your browser",
           "url": f"{BASE}vfx/", "itemListElement": [{"@type": "ListItem", "position": i, "url": ef["url"], "name": ef["h1"]}
                                                      for i, ef in enumerate(live, 1)]}
    lt = "Godot 4 VFX you can try in your browser"
    ld_desc = (f"{len(live)} effects for Godot 4 (fire, lightning, weather, sword trails, status effects), "
               "each with GDScript and an in-page demo.")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
{GA}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(lt)}</title>
<meta name="description" content="{e(ld_desc)}">
<link rel="canonical" href="{BASE}vfx/">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(lt)}">
<meta property="og:description" content="{e(ld_desc)}">
<meta property="og:url" content="{BASE}vfx/">
<style>
{CSS}
</style>
<script type="application/ld+json">
{json.dumps(ldl, indent=1, ensure_ascii=False)}
</script>
</head>
<body>
<main>
<p class="meta"><a href="../">Godot 4 VFX Packs by gennai</a> › Try the effects</p>
<h1>{e(lt)}</h1>
<p>Each page below is one effect for Godot 4: the call that makes it happen, a GIF, and a button that runs the pack's own demo in the page. Nothing downloads until you press the button. Every pack is made in code, without textures, and is tested on Forward+, Mobile and Compatibility.</p>
<ul class="list">
{items}</ul>
<p>The full list of packs, with free versions, is on <a href="../">the main page</a>.</p>
<footer>
<p><a href="{SHOP}/?utm_source=github_pages&amp;utm_medium=vfx">itch.io author page</a></p>
</footer>
</main>
</body>
</html>
"""
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    return live
