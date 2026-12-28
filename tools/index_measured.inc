<h2 id="measured">What I measured in Godot 4</h2>
<p>Several of the guides here come with test numbers, because a lot of Godot VFX advice depends on the renderer and the version. These are the results I'd want to know before starting a project.</p>
<div class="t"><table>
<thead><tr><th>Question</th><th>Result</th><th>Details</th></tr></thead>
<tbody>
<tr><td>Does Compatibility show the same colours as Forward+?</td><td>A flat colour, yes. A white surface with a 0.25 vertex colour came out at 136 on Forward+ and 63 on Compatibility, on 4.4.1, 4.7.2 and 4.8.</td><td><a href="./compatibility-renderer-vfx-godot-4.html">Compatibility renderer</a></td></tr>
<tr><td>Why does stacked fire turn yellow on the Web?</td><td>Eight layers of one dark orange added up to 232 / 110 / 44 on Forward+ and 255 / 255 / 36 on Compatibility.</td><td><a href="./compatibility-renderer-vfx-godot-4.html">Compatibility renderer</a></td></tr>
<tr><td>How many decals can one mesh take?</td><td>With 12 on one floor, Forward+ drew all 12. Mobile and Compatibility drew 8 (Godot 4.8).</td><td><a href="./decals-compatibility-web-godot-4.html">Decals on Compatibility</a></td></tr>
<tr><td>How rough is a sword trail at 30 fps?</td><td>On a 0.12 s swing the ribbon misses the real arc by up to 7.9 cm. At 120 fps it's 0.5 cm.</td><td><a href="./sword-trail-godot-4.html">Sword trail</a></td></tr>
<tr><td>Can rain follow a fast camera?</td><td>At 10 m/s 83% of the rain was still in view, at 40 m/s only 5%.</td><td><a href="./rain-effect-godot-4.html">Rain</a></td></tr>
</tbody>
</table></div>
<figure><a href="./compatibility-renderer-vfx-godot-4.html"><img src="./img/additive_stack_three_renderers.png" alt="The same orange added 1 to 16 times on Forward+, Mobile and Compatibility in Godot 4.8" loading="lazy" width="1280" height="510"></a><figcaption>One orange added 1, 2, 4, 8 and 16 times on Forward+, Mobile and Compatibility. Only Compatibility turns yellow.</figcaption></figure>
