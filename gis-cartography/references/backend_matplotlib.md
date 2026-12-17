# Static maps with Matplotlib

## §1 Scope and version requirements

Choose this backend for reproducible maps, precise figure panels, batches at a common scale, and combined raster and vector output.
Exclude it when native desktop layouts, labeling engines, or proprietary style files must remain editable. Interactive tile services are outside scope.
For curved graticules, global projections, or antimeridian work, check Cartopy before choosing GeoAxes.
For a local map, project the data first and use ordinary Axes with consistent linear coordinates.

Use a current [inspection report](../scripts/inspect_env_and_data.py) and verify `env.python.packages` in the selected interpreter.
Check GeoPandas and pyogrio for vectors, Rasterio for grids, mapclassify for breaks, and matplotlib_scalebar for scale checks.
Compare `raster_crs` and `raster_crs_with_prefix_proj`. A failure only with the prefix can indicate a conflict between PROJ_DATA and Rasterio.
For WSL, check `env.python.environments` and keep the interpreter, packages, and fonts together.
Use `wsl --exec` from PowerShell with the selected executable and Linux paths. Convert Windows paths using `wsl wslpath -u` if needed.

Use the object-oriented Figure and Axes interfaces. For batch rendering select Agg before importing pyplot.
Avoid Basemap, `pyproj.transform`, `Proj(init=...)`, and the legacy `matplotlib.cm.get_cmap`. Use `matplotlib.colormaps[name]`.
Resolve missing CRS metadata first. Use `set_crs` to assign a verified source CRS and `to_crs` to transform coordinates.
For geographic positions use x for longitude and y for latitude. With pyproj use `always_xy=True`.

## §2 Read the design tokens

Set `refs` to the directory of this guide and `probe_path` to the current report. Provide `medium`, sequential `palette`, and class count `k`.
Load styles from the [design tokens](../assets/design_tokens.json). If using an alternate environment, select its record before reading fonts.

```python
import json
from pathlib import Path
import matplotlib as mpl
tokens = json.loads((Path(refs) / "../assets/design_tokens.json").read_text("utf-8"))
engine = json.loads(Path(probe_path).read_text("utf-8-sig"))["env"]["python"]
fonts = engine["fonts"]
page = tokens["canvas_presets"][medium]
size_in = tuple(page["size_mm"][d] / 25.4 for d in ("width", "height"))
dpi, pt = page["dpi"], page["font_pt"]
pal = tokens["palettes"]
colors = pal["sequential"][palette][str(k)]
sem = pal["semantic"]
rules = tokens["classification_defaults"]
```

Pass `size_in` as `figsize`. When choosing orientation, reserve space for margins and the legend and preserve map aspect.
Calculate dimensions from millimeters to avoid rounding the journal column width.
For diverging values use `pal["diverging"][name][str(k)]` in its existing order.
Use `matplotlib_cmap` when calling a named library ramp. Verify both ends and the midpoint in the legend.

## §3 Common failures and compatibility

| Symptom | Cause | Prevention |
| --- | --- | --- |
| The map collapses to a point | Geographic degrees were interpreted as projected meters | Pass each layer's source transform and specify the extent CRS |
| A line crosses the entire world | An edge crosses the antimeridian | Split geometry, normalize longitude, and verify the central meridian before projection |
| Adding context shrinks the subject | A later layer triggered autoscaling | Restore the final extent and check zorder |
| A grid shifts by half a cell or flips | Pixel centers used as edges or inverted y direction | Use window edges and upper origin for a north-up grid |
| Values at breaks enter the next class | Different closure convention | Use left search on upper bounds and reuse those limits in the legend |
| The legend shows different colors | Class IDs were automatically normalized again | Index the HEX array directly for marks and legend |
| Glyphs are missing or use regional variants | The font manager may index only one face of a collection | Disable implicit fallback when verifying each family and check glyph coverage |
| Scale length is implausible | Coordinates in degrees or pixels treated as meters | Derive dx from projected axis units, fix the extent, and use equal aspect |
| Figure width changes or an external legend is clipped | `bbox_inches='tight'` recomputes the page or an item lies outside it | Reserve space inside the final canvas and inspect the written file |
| The PDF is large or slow | Dense grids rendered as vector paths | Rasterize dense background layers selectively and retain vector labels |

