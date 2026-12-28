"""Copy each pack's Web demo into site/demo/<name>/ and share the engine.

Run:  python -I site/tools/prep_demos.py [demo name ...]   (no name: all demos)
Reads (never changes) the source folder listed in DEMOS. Only put here what is already public
on the pack's itch.io html5 channel. Where <pack>/web/ holds newer, unreleased content, the
source is a copy of the public build (butler fetch gennai/<slug>:html5 _dev/published_web/<name>);
point it back at <pack>/web once that version is released. All demos share one Godot web engine
(identical bytes), so site/demo/_engine/c/ holds one copy; every demo keeps only its own
index.pck, its page and its loading-screen files. The page's GODOT_CONFIG is rewritten to load
the engine from ../_engine/c/ (executable) and its own index.pck (mainPack).
"""
import hashlib, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
DEMO = SITE / "demo"
# demo name -> (web export folder, engine group)
PUB = "_dev/published_web/"
DEMOS = {"pyrolux": ("set_a_1004/web", "c"), "blastlux": ("blast/web", "c"), "arcflux": ("volt/web", "c"),
         "glacilux": (PUB + "glacilux", "c"), "nimblux": (PUB + "nimblux", "c"), "cinelux": ("gemini/dissolve/web", "c"),
         "edgeflux": (PUB + "edgeflux", "c"), "noxalux": ("status/web", "c")}
ENGINE_FILES = ["index.js", "index.wasm", "index.audio.worklet.js", "index.audio.position.worklet.js"]


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def main():
    demos = {n: DEMOS[n] for n in sys.argv[1:]} or DEMOS
    groups = {}
    for name, (pack, g) in demos.items():
        web = ROOT / pack
        sig = tuple(md5(web / f) for f in ENGINE_FILES)
        if g in groups and groups[g][0] != sig:
            raise SystemExit(f"engine of {pack} differs from group {g}: not sharing")
        groups.setdefault(g, (sig, web))
    for g, (sig, web) in groups.items():
        out = DEMO / "_engine" / g
        out.mkdir(parents=True, exist_ok=True)
        for f in ENGINE_FILES:
            if not (out / f).exists() or md5(out / f) != md5(web / f):
                shutil.copy2(web / f, out / f)
    report = {}
    for name, (pack, g) in demos.items():
        web = ROOT / pack
        out = DEMO / name
        out.mkdir(parents=True, exist_ok=True)
        for f in web.iterdir():
            if f.name in ENGINE_FILES:
                continue
            if f.name == "index.html":
                t = f.read_text(encoding="utf-8")
                t = t.replace('<script src="index.js"></script>', f'<script src="../_engine/{g}/index.js"></script>')
                # itch builds share the engine between pages with a script that asks for ./index.wasm;
                # here the engine is already one shared file, so a plain preload takes its place
                t = re.sub(r'<script data-engine=.*?</script>', '<link rel="preload" href="index.wasm" as="fetch" crossorigin>', t, flags=re.S)
                # the fast shell preloads the engine by name: point those at the shared copy too
                for n in ("index.wasm", "index.js"):
                    t = t.replace(f'<link rel="preload" href="{n}"', f'<link rel="preload" href="../_engine/{g}/{n}"')
                m = re.search(r"const GODOT_CONFIG = (\{.*?\});", t)
                cfg = json.loads(m.group(1))
                wasm = (web / "index.wasm").stat().st_size
                pck = (web / "index.pck").stat().st_size
                cfg["executable"] = f"../_engine/{g}/index"
                cfg["mainPack"] = "index.pck"
                cfg["fileSizes"] = {"index.pck": pck, f"../_engine/{g}/index.wasm": wasm}
                # ?slot=N[&hold=1] starts the demo on scene N (the showcase reads --slot=N / --hold itself)
                pre = ("(function(){var q=new URLSearchParams(location.search),s=q.get('slot');"
                       "if(s!==null&&/^\\d+$/.test(s)){var a=['--','--slot='+s];if(q.get('hold'))a.push('--hold');"
                       "GODOT_CONFIG.args=a;"
                       "}})();")
                # --slot skips the demo's own 'ready' call: lift the loading clip 4 s after the engine is up
                t = t.replace("setTimeout(window.fxPreviewDone, 75000);", "setTimeout(window.fxPreviewDone, GODOT_CONFIG.args.length ? 4000 : 75000);")
                t = t.replace(m.group(0), "const GODOT_CONFIG = " + json.dumps(cfg, separators=(",", ":")) + ";\n" + pre)
                # the bare game canvas has no text of its own: keep it out of search, the vfx/ page is the entry
                t = t.replace("<head>", '<head>\n\t\t<meta name="robots" content="noindex">', 1)
                (out / "index.html").write_text(t, encoding="utf-8", newline="\n")
            else:
                shutil.copy2(f, out / f.name)
        report[name] = (pack, g, (web / "index.pck").stat().st_size)
    for k, v in report.items():
        print(k, v)


if __name__ == "__main__":
    main()
