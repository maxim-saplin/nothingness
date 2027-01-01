# Drawing a cassette

## Build order

Each step should look right before the next one starts.

1. Geometry: outline, window, hub centres and radii, guide wheels, label area. Perspective-correct the reference to 928×586 first and measure from it.
2. Hubs and packs. Check them turning and at both pack sizes.
3. Shell and window.
4. Tape path clearance: nothing in `below` should hide the run between the guide wheels.
5. Printed artwork and lettering.
6. Bottom bay: openings, rollers, pressure pad, screws.
7. Wear and imperfections, last.

Draw on the pixels of a zoomed view (a `zoom(x, y, k)` helper in the generator) so coordinates can be read straight off a crop.

## Materials

| Material | Technique |
|---|---|
| Moulded plastic | A base gradient, a lighter rim on the edge facing the light, a darker one opposite. |
| Clear window | Low-opacity white gradient plus a few soft diagonal streaks. |
| Screws | Small disc, dark recess, thin soft rim highlight. |
| Tape pack | Flat brown with a radial gradient and a slightly darker edge. |
| Paper and print | Flat fills with a faint tonal gradient; slightly uneven edges. |
| Grain and dust | Many tiny seeded-random dots and strokes at very low opacity. |
| Rough metal or pebbled plastic | Pairs of a light speck and its shadow just below-right, short irregular strokes of mixed length and tone, uneven density. One path per tone, clipped to the material. |
| Clear plastic depth | Uneven haze, double edges for wall thickness, parts dimly visible behind, glare that varies along its length. |
| Wound tape sheen | Soft wedge highlights in the pack sprite, which is scaled but never turned. |

Seed all randomness so a rebuild produces the same files.

## Rules

- Ribs and brush marks are straight, irregular strokes. Tapered slivers read as leaves.
- No concentric rings on tape packs.
- Keep grain flecks short; long ones read as dashes.
- Renders start out cleaner than photos: match the surface grain and soften what the photo shows soft.
- Text seen in reflection is a blurred smear, never legible mirrored lettering.
- Screws stay small; oversize heads dominate the picture.
- Logos are custom paths, not a look-alike system font.
- Keep the light direction the same across all layers; put highlights that must not rotate in `hub_light.svg`.
- Keep the tape wrap angle in 0..2π, or the ribbon loops the long way past 180°.

## Judging

- Look at 4× crops side by side and list what differs; fix the most visible first.
- Do not optimise against an automated similarity score. It rewards blur and misses the faults people see.
- In widget-test captures, pump long enough for theme animation to finish.
- A hidden or covered desktop window gives stale screenshots; bring it to the front first.
- Before regenerating existing art, check the generator still reproduces the committed files.
