# Static maps with R

## §1 Scope and version requirements

Choose R for reproducible figures, existing R data pipelines, and panels with a shared legend.
Exclude it when a proprietary project must retain editable layouts, annotations, or symbols.
If a package, glyph, or device is unavailable, check for another supported R approach.
Use one of the following approaches for the figure.

**Journal figures and custom layouts**

- Use `sf` for vectors, `terra` for rasters, and `ggplot2` for layers and scales.
- Use `tidyterra` for raster layers and `ggspatial` for scale bars on suitable local projections.
- Vector maps can work without those extensions. Verify units and local distortion before constructing a scale manually.
- Use `geom_sf()`, `coord_sf()`, and `linewidth`. Avoid retired rgdal, rgeos, and maptools packages.

**Rapid thematic mapping**

- Use static tmap v4 only. Check `requireNamespace("tmap", quietly = TRUE)` before `packageVersion("tmap")`.
- On v4 use `fill` for polygon interiors, `col` for edges, `fill.scale` for the scale, and `fill.legend` for the key.
- Avoid v3 forms such as `tm_polygons(col = variable, style = ..., palette = ..., title = ...)` and the old projection argument.
- Verify that the installed release exports `tm_crs` and `tm_insets` before using them. Check their current signatures.

**Libraries and devices**

Run the detected `env.r.launcher`. Compare `.libPaths()` with `env.r.lib_paths` if a package is missing.
The `--vanilla` flag may omit library paths configured by the user at startup.
Check `env.r.packages` and `extra_packages` for the packages, devices, and font support the figure needs.
Use ggplot2 when tmap is unavailable. If svglite is missing and PDF is acceptable, check Cairo support.
Verify namespace loading and glyph coverage in the rendering session.

## §2 Read the design tokens

Supply the directory of this guide as `refs`, the inspection report as `probe_path`, a `preset`, and a sequential `palette_key`.
Use the host's fonts and the [design tokens](../assets/design_tokens.json). Index class counts with character keys.

```r
read_cfg <- function(path) jsonlite::fromJSON(path, simplifyVector = FALSE)
tok <- read_cfg(file.path(refs, "..", "assets", "design_tokens.json"))
env <- read_cfg(probe_path)$env
canvas <- tok$canvas_presets[[preset]]
mm <- unlist(canvas$size_mm)
dpi <- canvas$dpi
pt <- canvas$font_pt
k <- tok$classification_defaults$class_count$default
hex <- unlist(tok$palettes$sequential[[palette_key]][[as.character(k)]])
fonts <- env$fonts
cn <- fonts$cjk_sans
en <- fonts$latin_sans
stopifnot(env$r$available, length(mm) == 2L, length(hex) == k,
          length(cn) == 1L, length(en) == 1L, length(dpi) == 1L)
```

For Latin-only work, checking `en` is sufficient. For other scripts, verify installed faces and required glyphs.
Use points directly in `element_text(size = ...)`. For text geoms specify `size.unit = "pt"` where supported.
Use millimeters for page dimensions. Check line width units. Applying DPI twice changes the type scale.

## §3 Common failures and compatibility

| Symptom | Cause | Prevention |
| --- | --- | --- |
| Boundaries shift | Assigning a CRS changed metadata without moving coordinates | Verify the source CRS and use st_transform or terra::project |
| Longitude labels move off the page | Non-sf coordinates were interpreted in projected units | Use geographic default_crs in coord_sf only for geographic positions and check limits |
| Antimeridian features break after clipping | Spherical geometry disabled on geographic coordinates | Resolve crossings and project before local planar operations |
| Breaks change across runs | classInt may sample large Fisher inputs | Disable sampling when affordable, otherwise set the seed and report sample size and breaks |
| Maximum values disappear | Incorrect closure or limits | Include the minimum and check all values against right-closed intervals |
| New category codes appear at edges | Smoothed categorical resampling | Use nearest neighbor for categories and reserve bilinear methods for continuous data |
| Small water bodies or peaks vanish | Preview decimation changes local features | Budget maxcell from the panel size and verify extrema on original data |
| Text shrinks or glyphs vanish | Font substitution or showtext DPI mismatch | Test glyphs, use one font renderer, and match the actual output resolution |
| tmap v4 colors only outlines | A v3 col mapping remains | Move the variable to fill and set the boundary separately |

