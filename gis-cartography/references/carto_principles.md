# Cartographic principles for thematic maps

Use the [design tokens](../assets/design_tokens.json) for palette values, dimensions, type sizes, stroke widths, and numerical defaults.
Apply the [visual review rubric](./visual_review_rubric.md) to the preview. State any missing definitions, denominators, or source details.

## 1. Design requirements

1. **Distinguish totals from relative measures.** Map rates, percentages, and densities with a choropleth. Choose an appropriate denominator such as population, total area, or eligible land area. Map totals with proportional symbols or dot density.
2. **Match visual variables to measurement scales.** Encode categories with hue, shape, orientation, or arrangement. Encode order and magnitude with lightness, size, spacing, or saturation. Avoid ratios of interval-scale values.
3. **Choose a class count.** Use at least three classes for a static choropleth. Start with five. Use up to six for one hue and normally no more than eight with multiple hues. Continuous rasters, isarithmic surfaces, proportional symbols, and cartograms may be unclassed.
4. **Make comparisons consistent.** Use Fisher-Jenks for a single map by default. Consider head/tail breaks for heavy tails and equal intervals for near-uniform distributions. Compute common breaks across comparison panels. Use a 3×3 grid for bivariate maps.
5. **Use a common datum.** Transform all sources to the chosen datum. Use equal-area projections for comparing areas, densities, choropleths, and point patterns. Explain area distortion on conformal maps. Avoid Mercator for continental and global thematic maps.
6. **Make palette direction explicit.** Ordered ramps need monotonic lightness. Discrete values usually run from light lows to dark highs. Native viridis, cividis, and batlow run from dark lows to light highs. For white paper with light lows, use the reversed ramp where available or reverse the stops. Check both ends against the background. Label diverging directions and use additional visual cues.
7. **Separate subject and background.** At reduced size the thematic marks and their labels should remain prominent. Use muted context. Opacity or alpha ranges from 0 for transparent to 1 for opaque. See section 4.2.
8. **Set a type hierarchy.** Use at least 7 pt for print body labels, 6 pt for captions and credits, 14 pt for slide text, and 18 pt for poster text. Aim for 2 pt steps between levels, with a 0.5 pt minimum for compact journal columns.
9. **Protect legibility.** Place point labels above and to the right when possible. Keep line labels upright and area labels clear of boundaries. Resolve collisions in the order in section 5.2.
10. **Match the legend to the map.** Give the measure, units, and denominator. Reuse actual symbols. Join quantitative swatches, separate nominal swatches, and show missing data with a light diagonal hatch on white and a separate key.
11. **Scale symbols and relief consistently.** Make symbol area proportional to the value. Avoid 3D extrusion in analytical maps. Keep a common illumination direction and contour interval. Align elevation classes with index contours.
12. **Select marginal elements by purpose.** Standalone maps need a title, legend, sources, projection, and datum. See section 3.3 for scale bars and north arrows. A figure with an external caption normally omits its internal title.
13. **Use alignment and space.** Group items with whitespace. Avoid decorative frames and shadows. Reserve outer page borders for large posters.
14. **Match the medium.** Prefer PDF or SVG. Use at least 300 dpi for print rasters, 400 to 600 dpi for publication TIFF, and 96 to 150 dpi for screen graphics. Use sRGB unless the printer requests CMYK. Revisit linework and type for each medium.
15. **Explain uncertainty.** Record methods, breaks, parameters, denominators, and applicable margins of error, confidence intervals, or coefficients of variation. State what a single map represents. Add change maps or panels when appropriate. Include sources and license terms. Put the cartographer's name and production date on standalone maps and posters only.

## 2. Data and classification

### 2.1 Map choice