## §4 Independent examples

Each fragment handles one operation. The caller supplies the required objects.

### 4.1 Place vectors in the correct coordinate space

Use only when Cartopy is available. Supply `fig`, a subplot `slot`, polygon data `gdf`, and the target projection `crs`.
Order `extent_ll` as west, east, south, north. Use `lon` and `lat` for geographic control points.

```python
import cartopy.crs as ccrs
if gdf.crs is None:
    raise ValueError("Missing source CRS")
ll = ccrs.PlateCarree()
ax = fig.add_subplot(slot, projection=crs)
ax.set_extent(extent_ll, crs=ll)
local = gdf.to_crs(crs.proj4_init)
ax.add_geometries(local.geometry, crs=crs, facecolor=sem["basemap_land"],
                  edgecolor=sem["basemap_border"], zorder=2)
ax.scatter(lon, lat, transform=ll, color=sem["text_primary"], zorder=5)
```

The axes use `projection=` for the target. The data layer uses `transform=` for its source. Do not relabel projected coordinates as degrees.
If the target lacks a reliable `proj4_init`, transform the source geometry to geographic coordinates and pass `crs=ll` to `add_geometries`.
For ordinary Axes use `gdf.to_crs(target_crs).plot(ax=ax, ...)` and warp all grids to the same target first.

### 4.2 Read a window and align pixel edges

Supply source bounds in left, bottom, right, top order and a positive long-side pixel `budget`. Use a north-up, unrotated continuous grid.

```python
import math, rasterio
from rasterio.windows import Window, from_bounds, bounds as window_bounds
from rasterio.enums import Resampling
with rasterio.open(path) as src:
    t = src.transform
    if src.crs is None or t.b or t.d or t.e >= 0 or t.a <= 0:
        raise ValueError("Check the CRS and rectify the grid")
    win = from_bounds(*bounds, transform=t)
    win = win.intersection(Window(0, 0, src.width, src.height))
    ratio = max(1, win.height / budget, win.width / budget)
    shape = tuple(math.ceil(n / ratio) for n in (win.height, win.width))
    data = src.read(band, window=win, out_shape=shape, masked=True,
                    resampling=Resampling.bilinear)
    left, bottom, right, top = window_bounds(win, t)
    extent = (left, right, bottom, top)
```

For nonintersecting windows verify extent and datum. Select `Resampling.nearest` for category codes.
For a CRS change, construct a target grid with `rasterio.vrt.WarpedVRT` and use that grid's transform and window. Changing extent alone cannot reproject pixels.

### 4.3 Match right-closed classes to HEX values

For a single map without a heavy tail, supply projected `areas` and a standardized `field`. Check that exact classification fits memory.

```python
import numpy as np, mapclassify
x = areas[field].to_numpy(dtype=float, na_value=np.nan)
ok = np.isfinite(x)
if np.unique(x[ok]).size < len(colors):
    raise ValueError("Reduce the class count and select matching colors")
upper = mapclassify.FisherJenks(x[ok], k=len(colors)).bins
ids = np.searchsorted(upper, x[ok], side="left")
assert np.all(np.diff(upper) > 0) and ids.max() < len(colors)
areas.loc[ok].plot(ax=ax, color=np.asarray(colors)[ids], zorder=3)
if (~ok).any():
    areas.loc[~ok].plot(ax=ax, facecolor=sem["nodata_fill"], hatch="//",
                        edgecolor=sem["nodata_hatch"]["color"], zorder=3)
```

