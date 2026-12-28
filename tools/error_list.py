"""Write the 40 entries of tool/godot-shader-error-lookup.html as plain HTML, from the page's own DB.

Run after changing DB:  python -I site/tools/error_list.py   (safe to run again)
"""
import re, json, html
from pathlib import Path
F = Path(__file__).resolve().parents[1] / "tool/godot-shader-error-lookup.html"
e = lambda s: html.escape(s, quote=False)
t = F.read_bytes().decode("utf-8")
db = json.loads(re.search(r"^var DB=(\[.*\]);?\s*$", t, re.M)[1])
cats = {}
for x in db:
    cats.setdefault(x["cat"], []).append(x)
out = ['<section id="all-messages">', f"<h2>All {len(db)} messages, with the cause and a fix</h2>",
       "<p>The same entries as in the lookup, written out so you can search the page. Every fixed version compiled on Godot 4.4.1 and 4.8.</p>",
       "<p>" + " | ".join(f'<a href="#{re.sub("[^a-z0-9]+", "-", c.lower())}">{e(c)} ({len(v)})</a>' for c, v in cats.items()) + "</p>"]
for c, v in cats.items():
    out.append(f'<h3 id="{re.sub("[^a-z0-9]+", "-", c.lower())}">{e(c)}</h3>')
    for x in v:
        out.append(f'<h4 id="{x["id"]}"><code>{e(x["msg48"])}</code></h4>')
        if x["msg441"] != x["msg48"]:
            out.append(f'<p>On 4.4.1 the message is <code>{e(x["msg441"])}</code></p>')
        out.append(f'<p>{e(x["cause"])} {e(x["fix"])}</p>')
        out.append(f'<details><summary>Broken and fixed code</summary><p class="meta">Broken</p><pre>{e(x["bad"])}</pre>'
                   f'<p class="meta">Fixed</p><pre>{e(x["good"])}</pre></details>')
out += ["</section>", "", ""]
t = re.sub(r'<section id="all-messages">.*?</section>\s*', "", t, flags=re.S)
i = t.index("<h2>Where it stops</h2>")
F.write_bytes((t[:i] + "\n".join(out) + t[i:]).encode("utf-8"))
print(len(db), "entries")