| Data | Map | Visual variable | Checks |
| --- | --- | --- | --- |
| Rates and densities | Classed choropleth | Sequential lightness | Verify the denominator for every unit, use equal area, and start with five classes |
| Totals in unequal areas | Proportional symbols | Area | Pair with a separate standardized choropleth when both quantities matter |
| Totals in similar areas | Proportional symbols or dot density | Area or count | Divide by actual area before showing density with a choropleth |
| Elevation, temperature, precipitation, or smoothed density | Isolines or filled contours | Lightness and line weight | Permit continuous rendering. Label intervals and breaks |
| Events and sample sites | Located marks or proportional symbols | Position and size | Use observed coordinates. Supply at least three reference sizes for proportional circles |
| Population or households allocated within areas | Dot density | Dot count | Keep diameter constant. State the value per dot and show at least three density samples |
| Nonuniform occupancy within zones | Dasymetric map | Lightness | Use finer ancillary areas, masks, or constraints. Verify their coverage quantitatively |
| Two related measures | Bivariate choropleth or paired symbols | Hue and lightness | Standardize separately, use tertiles, and provide a 3×3 key, two component maps, and an explanation |
| Change between dates | Diverging map or small multiples | Diverging lightness | Use common breaks. Show decreases as cool, increases as warm, and no change as neutral |
| Migration, travel, or freight | Flow map | Line width | Document clipping or filtering. Follow real corridors when relevant. Use arrows for direction |
| Area resized by magnitude | Cartogram | Area | Use totals, preserve topology or recognizable outlines, and disclose any minimum visible area |
| Unordered classes | Qualitative map | Hue or shape | Use up to eight independent colors. Group classes or add patterns if needed |
| Extremes and uncertainty | Separate symbols or a companion panel | Lightness, opacity, or pattern | Identify outliers and state uncertainty. Breaks do not represent measurement precision |

### 2.2 Choosing breaks

- For multiple dates or places, compute common breaks or pooled quantiles. Avoid optimizing each panel separately.
- For bivariate maps, standardize each variable and derive three quantile classes per variable. For comparisons apply the same limits to all panels.
- For a heavy tail, consider head/tail breaks when fewer than 40% of observations exceed the mean. Recurse on the head only. Stop when the fraction reaches 40% or another split is impossible.
- For a near-uniform distribution without strong outliers use equal intervals of width `(max - min) / k`.
- For a single map use dynamic programming for Fisher-Jenks. Start with five classes or assess where gains in class separation level off.

### 2.3 Assignment and labels

- Classify full-precision values. Use `[min, b]` for the first class and `(a, b]` for subsequent ones. Each shared break belongs to the preceding class.
- Use a precision increment only for integers or display labels. Examples include 1 for integers and 0.1 for one decimal place. Prefer inequality labels if a rounded range would mislead.
- Include both extremes. Keep ties together. Merge empty classes and check for gaps and double counting.
- Label the method, class count, and parameters. Match the source precision. Identify extreme observations separately if they are excluded from a display stretch.

## 3. Projection choice

### 3.1 Extent and purpose

| Extent and purpose | Projection or method |
| --- | --- |
| Global area or density | Equal Earth Greenwich (`EPSG:8857`, `ESRI:54035`) or Asia-Pacific (`EPSG:8859`), `+proj=eqearth`. Mollweide (`ESRI:54009`, `+proj=moll`) has an elliptical outline and point poles. Equal Earth and Eckert IV have pole lines |
| Global overview | Robinson (`ESRI:54030`, `+proj=robin`) balances distortions without preserving area or local angles |
| Interrupted world map | Place interruptions in oceans or gaps in data. Check that the audience can follow the separated regions |
| High latitudes above 60° | Use Equal Earth, Mollweide, or polar Lambert azimuthal equal area for area comparison. Avoid Web Mercator and raw geographic axes |
| Roughly circular region or hemisphere | Lambert azimuthal equal area (`+proj=laea`) for areas or stereographic (`+proj=stere`) for angles. Set the center with `+lat_0` and `+lon_0` |
| Distances from a center | Azimuthal equidistant (`+proj=aeqd`). Only distances from that center are guaranteed |
| View from space | Orthographic (`+proj=ortho`). Omit a measuring scale bar |
| East-west extent at midlatitudes, 30° to 65° | Albers equal area (`+proj=aea`) for thematic comparisons or Lambert conformal conic (`+proj=lcc`) for angles |
| East-west extent at low latitudes | Cylindrical equal area (`+proj=cea`) or a suitable Albers configuration. Reserve Mercator (`EPSG:3395`) for navigation |
| Local north-south extent within one zone | UTM for conformal work, WGS 84 codes `EPSG:326xx` north and `EPSG:327xx` south. Check zone boundaries |
| Oblique region | Oblique Mercator (`+proj=omerc`) with center and azimuth |
| Local area comparison | Center LAEA or Albers on the study area. Limit Web Mercator (`EPSG:3857`) to local web context |