## §4 Independent examples

Supply only the inputs needed for each operation. The examples use the variable names from section 2.

### 1. Verify and transform a vector CRS

Supply an sf object `x` and a projected target `target`. Check source datum, extent, and validity if the output is empty.

```r
dest <- sf::st_crs(target)
stopifnot(!is.na(sf::st_crs(x)), !is.na(dest))
y <- sf::st_transform(x, dest)
stopifnot(!sf::st_is_longlat(y), nrow(y) > 0L)
stopifnot(!any(sf::st_is_empty(y)))
if (!all(sf::st_is_valid(y) %in% TRUE)) {
  y <- sf::st_make_valid(y)
  stopifnot(all(sf::st_is_valid(y)), !any(sf::st_is_empty(y)))
}
```

Compare geometry types, areas, and splits before and after repairs. The sf switch is `sf::sf_use_s2(FALSE)`. There is no `sf::st_use_s2(FALSE)`.
Use planar behavior locally when justified. Projected data normally need no switch.
Inside a function save `old <- sf::sf_use_s2()` and register `on.exit(sf::sf_use_s2(old), add = TRUE)` before changing the setting.

### 2. Compute Fisher-Jenks breaks and right-closed classes

Pass a numeric vector `v`. Use this for a single map when full-data computation is affordable. Reuse one `br` across comparisons.

```r
z <- v[is.finite(v)]
stopifnot(length(unique(z)) > k)
ci <- classInt::classIntervals(z, n = k, style = "fisher",
                               largeN = length(z), intervalClosure = "right")
br <- as.numeric(ci$brks)
stopifnot(length(br) == k + 1L, all(diff(br) > 0))
br[c(1L, length(br))] <- range(z)
group <- cut(v, br, right = TRUE, include.lowest = TRUE,
             ordered_result = TRUE, dig.lab = 12)
stopifnot(!anyNA(group[is.finite(v)]), all(table(group) > 0))
```

If distinct values are insufficient or classes are empty, reduce the count and select a matching array. Round display labels only.
Join `group` to the corresponding rows. Keep missing data for a separate hatch. Consult the [principles](./carto_principles.md) for heavy tails, outliers, and comparisons.

### 3. Choose a discrete or continuous scale

Supply `metric` with units, observed continuous `limits`, a `ramp_key`, and `light_low` to request light lows.

```r
sem <- tok$palettes$semantic
stopifnot(nlevels(group) == length(hex))
discrete <- ggplot2::scale_fill_manual(
  name = metric, values = setNames(hex, levels(group)),
  drop = FALSE, na.value = sem$nodata_fill)
ramps <- tok$palettes$sequential$continuous_perceptual
anchors <- unlist(ramps[[ramp_key]][["6"]])
stopifnot(length(anchors) == 6L)
continuous <- ggplot2::scale_fill_gradientn(
  name = metric, colours = if (light_low) rev(anchors) else anchors,
  limits = limits, na.value = sem$nodata_fill)
```

Use only one scale for a given fill channel. Keep quantitative swatches together. Add the missing-data hatch and key separately.
For diverging values read `tok$palettes$diverging[[key]]`. RdBu, PuOr, and BrBG HEX arrays already run from cool lows to warm highs.
Use `direction = pal$r_brewer_direction` only with a named Brewer scale. Verify the midpoint against the data.

### 4. Limit raster extent and preview memory

Supply a one-band SpatRaster `r`, an sf region `roi`, panel dimensions `panel_mm`, and the current `render_dpi`.

