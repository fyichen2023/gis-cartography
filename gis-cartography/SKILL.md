---
name: gis-cartography
description: Create, revise, or visually review static thematic maps, including study area figures, spatial distributions, choropleths, and terrain maps for research, print, or slides. Use ArcPy, PyQGIS, R, or Matplotlib for cartographic design, layout, rendering, and export. Exclude nonspatial charts, interactive WebGIS development, and spatial modeling without a map deliverable.
---

# Thematic cartography

Identify the geographic question, measure, spatial unit, time period, audience, medium, and output format.
Resolve the resources below relative to this file. Keep the source data and project intact. Write scripts and outputs in the task directory.
For a review request, check the available evidence and apply step 4 to the supplied preview. Only edit a map when asked.

## Step 1. Inspect the environment and data

Run the [read-only inspector](scripts/inspect_env_and_data.py) from this skill's directory. Replace the example inputs with actual paths.

```text
python scripts/inspect_env_and_data.py --inputs "path/to/areas.gpkg" "path/to/dem.tif"
python scripts/inspect_env_and_data.py --env-only
```

Use the first command for data files. Use the second for a project, a preview alone, or an environment check.
Save the single JSON object from stdout to a temporary UTF-8 file without a BOM. Pass its path as `probe_path`.
Keep this report private. It contains local paths, package versions, field names, and possibly sensitive category values.
Reuse the report within the same task while the environment and inputs are unchanged. Run a fresh inspection for a new task or when either changes.
Keep local paths and preferences outside the skill. Never write discovered paths, fonts, or versions into the shared guides, script, or design tokens.

- Check `env.current_python` and each backend's `available`, version, and failure reason. Check the individual packages, license, Qt major version, and `tmap_major` before making a choice.
- R uses its normal startup settings. Compare `env.r.lib_paths` with the project's `.libPaths()`. Check `extra_packages` for fonts and output devices.
- Inspect `env.python.environments` for alternative WSL interpreters, or `env.python.wsl.environments` when native Python ranks first.
  Use one interpreter's packages and fonts together. For rasters, check `raster_crs`. A separate failure of `raster_crs_with_prefix_proj` suggests a conflict with the environment's PROJ database.
- When `platform` is `wsl`, use `wsl --distribution <distribution> --exec <executable> <script> ...` from PowerShell. Translate input and output paths with `wsl wslpath -u` where needed.
  Check the user account and mounted drives if WSL is unavailable. Use the detected `launcher` for desktop GIS and R.
- Use `env.fonts` for the host and the selected Python record's `fonts` for Matplotlib. A face in `system_fonts` may be absent from the renderer's index. Check glyphs for the actual labels.
- Check each dataset and layer for errors. For SHP, GPKG, GeoJSON and FGB inspect `layers[]`, geometry types, feature counts, and `fields`. For TIFF and IMG inspect dimensions, pixel size, `bands[]`, and NoData.
  Check project connections and other formats in the selected backend.
- Read `bbox` as xmin, ymin, xmax, ymax. Inspect CRS metadata, units, empty extents, and layer overlap. Establish missing CRS information from authoritative metadata.
  Treat source `aspect_ratio` as an estimate. Use `bbox_wgs84` for latitude limits and recompute the frame ratio after projection. Resolve antimeridian crossings first.
- Inspect null fractions, extrema, percentiles, means, and `above_mean_share`, the fraction of valid observations strictly above the mean.
  Investigate `extreme_outlier` when an extreme falls outside Q1 minus 3 IQR or Q3 plus 3 IQR. Retain legitimate extremes.
  Raster percentiles use a reproducible sample of up to one million valid cells per band. Check `quantile_sample_size`. Counts, extrema, means, and above-mean shares use all valid cells.
  Check scale factors, offsets, and units separately for masked raw values. Consult the data dictionary for numeric codes. Inspect distinct counts and the ten most frequent categories.

## Step 2. Choose the design and one backend

Read the [cartographic principles](references/carto_principles.md) and [design tokens](assets/design_tokens.json).
Record a short design decision. Then open only the selected backend guide. Never load all four guides together.

