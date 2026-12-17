# Visual review of thematic maps

Inspect the whole image, then examine details at the intended size. Use the caption, script, and export settings to verify claims.
Base every finding on identifiable evidence. Consult the [design tokens](../assets/design_tokens.json) and [cartographic principles](./carto_principles.md).

## P0. Required corrections

- **P0-01 Unstandardized totals.** Confirm the measure and denominator before flagging a choropleth. A relationship between polygon size and color warrants investigation. Show totals with proportional symbols or dots. For rates or densities, divide by an appropriate population or area and name the denominator.
- **P0-02 Inaccessible colors or reversed meaning.** Check for red and green as the sole distinction, rainbow ramps, classes indistinguishable in grayscale, or an unlabeled or reversed diverging scheme. Use a suitable palette, reinforce it with lightness, shape, or pattern, label both ends, and check color vision simulations.
- **P0-03 Projection, scale, or orientation mismatch.** Use an equal-area projection for area or density comparisons. Consider Equal Earth, Mollweide, Albers, or LAEA. Omit a single linear scale on geographic axes and global maps. Replace misleading north arrows where meridians converge with a subtle graticule.
- **P0-04 Misleading proportional symbols or dots.** Check areas, extrusion, dot size, location, and values per dot. Set radius proportional to the square root of a nonnegative value. Supply at least three reference sizes. Use equal dots, plausible locations, no dots in zero units, a stated value per dot, and three or more density examples.
- **P0-05 Missing or ambiguous map elements.** Check standalone titles, legends, sources, and projection notes. Correct missing or misplaced scale bars and bars over 25% of the frame width. Place each bar beside its map. Use two divisions with whole units and no extension left of zero.
- **P0-06 Missing, clipped, inverted, or obscured labels.** Look for roads separating points from names, unreadable path labels, and text crossing the frame. Reposition, mask, add a halo, break a line locally, or use a leader in that order. Restore necessary names. Use at most three 0.25 pt leaders without arrows.
- **P0-07 Inverted type hierarchy or unreadable size.** Use preset sizes to distinguish titles, subtitles, and legend text. Body text should reach 7 pt in print, 14 pt on slides, and 18 pt on posters. Captions need at least 6 pt. Limit the map to two font families.
- **P0-08 Legend mismatch.** Compare symbol colors, outlines, sizes, classes, and precision with the map. Replace generic titles and raw field names with the measure and units or denominator. Join quantitative swatches and separate nominal ones. Give missing values a light diagonal hatch on white and a separate key.
- **P0-09 Background obscures the subject.** Check whether roads, imagery, labels, or relief dominate the theme or water merges with land in grayscale. Use `classification_defaults.basemap`. Alpha runs from 0 for transparent to 1 for opaque. Use 0.25 to 0.45 for hillshade, 0.55 to 0.60 for a white imagery veil, and 0.10 to 0.30 for water. Strengthen shared edges if needed.
- **P0-10 Classification errors.** Check for an unclassed static choropleth, fewer than three classes, more than six in one hue, or more than eight overall. Check gaps, double counts, missing extremes, empty classes, and inconsistent breaks across panels. Include the minimum in the first class and use `(a, b]` thereafter. Use bivariate tertiles in a 3×3 key. State method and parameters.
- **P0-11 Clipping or overflow.** Check for cropped symbols, peninsulas that appear to be islands, misleading boundary intersections, and text outside the page. Adjust the frame, margins, or legend position. Scale all proportional circles by the same factor if needed.
- **P0-12 Inadequate output quality.** Check final print rasters below 300 dpi, publication TIFF below 400 dpi, jagged edges, broken lines, compression artifacts, or invisible type. Export at the target preset, favor vector output, and use PNG for raster alpha. Proof at final size.

## P1. Readability and presentation

