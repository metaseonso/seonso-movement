# What the Natal Crystal page is (keep all of it)

**The sky.** A 3D chart from the true positions (Swiss Ephemeris), seen from Earth at the center. "Flat chart → crystal" animates each body out to its real distance (log scale) and real height above or below the Sun's path. Planets are painted to look like the real bodies: the Sun grainy with a halo, the Moon with seas and craters, Saturn with rings and gap, Uranus with an upright ring, Jupiter with the red spot, Pluto with its heart, Chiron as a lumpy rock. The Sun's light comes from its real direction, so phases are real. Earth uses NASA Blue Marble with night lights, turned to the birth moment: its axis tilts to the celestial pole and it rotates so the birthplace sits under the chart's sky (the Ascendant lies on its horizon). The birthplace is marked.

**Rings.** Tropical signs (default). Extras, off by default, as toggle switches in their own card: Sidereal signs (Lahiri) and Real constellations (IAU boundaries via astropy at the birth date, with d3-celestial star figures and a selective glow). House cusps, aspect lines colored by type, T-square shading.

**The dragon.** The node axis is the dragon. Its head points along the North Node, its tail along the South Node; never call them Rahu and Ketu. The outline is traced from Seonso's reference image (assets/dragon_outline.json). It's a glowing ribbon with stars, colored by the North Node's sign. The stardust inside is lit by the chart: each planet shines its color outward along its direction, aspect lines tint the sky between, and the colors curl outward from the chart's rim in a tight spiral that slowly turns. Opening a planet, aspect or pattern makes its light grow in the stardust. Settings switches Big (flies under the chart) and Small (fits inside the wheel, tinted toward the head's color).

**The ouroboros and the procession.** A serpent circles the chart carrying the procession of the year in four acts: Spring, Summer, Autumn, Winter. Each act runs cardinal, fixed, mutable. Act labels and season beads sit on it. A light walks it, and the title block shows "ACT II · SUMMER · LEO · FIRE · FIXED" with Seonso's line for the sign. The act part is in the season's color (Spring green, Summer gold, Autumn orange, Winter ice blue).
The sign lines are Seonso's story, refined to one sentence per sign in the same shape ("this happens, and that follows"), and locked. Each sign also has one "Across the traditions" paragraph that folds together the figure and its Babylonian name, the season's festival, and Manilius's guardian god (Astronomica 2.439-447). This text lives in the template's `STORY` array. Don't rewrite it per client.

**The panel.** Outcome-first card (the reading's intro). Presets (Chart, Sky, Dragon, Everything) and Reset view. Extras. Then an accordion where every row opens a drawer and a second click closes it, one open at a time, with smooth transitions:
- **Planets & points**: the reading paragraph, a quiet facts line, the extras lines, aspect chips (each opens its aspect), and the NASA line.
- **Geometry**: every pattern (T-square, Yod, Wedge, Cradle, Minor Grand Trine, Grand Trine, Kite, Grand Cross, Mystic Rectangle, Stellium), each with a little shape icon. It lights the shape in 3D and flies to it.
- **Aspects**: a color key, then every aspect tightest first, with the traditional aspect symbol in its color.
- **Signs · the procession**: four act headers, then each sign with its glyph.
- **Settings**: sliders, the dragon size switch, layer toggles. Slow spin is off by default.
- **About the data**: what NASA confirmed (table), what is calculated (angles, houses, nodes, Lilith), the constellation and star-figure sources, the sidereal shift, and that the meanings are tradition, not measurement.

Clicking a planet, sign or aspect in 3D opens its drawer. Hover labels are polished client text.

**Gone on purpose. Don't bring them back:** the on-page tour (Seonso will design one), "Face the North Node", the small flat chart inset, the crystal shell, the old 3D dragon body, and labels like "(sid.)".