```r
stopifnot(requireNamespace("tidyterra", quietly = TRUE))
stopifnot(nzchar(terra::crs(r)), terra::nlyr(r) == 1L)
local_roi <- sf::st_transform(roi, terra::crs(r))
tile <- terra::crop(r, terra::vect(local_roi), snap = "out")
names(tile) <- "value"
budget <- prod(ceiling(panel_mm / 25.4 * render_dpi))
layer <- tidyterra::geom_spatraster(
  data = tile, mapping = ggplot2::aes(fill = value),
  maxcell = min(terra::ncell(tile), budget, memory_cap_cells))
```

Set `memory_cap_cells` from available memory. Crop uses the envelope. Apply a mask for an exact footprint.
Compute breaks from the source. Without tidyterra, project a cropped, bounded grid to the target CRS and use an xy data frame with `geom_raster`.
For relief use a separate grayscale channel and alpha within `tok$classification_defaults$basemap$hillshade_opacity`.

### 5. Link preclassified polygons and a legend in tmap v4

The `areas` object has an ordered factor column `group`. Use `tm_scale_*` and the same factor order to prevent a second classification.

```r
stopifnot(requireNamespace("tmap", quietly = TRUE))
ver <- packageVersion("tmap")
stopifnot(ver >= "4.0.0", ver < "5.0.0")
stopifnot(is.ordered(areas$group), nlevels(areas$group) == length(hex))
tmap::tmap_mode("plot")
face <- tmap::tm_polygons(
  fill = "group", col = tok$palettes$semantic$basemap_border,
  fill.scale = tmap::tm_scale_categorical(values = hex),
  fill.legend = tmap::tm_legend(title = metric))
```

Add `face` to `tm_shape(areas)`. For numeric data use fixed breaks with `tm_scale_intervals` and verify interval closure.
Use `tm_crs` and `tm_insets` only where supported. Inspect the local arguments, extent, and coordinate units first.
Where unavailable, transform the layers beforehand with `st_transform` and place the inset in a separate graphics viewport.

### 6. Check Chinese glyphs and render a bitmap

Supply an existing plot `p` and a vector `glyphs` with one character per entry. Close the device when the function exits.

```r
write_png <- function(p, path, render_dpi, glyphs) {
  stopifnot(cn %in% systemfonts::system_fonts()$family)
  stopifnot(all(systemfonts::glyph_info(glyphs, family = cn)$index > 0))
  ragg::agg_png(path, width = mm[["width"]], height = mm[["height"]],
                units = "mm", res = render_dpi, scaling = 1)
  on.exit(grDevices::dev.off(), add = TRUE)
  print(p + ggplot2::theme(
    text = ggplot2::element_text(family = cn, size = pt$map_label),
    legend.title = ggplot2::element_text(size = pt$legend_title),
    legend.text = ggplot2::element_text(size = pt$legend_label)))
}
```

Pass the family to text layers separately. Use about 150 dpi for preview and the preset DPI for the final raster at the same physical size.
Disable automatic showtext interception for ragg. When using showtext, register a real font with sysfonts and set `showtext_opts(dpi = render_dpi)` for bitmaps. Restore previous settings afterward.
Use `grDevices::cairo_pdf` or `svglite::svglite` with dimensions in inches from `mm / 25.4`. Inspect PDF embedding and SVG font availability.
Showtext commonly produces outlines on vector devices. Choose a text-preserving path when selectable text is required. Verify mixed scripts and clipping.

## §5 Runtime checks

Run in the selected R session. Inspect exported names and arguments before relying on a specific version.

```r
intersect(c("sf_use_s2", "st_use_s2"), getNamespaceExports("sf"))
if (requireNamespace("tmap", quietly = TRUE)) {
  keys <- c("tm_crs", "tm_insets", "tm_polygons", "tm_scale_intervals", "tm_legend")
  print(setdiff(keys, getNamespaceExports("tmap")))
  for (k in intersect(keys, getNamespaceExports("tmap"))) print(args(getExportedValue("tmap", k)))
}
if (requireNamespace("tidyterra", quietly = TRUE)) args(tidyterra::geom_spatraster)
```