- **P1-01 Unclear lightness order.** Adjacent classes differ only in saturation or the ramp contradicts its key. Discrete ramps usually darken with value. Native viridis, cividis, and batlow lighten. Reverse when appropriate and check endpoint contrast.
- **P1-02 Weak foreground contrast.** Dense marks blend, small areas disappear, or titles match their background. Adjust lightness, local outlines, or a restrained halo.
- **P1-03 Excess ornament.** Repeated borders, shadows, patterns, or logos hinder reading. Group with whitespace and retain required credits. Use 0.5 to 0.8 pt neatlines. Reserve 3 to 5 pt page borders for posters whose short side is at least 500 mm.
- **P1-04 Unbalanced layout.** Check alignment, crowding, empty space, and ambiguous main and inset roles. Reserve title and legend areas before fitting the map. Align to guides and group marginal elements on one or two sides.
- **P1-05 Weak line or type hierarchy.** Differentiate roads, boundaries, leaders, and frames using the preset `line_pt` and `font_pt` levels. Aim for 2 pt size steps, or at least 0.5 pt in a compact journal column.
- **P1-06 Excessive masks, halos, or leaders.** Reduce obscured background and crossing leaders. Use 0.5 to 1 pt halos only over crossing lines, imagery, or relief. Avoid combining them with shadows. Point leaders toward symbols without touching.
- **P1-07 Misleading contrast.** Large saturated fills, neighboring complementary colors, or different legend backgrounds change perceived colors. Mute large areas, match symbol sources and backgrounds, and label key points on gradient legends.
- **P1-08 Terrain or lighting errors.** Check for green arid lowlands, an unlabeled reversed elevation ramp, or relief inversion. Choose `terrain.humid` or `terrain.arid`. Use 315° or consistently 337.5° azimuth, 45° altitude, and 0.25 to 0.45 opacity. Use 225° for oblique relief. Avoid 3D occlusion.
- **P1-09 Linework, pattern, or drawing order.** Check road casings at junctions, obscured contours, river boundaries, points, and orthogonal streets. Use light road centers with dark casings interrupted at junctions. Draw thin boundaries over wide rivers. Check topology after generalization.
- **P1-10 Label spacing, orientation, or number formatting.** Check abrupt rotations, spacing over four glyph heights, ambiguous name placement, or misaligned figures. Use smooth, upright paths, repeat labels on long lines, follow naming conventions, and use tabular figures with `tnum`.
- **P1-11 Misleading visual variables.** Size differences imply order in categories, hues alone encode magnitude, or defaults hinder recognition. Use hue, shape, orientation, or arrangement for categories and size, lightness, spacing, or saturation for ordered data.
- **P1-12 Incomplete title, provenance, or uncertainty.** Verify names, dates, units, denominators, sources, permissions, and applicable credits. Keep standalone titles to ten words and two lines, covering subject, place, and period. Disclose relevant margins of error, confidence intervals, or coefficients of variation.

## Exceptions and evidence

- A captioned figure may omit the internal title. Sources and projection can appear in its caption. Only standalone maps and posters need personal credit and production date on the page.
- Omit the north arrow on global, strongly converging, or north-up small-scale maps. For large-scale or rotated local maps verify the actual north direction. Global and geographic maps should omit a single linear scale.
- Continuous grids, isarithmic surfaces, proportional symbols, and cartograms may be unclassed. Use up to three graduated circle sizes. Uniformly rescaling circles to prevent clipping preserves their proportions.
- Five diverging classes can include a neutral class. Six can place the midpoint at a boundary. Allow PiYG with clear domain semantics and an explicit legend. Light high elevations are appropriate.
- Light marks on dark backgrounds and saturated accents on small areas can be effective. Evaluate the meaning of a title in context.
- Do not apply final DPI thresholds to previews. Verify projection, breaks, and resolution from the script or metadata. Obtain a readable image before issuing a visual verdict.

## Output

Return only confirmed issue IDs, one per line, P0 before P1, sorted numerically within each group and deduplicated. Omit headings, explanations, and suggestions.
If neither group has any findings, return exactly this line.

Review passed. No changes needed.

## Revision and second review

Use each ID to locate the affected layer and parameter. Correct only the cause, preserve elements that passed, and check adjacent elements again. Keep revision notes separate from the review output.
