"""Put a short "Related" list on each guide and tool page, and link the author line to about.html.

Run from anywhere:  python -I site/tools/related_links.py
Safe to run again: an existing <section class="related"> is replaced, not added twice.
"""
import re
from pathlib import Path
SITE = Path(__file__).resolve().parents[1]
G = "-godot-4.html"
N = {  # key: (file, link text)
 "best": ("best-godot-4-vfx-packs.html", "Godot 4 VFX packs compared"),
 "compat": ("compatibility-renderer-vfx-godot-4.html", "Compatibility renderer differences"),
 "decal": ("decals-compatibility-web-godot-4.html", "Decals on Compatibility and Web"),
 "dissolve": ("dissolve-shader-godot-4.html", "Dissolve shader"),
 "shield": ("energy-shield-force-field-godot-4.html", "Energy shield"),
 "explosion": ("explosion-effect-godot-4.html", "Explosion effect"),
 "fire": ("fire-effect-godot-4.html", "Fire effect"),
 "fireflies": ("fireflies-effect-godot-4.html", "Fireflies"),
 "fog": ("fog-effect-godot-4.html", "Fog and fake ground fog"),
 "steps": ("footsteps-dust-footprints-godot-4.html", "Footstep dust and footprints"),
 "free": ("free-godot-4-vfx.html", "Free Godot 4 VFX"),
 "glow": ("glow-bloom-not-working-godot-4.html", "Glow not working"),
 "rays": ("god-rays-light-shafts-godot-4.html", "God rays"),
 "errors": ("godot-4-4-to-4-7-shader-errors.html", "gdshader errors between versions"),
 "gpucpu": ("gpu-vs-cpu-particles-godot-4.html", "GPUParticles vs CPUParticles"),
 "crack": ("ground-crack-dust-godot-4.html", "Ground crack and dust"),
 "gun": ("gun-muzzle-flash-bullet-hole-godot-4.html", "Muzzle flash and bullet holes"),
 "hit": ("hit-flash-godot-4.html", "Hit flash"),
 "ice": ("ice-effect-godot-4.html", "Freeze and frost"),
 "laser2d": ("laser-beam-2d-godot-4.html", "2D laser beam"),
 "laser": ("laser-beam-godot-4.html", "3D laser beam"),
 "lava": ("lava-shader-godot-4.html", "Lava shader"),
 "lightning": ("lightning-effect-godot-4.html", "Lightning"),
 "magic": ("magic-circle-spell-bolt-godot-4.html", "Magic circle and spell bolt"),
 "webparts": ("particles-not-showing-web-export-godot-4.html", "Particles missing in a Web export"),
 "stutter": ("particles-stutter-first-time-godot-4.html", "First-play particle stutter"),
 "pixel": ("pixel-art-explosion-2d-godot-4.html", "Pixel art explosion"),
 "rain": ("rain-effect-godot-4.html", "Rain"),
 "export": ("shader-works-in-editor-not-export-godot-4.html", "Shader missing after export"),
 "shock": ("shockwave-heat-distortion-godot-4.html", "Shockwave and heat distortion"),
 "smoke": ("smoke-effect-godot-4.html", "Smoke"),
 "snow": ("snow-effect-godot-4.html", "Snow"),
 "sword": ("sword-trail-godot-4.html", "Sword trail"),
 "trail": ("trail3d-godot-4-8.html", "Trail3D in Godot 4.8"),
 "outline": ("outline-highlight-3d-object-godot-4.html", "Outline or highlight a 3D object"),
 "gaps": ("particles-gaps-fast-moving-godot-4.html", "Gaps in particles from fast objects"),
 "sort": ("transparent-vfx-sorting-godot-4.html", "Transparent effects in the wrong order"),
 "unity": ("unity-to-godot-4-vfx.html", "Unity to Godot 4 VFX map"),
 "water": ("water-splash-ripple-godot-4.html", "Water splash and ripples"),
 "t_grad": ("tool/fire-gradient-to-godot.html", "Fire gradient tool"),
 "t_conv": ("tool/godot-3-to-4-shader-converter.html", "Godot 3 to 4 shader converter"),
 "t_diss": ("tool/godot-dissolve-shader-generator.html", "Dissolve shader generator"),
 "t_noise": ("tool/godot-noise-texture-designer.html", "Noise texture designer"),
 "t_part": ("tool/godot-particle-preset-builder.html", "Particle preset builder"),
 "t_err": ("tool/godot-shader-error-lookup.html", "Shader error lookup"),
 "t_perf": ("tool/godot-vfx-performance-budget.html", "VFX performance budget"),
 "t_stop": ("tool/hit-stop-hit-flash-timing.html", "Hit-stop and hit-flash timing"),
 "t_pal": ("tool/pixel-art-explosion-palette.html", "Pixel art explosion palette maker"),
 "t_shake": ("tool/screen-shake-tuner.html", "Screen shake tuner"),
}
R = {  # page: [(target, why a reader of this page would open it)]
 "compat": [("glow", "when WorldEnvironment glow shows nothing."), ("webparts", "a checklist for effects that vanish in the browser."), ("fog", "which fog type works on which renderer.")],
 "decal": [("crack", "cracks drawn with a mesh and a shader instead of a decal."), ("steps", "a pooled script for prints that fade."), ("compat", "the other things that change on this renderer.")],
 "dissolve": [("t_diss", "set the edge, noise and direction in the browser and copy the shader."), ("t_noise", "preview noise types before picking one."), ("fire", "flames for the thing that is burning away.")],
 "shield": [("shock", "a ring that bends the background when the shield is hit."), ("sort", "if the shield covers effects that are in front of it."), ("magic", "another effect drawn from formulas."), ("outline", "a thin line around an object in place of a shell.")],
 "explosion": [("shock", "the pressure ring that goes with the blast."), ("smoke", "a longer look at the smoke that stays behind."), ("t_shake", "tune the camera shake and copy the script."), ("pixel", "the 2D pixel art version.")],
 "fire": [("t_grad", "pick the color ramp in the browser and copy it."), ("smoke", "a column to put above the flames."), ("glow", "if the flames don't bloom."), ("lava", "molten rock with an emissive surface.")],
 "fireflies": [("rays", "light shafts for the same kind of scene."), ("fog", "low ground fog, including one for Mobile and Web."), ("t_part", "try amounts and lifetimes in the browser.")],
 "fog": [("rays", "shafts of light without volumetric fog."), ("snow", "falling snow for a cold scene."), ("compat", "what else differs between the renderers.")],
 "steps": [("snow", "a shader that settles snow on the ground."), ("crack", "a heavier impact on the same floor."), ("decal", "the limits if you use Decal nodes for the prints.")],
 "glow": [("compat", "why the same scene has other colors there."), ("lava", "a surface that depends on emission."), ("laser", "a beam with a glow of its own.")],
 "rays": [("fog", "which fog type works on which renderer."), ("fireflies", "includes a floating dust emitter."), ("sort", "if the shaft draws over things in front of it.")],
 "errors": [("t_err", "paste a compile error and get the cause."), ("t_conv", "for shaders still written for Godot 3."), ("export", "when it compiles but disappears after export.")],
 "gpucpu": [("t_perf", "estimate frame time from measured numbers."), ("stutter", "the frame spike on first play."), ("webparts", "what to check when particles don't show in a browser."), ("gaps", "when a fast emitter leaves holes.")],
 "crack": [("steps", "smaller dust puffs for walking."), ("explosion", "flash, smoke and debris in one script."), ("t_shake", "tune the shake that sells the slam.")],
 "gun": [("hit", "the reaction on whatever the bullet hits."), ("decal", "bullet holes with Decal nodes and their limits."), ("laser", "for weapons that fire a beam."), ("gaps", "if the trail behind a bullet breaks up.")],
 "hit": [("t_stop", "set freeze length and flash color, then copy the script."), ("t_shake", "camera shake for the same moment."), ("sword", "the swing that leads into the hit."), ("outline", "a line around the target before you hit it.")],
 "ice": [("snow", "falling snow and snow that settles on meshes."), ("shock", "how to read the screen texture, for a refracting shell."), ("dissolve", "the same kind of growing edge, used to remove a mesh.")],
 "laser2d": [("laser", "the 3D version with RayCast3D."), ("pixel", "an explosion for the point it hits."), ("t_pal", "build a small matching palette.")],
 "laser": [("laser2d", "the 2D pixel-art version."), ("lightning", "a beam that branches and flickers."), ("glow", "if the beam doesn't bloom.")],
 "lava": [("fire", "flames to put on top."), ("glow", "if the molten parts don't bloom."), ("t_noise", "preview noise types and tiling in the browser.")],
 "lightning": [("laser", "a straight beam that stops where it hits."), ("rain", "the storm around it."), ("glow", "if the bolt doesn't bloom.")],
 "magic": [("shield", "a dome that reacts to hits."), ("lightning", "a bolt for the spell to call down."), ("sort", "if overlapping glows draw in the wrong order.")],
 "webparts": [("gpucpu", "how the two particle nodes compare."), ("trail", "what replaces a particle trail on Compatibility from 4.8."), ("glow", "if only the glow is missing.")],
 "stutter": [("gpucpu", "the cost once they are running."), ("t_perf", "add up the frame time of a whole scene."), ("explosion", "an effect that plays in one burst.")],
 "pixel": [("t_pal", "build a 4 to 8 color palette and export it."), ("laser2d", "a beam that snaps to the same pixels."), ("explosion", "the 3D version.")],
 "rain": [("water", "rings and drops where the rain lands."), ("snow", "the cold version, with snow that settles."), ("fog", "ground fog for the same weather."), ("lightning", "bolts for a storm.")],
 "export": [("webparts", "for effects missing only in the browser."), ("errors", "code that compiles on one version and fails on another."), ("t_err", "paste the message from the log.")],
 "shock": [("explosion", "the blast this ring belongs to."), ("sort", "why some transparent objects are not bent."), ("fire", "a campfire to put the haze over.")],
 "smoke": [("explosion", "flash and debris to go before the smoke."), ("sort", "if smoke cards pop over each other."), ("t_perf", "what see-through layers cost.")],
 "snow": [("fog", "low fog that also runs on Mobile and Web."), ("steps", "prints in the snow."), ("rain", "the same camera-following setup for rain."), ("ice", "frost that grows over a mesh.")],
 "sword": [("trail", "the built-in node from 4.8."), ("hit", "the flash when the swing connects."), ("t_stop", "the short freeze on impact."), ("gaps", "if you use particles for the trail and they break up.")],
 "outline": [("hit", "another per-object shader you switch on for a moment."), ("compat", "background for the paler rim glow."), ("sort", "useful if the highlight fights with other transparent things.")],
 "gaps": [("trail", "alignment, colors and how the ribbon ends."), ("sword", "a mesh trail for versions before 4.8."), ("gpucpu", "the two nodes measured on three renderers.")],
 "trail": [("sword", "a trail for versions before 4.8."), ("unity", "if you are looking for Trail Renderer and friends."), ("glow", "why the trail may not bloom."), ("compat", "the color differences between renderers.")],
 "sort": [("smoke", "soft smoke that has this problem often."), ("shock", "what a screen-reading quad can and can't see."), ("compat", "other renderer differences.")],
 "unity": [("trail", "the closest thing to Unity's Trail Renderer."), ("t_part", "build a ParticleProcessMaterial in the browser."), ("gpucpu", "which particle node to use."), ("t_err", "for compile errors while porting shaders.")],
 "water": [("rain", "rain that follows the camera."), ("steps", "the dry-ground version of a step."), ("t_part", "try drop counts and speeds in the browser.")],
 "best": [("free", "every free version I offer, by effect type."), ("fire", "if you'd rather build one yourself, start here.")],
 "free": [("best", "free and paid packs from 12 authors."), ("webparts", "check this before a Web export.")],
 "t_grad": [("fire", "a campfire that uses a ramp like this."), ("explosion", "a fireball to try the colors on."), ("t_pal", "the pixel art version of this tool.")],
 "t_conv": [("errors", "differences inside Godot 4 itself."), ("t_err", "for messages that remain after converting.")],
 "t_diss": [("dissolve", "how the shader works, line by line."), ("t_noise", "design the noise as a texture instead.")],
 "t_noise": [("lava", "a surface built from warped noise."), ("dissolve", "noise used as a threshold."), ("fog", "drifting noise on planes.")],
 "t_part": [("gpucpu", "how many particles you can afford."), ("stutter", "the spike the first time an emitter plays."), ("fireflies", "a small emitter with full code.")],
 "t_err": [("errors", "what compiles on 4.7 and fails on 4.4."), ("export", "when there is no error but nothing shows.")],
 "t_perf": [("gpucpu", "the measurements behind the particle numbers."), ("stutter", "a cost this calculator doesn't cover."), ("smoke", "an effect made of see-through layers.")],
 "t_stop": [("hit", "the flash shader explained, with a blood spray."), ("sword", "the trail for the swing.")],
 "t_pal": [("pixel", "code that draws the frames this palette goes on."), ("laser2d", "a pixel-art beam.")],
 "t_shake": [("explosion", "something worth shaking the camera for."), ("crack", "a ground slam."), ("hit", "a smaller impact.")],
}
def main():
    n = 0
    for key, items in R.items():
        f = SITE / N[key][0]
        t = src = f.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in t else "\n"
        t = re.sub(r'<section class="related">.*?</section>\s*', "", t, flags=re.S)
        up = "../" if N[key][0].startswith("tool/") else ""
        rows = []
        for k, why in items:
            href = N[k][0]
            if up: href = href[5:] if href.startswith("tool/") else up + href
            rows.append(f'<li><a href="{href}">{N[k][1]}</a>: {why}</li>')
        block = nl.join(['<section class="related">', "<h2>Related</h2>", "<ul>", *rows, "</ul>", "</section>", ""])
        i = t.rfind("<footer>")
        if i < 0: raise SystemExit(f"{f.name}: no article footer")
        t = t[:i] + block + t[i:]
        t = t.replace("VFX notes by gennai</span>", f'VFX notes by <a href="{up}about.html">gennai</a></span>')
        if t != src:
            f.write_bytes(t.encode("utf-8")); n += 1
    print("changed", n, "of", len(R))
main()