### 3.2 Projection parameters

For an east-west region away from the equator in one hemisphere, estimate the initial conic parameters in degrees.
Unwrap longitudes first. Use the south, north, west, and east limits of the study area.

```text
span = north - south
lat_1 = south + span / 6
lat_2 = north - span / 6
lat_0 = (south + north) / 2
lon_0 = (west + east) / 2
```

Keep both standard parallels inside the region and in the same hemisphere. Scale is true along those parallels. Check distortion before fixing the design.
For ordinary UTM zones use `floor((longitude + 180) / 6) + 1` within the valid zone range of 1 to 60. Check special zones and the antimeridian.
The central meridian is `6 × zone - 183` degrees. The central scale factor is 0.9996 and false easting is 500,000 m.
For LAEA use a suitable geographic center. Preserve one datum across layers, for example WGS 84 (`EPSG:4326`) or CGCS2000 (`EPSG:4490`).
One degree of latitude spans roughly 110.574 to 111.694 km. One degree of longitude spans about `111.320 × cos(latitude)` km. Do not use these approximations to calibrate a precise scale bar.

### 3.3 Graticules, orientation, and distance

- Use regular angular intervals, light thin lines from `palettes.semantic.graticule` and `line_pt.graticule`, degree labels, and cardinal directions. Keep graticules behind thematic features. Omit them when unnecessary.
- Omit the north arrow for strong meridian convergence and north-up small-scale maps. Use a restrained arrow on large-scale planar or rotated maps where a single direction is appropriate.
- Omit a single linear scale bar on geographic axes and global maps. Use one on a local projected map after checking units and scale variation.
- State restrictions on measurement. Equidistant projections preserve specified distances only. Include the CRS name or code, relevant parallels, central meridian, datum, and ellipsoid in the caption or metadata.

## 4. Color and symbols

### 4.1 Palette families

- **Sequential.** Use YlGnBu, Blues, OrRd, or PuBuGn from `palettes.sequential`. For continuous surfaces choose viridis, cividis, or batlow under `continuous_perceptual`. Use the full ramp or all supplied stops.
- **Diverging.** Select a meaningful center such as zero, no change, a mean, or a median. Use the five-class neutral center or a six-class center boundary. For a natural zero, classify each side separately.
  The RdBu, PuOr, and BrBG HEX arrays already run from cool lows to warm highs. Use `matplotlib_cmap` or `r_brewer_direction` only for named library palettes. Reverse once. Use PiYG only with clear domain meaning and explicit labels.
- **Qualitative.** Choose from OkabeIto, Set2, or Paired. Avoid imposing order through lightness, size, or spectral sequence.
- **Terrain.** Use `palettes.terrain.humid` for dark green lowlands through tan to white summits. Use `arid` for sandy lowlands through near white, or use batlow. Label any reversal.
- Avoid rainbow ramps, red and green as the sole distinction, and interpolation between only the endpoints. Check color vision simulations and grayscale.

### 4.2 Visual hierarchy

Place thematic marks and labels first, followed by titles and legend, context, scale and orientation, credits, and the neatline.
Use about 30% gray for contextual borders. Read alpha values from `classification_defaults.basemap`.
Use 0.25 to 0.45 for hillshade, 0.55 to 0.60 for a white veil over imagery, 0.30 for zones over imagery, and 0.10 to 0.30 for water tint.
Limit saturated colors to small areas and focal marks. Increase shared-edge contrast with a darker stroke or a 0.5 to 1 pt light halo when needed.
Use similar backgrounds for panels and legends so simultaneous contrast does not change how a color appears.

### 4.3 Symbol construction

- For proportional circles use `radius ∝ sqrt(value)` for nonnegative values. Draw large circles before small ones. Use alpha 0.75 at overlaps. Keep the largest circle inside the frame. Show at least three reference sizes. Limit graduated circles to three classes.
- Dot counts should follow totals. Keep dot size uniform and restrict positions to plausible locations. Exclude zero units and water where the phenomenon cannot occur. State the units per dot.
- Scale line width by value or disclose clipping. Distinguish road classes by width, casing, and dash spacing. Use a light center with dark casing and interrupt the casing at junctions.
- Use ordered lightness or pattern density on polygons. Limit patterns to small areas and keep contours and labels visible.
- Draw base areas, imagery or hillshade, thematic polygons, boundaries, hydrography and roads, points, labels, and marginal elements in that order. Place thin river boundaries above thick river strokes.