The first class includes the minimum. Subsequent classes use `(a, b]`. Build the legend from the same `upper` and `colors`, including a matching missing-data hatch.
Reuse breaks across panels. Consider head/tail breaks for heavy tails and check the palette length after changing class count.

### 4.4 Control relief opacity and drawing order

Supply a single-band hillshade `shade` aligned to the map, a known grayscale range `limits`, and the corresponding `extent`. Use ordinary Axes here.

```python
lo, hi = rules["basemap"]["hillshade_opacity"]
ax.imshow(shade, extent=extent, origin="upper", cmap="gray",
          vmin=limits[0], vmax=limits[1], alpha=(lo + hi) / 2, zorder=2)
ax.set_xlim(*extent[:2])
ax.set_ylim(*extent[2:])
```

Alpha runs from 0 for transparent to 1 for opaque. Place relief over elevation tint and below thematic lines and text.
For GeoAxes set the target extent first and pass the source transform to `imshow`. Keep the axes limits in projected coordinates.

### 4.5 Verify scale and units

Use a local projection with acceptable distortion and axes in map units. Omit a single linear bar on global maps or geographic axes.
Supply a pyproj CRS `target` and an integer number of meters `length_m`. Set the final extent first.

```python
from matplotlib_scalebar.scalebar import ScaleBar
if not target.is_projected:
    raise ValueError("Angular units cannot represent distance directly")
ax.set_aspect("equal")
dx = target.axis_info[0].unit_conversion_factor
span_m = abs(ax.get_xlim()[1] - ax.get_xlim()[0]) * dx
lo, hi = rules["scale_bar"]["width_fraction_of_map"]
assert lo <= length_m / span_m <= hi
bar = ScaleBar(dx, units="m", fixed_value=length_m, fixed_units="m",
               frameon=False, color=sem["text_primary"])
ax.add_artist(bar)
```

The `dx` value is meters per axis unit. The plugin's default single segment can verify the length.
For two divisions remove the test bar and draw the same length with start, middle, and end ticks in data coordinates. Label the total once.

### 4.6 Mix Latin and Chinese labels in a PDF

Set font preferences before creating text. Build `cjk_chars` from the actual names. For Latin-only figures check only the required family.

```python
from matplotlib import font_manager as fm
families = [fonts["latin_sans"], fonts["cjk_sans"]]
if not all(families):
    raise ValueError("The required fonts are unavailable")
paths = [fm.findfont(fm.FontProperties(family=f), fallback_to_default=False)
         for f in families]
glyphs = fm.get_font(paths[1]).get_charmap()
assert all(ord(c) in glyphs for c in cjk_chars)
mpl.rcParams.update({"font.family": families, "font.sans-serif": families,
                     "axes.unicode_minus": False, "pdf.fonttype": 42,
                     "font.size": pt["map_label"], "text.color": sem["text_primary"]})
```

If a glyph is absent, choose an indexed font with the required characters. Check embedded subsets, selectable text, and minus signs in the final file.

### 4.7 Preserve the physical page

Select the preview branch first. After review use the final branch with a supported file extension.

```python
with mpl.rc_context({"savefig.bbox": None}):
    fig.canvas.draw()
    if preview:
        fig.savefig(preview_png, format="png", dpi=150, bbox_inches=None)
    else:
        fig.savefig(final_path, dpi=dpi, bbox_inches=None)
```

Check PNG dimensions against inches multiplied by DPI within one pixel. PDF resolution affects rasterized components only.

## §5 Runtime checks

Run as needed in the target interpreter. Use the last command only when Cartopy is installed.

```python
import inspect, mapclassify; print(inspect.signature(mapclassify.FisherJenks))
from matplotlib_scalebar.scalebar import ScaleBar; help(ScaleBar.__init__)
from cartopy.mpl.geoaxes import GeoAxes; help(GeoAxes.set_extent)
```