1. Distinguish totals, rates, densities, categories, changes, and continuous surfaces. Use proportional symbols for totals. Verify denominators, join keys, dates, zero denominators, and missing values.
2. Choose the projection for the geographic extent and the property to preserve. Use equal area for area comparisons. Where appropriate, place the two conic parallels one sixth of the latitude span inside each edge.
   Set the datum, extent, and map frame. Decide whether a scale bar, north arrow, graticule, or locator is useful and valid.
3. Select a classification method under section 2 of the principles. Use `classification_defaults.algorithms.heavy_tail` as a screening rule.
   Keep ties together and merge empty classes. Include the minimum in the first class, then use `(a, b]`. Share breaks, colors, and definitions across comparisons.
4. Select a `canvas_presets` entry for the target medium. Reserve space for the legend and margins. Preserve required widths and type sizes if the orientation changes.
   Omit the internal title when a paper supplies a caption. Leave the cartographer's name and production date outside the figure.

| Backend and guide | Choose for | Exclude when |
| --- | --- | --- |
| [ArcPy](references/backend_arcpy.md) | Pro projects, PAGX layouts, LYRX styles, Maplex, or CIM editing | Pro 3.x, a license, or the required layout capabilities are unavailable |
| [PyQGIS](references/backend_pyqgis.md) | QGIS projects, QPT or QML reuse, atlases, print layouts, or batch export | Required providers or Qt APIs are missing, or another product's native project must remain editable |
| [R](references/backend_r.md) | Existing sf work, ggplot2 figure panels, or rapid mapping with verified tmap v4 | Required packages or devices are unavailable, or native desktop project editing is essential. Exclude the tmap route on v3 |
| [Matplotlib](references/backend_matplotlib.md) | Python batches, combined vector and raster maps, precise panels, or projected local data | Readers or rendering libraries are unavailable, GeoAxes requires an absent Cartopy, or native desktop layout fidelity is required |

Honor a feasible user preference, then prioritize the existing project and the capabilities the task requires.
Try a supported alternative within the chosen backend before switching. If a change affects the requested deliverable, explain the limitation.
When a switch is necessary, stop using the previous guide and load only the new one.

## Step 3. Write a task-specific script and render a preview

- Select individual examples as needed. Pass the references directory as `refs` and the report as `probe_path`. Read dimensions, DPI, type sizes, line widths, colors, and opacity from the JSON at runtime.
- Use ordered HEX arrays directly. Reverse RdBu, PuOr, and BrBG only when using the corresponding named library palettes. Choose an odd number of classes for a distinct neutral class.
  Check the lightness direction at both ends of a continuous ramp.
- Match the number of colors to the final classes. If a size is missing, sample the same palette at perceptually spaced intervals, preserving endpoints and center. Record the derivation.
  Test values just below, at, and above breaks. Build the legend from the rendered symbols and give missing data a separate hatch and key.
- Align coordinate systems, extents, and grids. Check selections, visibility, occlusion, resampling, and opacity. Alpha runs from 0 for transparent to 1 for opaque.
- Render a PNG preview at about 150 dpi using final physical dimensions. Inspect each panel and the full composition. Check pixel dimensions, cropping, layers, labels, signs, missing values, grayscale, and color vision simulations.

## Step 4. Review the preview in at most two rounds

Now open the [visual review rubric](references/visual_review_rubric.md). Inspect the actual image alongside the caption, output settings, and relevant code.
If the image is unavailable, identify the missing evidence. A successful script run alone cannot establish a visual pass.

1. Return only the IDs of observed issues. If none apply, return the single line `Review passed. No changes needed.`
2. For each P0 and each P1 that materially affects interpretation or readability, locate the cause and change only the necessary parameters. Preserve elements that passed. Record any minor issues left unchanged.
3. Render once more and review the changes and adjacent elements. If a P0 or critical P1 remains, stop after this second review and identify the unresolved issues. Keep the output labeled as a draft.

For review alone, follow the rubric's output protocol. For map production, keep that result separate from the delivery notes.

## Step 5. Export and deliver

Export PDF, SVG, TIFF, or PNG as requested and supported. Keep the reviewed layout and restore final raster resolution.
Check the written file, page size, DPI, color profile, font embedding or outlines, legend completeness, and clipping.
Deliver the map and reproducible script paths. Summarize projection, datum, classification and breaks, palette direction, dimensions, sources, dates, units, and denominators.
Disclose sampling, uncertainty, missing data, unverified assumptions, and any remaining limitations.