## 5. Typography, labels, and layout

### 5.1 Type

Use `canvas_presets` for type in points. In descending order use title, subtitle, legend title, legend and map labels, then captions.
Use at most two families, usually a sans serif for cultural features and marginal elements and a serif for physical features or long passages.
Keep the title, subtitle, legend, sources, and scale in one family. Reserve italics for water, scientific names, and publication titles.
Avoid synthetic bold, synthetic italic, stretching, and decorative or monospace text. Use actual available faces from `typography_defaults.stacks`.
For mixed scripts verify the specific glyphs. Use tabular figures (`tnum`), thousands separators, leading zeros, and decimals supported by source precision.
Use size, weight, spacing, and whitespace together to establish emphasis.

### 5.2 Placement and conflicts

- Place point labels horizontally, preferably northeast, 0.4 to 0.5 em from the mark. Avoid directly left or right when the association is ambiguous. Align multiline text toward the point.
- Keep line labels upright above a smooth path. Repeat along long features. Offset street names by about 1 pt. Avoid abrupt changes of angle between characters.
- Center area labels and allow at least 1.5 em at the ends. Limit letter spacing to four glyph heights. Maintain consistent styles for equal ranks.
- Place the largest labels first. Resolve collisions by moving labels, masking the background, applying a light halo, interrupting a line locally, then adding a leader if needed.
- Use 0.5 to 1 pt halos only for lines through text, imagery, or relief. Never combine a halo and a shadow. Use at most three short 0.25 pt leaders without arrows, pointing toward the symbol center without touching it.

### 5.3 Elements by medium

| Element | Standalone map, slide, or poster | Figure with a caption |
| --- | --- | --- |
| Title | Summarize subject, place, and period in up to ten words and two lines | Omit by default. Avoid repeating the external caption |
| Orientation | Follow section 3.3 | Same conditions |
| Scale | Use 15% to 25% of the map width, two integer divisions, one labeled total, and no extension left of zero. Place near its map | Share only among panels at the same scale |
| Legend | Give measure and units. Avoid generic headings and raw fields. Keep the key off the data | Share across panels only when symbols and meanings agree |
| Borders | Use a 0.5 to 0.8 pt neatline. Only posters with a short side of at least 500 mm may use a 3 to 5 pt page border | Omit outer frames and shadows |
| Credits | Give source, year, license, and projection. Add personal credit and production date only on standalone maps and posters | Put source, rights, and projection in the caption as needed |
| Composition | Center the main map in the usable area. Start with a locator roughly 1/16 to 1/8 of the main area. Link the location clearly | Keep inline figures near their citation. Distinguish primary and secondary panels |

## 6. Scale and generalization

### 6.1 Resolution

If one source cell may occupy at most one output dot, estimate the minimum scale denominator as `pixel_size_m × dpi / 0.0254`.
A 30 m grid at 300 dpi gives about 1:354,000. The same grid at 100 dpi or a 10 m grid at 300 dpi gives about 1:118,000.
Check source suitability at the output scale. Limit one reduction step to about tenfold, for example 1:25,000 to 1:250,000.
For greater reductions, choose a more suitable source and reconsider symbols and content. Avoid enlarging generalized data beyond their useful scale.
Aggregate or resample rasters before deriving contours. Recompose labels and strokes when changing scale.

### 6.2 Generalization and terrain

- Check congestion, merging, conflict, and complexity at the intended size. Displace merging marks and restore spatial relationships after edits.
- Test Douglas-Peucker tolerance at output size, typically within 0.5 mm on the map. Preserve critical points and shared topology. Avoid independent global simplification of administrative boundaries and orthogonal streets.
- Merge, simplify, or collapse settlements to points and narrow water bodies to lines when needed. Retain important roads, broad land-cover groups, headlands, peninsulas, and islands.
- Regenerate contours from the DEM with a constant interval. Label and emphasize every fifth contour, or every tenth when necessary, at 1.5 to 2 times the ordinary weight. Align elevation breaks with index contours.
- Use a hillshade azimuth of 315° or consistently 337.5° and an altitude of 45°. Avoid illumination from the south or east. Use 225° for oblique relief.
- Recheck topology, road junctions, centerlines, river boundaries, right angles, and point visibility after generalization.
