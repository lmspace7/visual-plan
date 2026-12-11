# Diagrams in a visual-plan page

Use the page template's diagram block for flows and structures. For anything more elaborate, use a dedicated diagram skill if one is installed.

## If a diagram skill is installed (for example `diagram-design`)

- Call it to draw flows, structures, sequences, states, timelines, quadrants, charts. Let that skill pick the diagram type.
- Colors: white background, text `#1d2430`, one accent blue `#2563d9`. If the diagram skill offers a saved profile or asks about style, choose a light theme matching these three values.
- Save the result (a single `.html` or an exported `.svg`) into the page folder's `img/` and reference it where the diagram goes (`<img src="img/name.svg">` or an iframe).
- If it overflows at 390px width, redraw it in a vertical layout.
- Pick cards, screenshots and number bars still use the template blocks. The diagram skill is only for diagrams.

## If none is installed

Draw with the SVG boxes in the template:

- At most 7 boxes per diagram; change only coordinates and labels.
- `viewBox` 600 wide shrinks to about 340px on a phone, so keep text size at 22 or more in viewBox units (about 12px on screen).
- Same colors: white boxes with a blue border, grey arrows and captions.
- Longer flows: stack the boxes vertically or split the diagram in two.
