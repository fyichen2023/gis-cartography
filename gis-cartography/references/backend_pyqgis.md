# Static maps with PyQGIS

## §1 Scope and version requirements

Choose this backend for existing QGIS projects, QML styles, QPT layouts, and atlas export. First check that the required data providers, licensed fonts, and QGIS runtime are accessible. Exclude workflows that must preserve another product's native project, renderer, or layout without conversion.
Use `QgsPrintLayout` and `QgsLayoutExporter`. Avoid `QgsComposition` and the legacy Composer API.

Check the QGIS, Python, and Qt versions in `env.pyqgis`. On Windows start with `env.pyqgis.launcher`, which may point to a batch file. The launcher sets DLL paths, Qt plugins, Python modules, and `QGIS_PREFIX_PATH`. A bare interpreter may miss them. Check `available`, `version`, `qt_major`, and `prefix` on the target system.
QGIS 3.x commonly uses Qt 5. QGIS 4.0 and 4.2 use Qt 6. Check the actual binding before choosing enum names.
Import Qt classes from `qgis.PyQt`. Avoid mixing independent PyQt5 and PyQt6 installations.
Prefer scoped enums and fall back to the class on older bindings. A missing attribute in a default argument can raise before `getattr` runs.

```python
from qgis.PyQt.QtCore import Qt, qVersion
from qgis.core import Qgis, QgsLayoutExporter
major = int(qVersion().split(".")[0])
if major not in (5, 6):
    raise RuntimeError(qVersion())
align = getattr(Qt, "AlignmentFlag", Qt).AlignLeft
result_enum = getattr(QgsLayoutExporter, "ExportResult", QgsLayoutExporter)
success = result_enum.Success
print(Qgis.QGIS_VERSION, qVersion(), align, success)
```

## §2 Read the design tokens

Pass this guide's directory as `refs`, the inspection report as `probe_path`, the medium as `preset`, and a sequential `palette`. Use `k` for the number of valid classes in the [design tokens](../assets/design_tokens.json).
```python
import json
from pathlib import Path
from qgis.PyQt.QtGui import QColor, QFont
tokens = json.loads((Path(refs) / "../assets/design_tokens.json").read_text("utf-8"))
env = json.loads(Path(probe_path).read_text("utf-8"))["env"]
page = tokens["canvas_presets"][preset]
w, h = (page["size_mm"][a] for a in ("width", "height"))
dpi, pt = page["dpi"], page["font_pt"]
colors = tokens["palettes"]["sequential"][palette][str(k)]
family = env["fonts"]["cjk_sans"]
if not family or len(colors) != k:
    raise ValueError("Check the font and class colors")
font = QFont(family)
font.setPointSizeF(pt["map_label"])
```

Create the font after application initialization. Use the host's `latin_sans` for Latin-only work and verify all required glyphs. For diverging data use the ordered HEX arrays under `palettes.diverging`. Verify the center and legend direction.

## §3 Common failures and compatibility

| Symptom | Cause | Prevention |
| --- | --- | --- |
| Missing glyphs in a headless job | Forcing offscreen on Windows can leave the font database empty | Keep the native platform where possible. Check QFontInfo and a text sample |
| Template still shows the previous map | Map theme or style snapshots override the layer list | Unlink the theme and clear unwanted overrides before setLayers |
| Empty map or features in one corner | Source extent in degrees and frame in meters | Transform the bounding box with the project context before zoomToExtent |
| Visible items vanish on export | Hidden ancestors, export exclusions, or data-defined overrides | Inspect parents, visibility, export flags, and expressions |
| Legend contains only basemap layers | Stale frame link or copied layer tree | Relink the frame and rebuild the thematic tree |
| QML changes have no effect | Field names or map cache are stale | Check renderer fields, repaint, and refresh the map |
| PDF effects change or disappear | Forced vectors conflict with blending | Compare with PNG and permit localized rasterization where needed |
| Successful exports are reported as failures | A zero result is treated as false | Resolve the enum and compare explicitly with Success |
| Export takes too long | Remote tiles or services are unresponsive | Verify remote dependencies or use authorized local files |

## §4 Independent examples

Provide names and objects for each operation. Edit in-memory copies of projects, styles, and templates.

### 4.1 Initialize a standalone application and check providers

Initialize once in a standalone process. Reuse the active application in the desktop console. Configure the Qt platform before imports if needed.
```python
from qgis.core import QgsApplication, QgsProviderRegistry
QgsApplication.setPrefixPath(prefix, True)
app = QgsApplication([], False)
app.initQgis()
loaded = set(QgsProviderRegistry.instance().providerList())
missing = set(required_providers) - loaded
if missing:
    raise RuntimeError(sorted(missing))
```

Use the detected prefix. Vector files generally need ogr and rasters need gdal. In a standalone script release layouts, projects, and layers in a finally block before `app.exitQgis()`.

### 4.2 Read a QPT and check the page

Open the template after the project has valid layers. Its original IDs may be stale. The XML return type depends on Qt. Even a failure tuple can evaluate as true.
```python
from qgis.PyQt.QtXml import QDomDocument
from qgis.core import QgsPrintLayout, QgsReadWriteContext, QgsPathResolver
from qgis.core import QgsLayoutSize, Qgis
doc = QDomDocument()
parsed = doc.setContent(Path(qpt).read_bytes())
valid = parsed[0] if isinstance(parsed, tuple) else bool(parsed)
if not valid or doc.documentElement().isNull():
    raise ValueError(qpt)
ctx = QgsReadWriteContext()
ctx.setPathResolver(QgsPathResolver(str(Path(qpt).resolve())))
layout = QgsPrintLayout(project)
layout.initializeDefaults()
items, ok = layout.loadFromTemplate(doc, ctx)
if not ok or not layout.pageCollection().pageCount():
    raise ValueError("The layout template contains no valid page")
size = QgsLayoutSize(w, h, Qgis.LayoutUnit.Millimeters)
layout.pageCollection().page(0).setPageSize(size)
```

Changing page size does not reflow the items. Recheck margins, positions, and each item type using unique IDs with `layout.itemById`.

### 4.3 Load a QML style and control relief opacity

Supply the target `layer` and a separate hillshade raster `shade`. Check the style's fields and scale limits.
```python
if not Path(qml).is_file():
    raise FileNotFoundError(qml)
message, ok = layer.loadNamedStyle(str(qml))
if not ok:
    raise ValueError(message)
layer.triggerRepaint()
limits = tokens["classification_defaults"]["basemap"]["hillshade_opacity"]
alpha = sum(limits) / len(limits)
shade.renderer().setOpacity(alpha)
shade.triggerRepaint()
```

### 4.4 Assign polygon symbols to checked breaks

Include both extremes in `edges`. Supply display text in `labels`. Choose this renderer or the one from QML. Use a separate rule for missing values.
```python
from qgis.core import QgsGraduatedSymbolRenderer, QgsRendererRange
if len(edges) != len(colors) + 1 or len(labels) != len(colors):
    raise ValueError("Break, label and color counts disagree")
if layer.fields().indexOf(field) < 0:
    raise KeyError(field)
ranges = []
for i, value in enumerate(colors):
    lo, hi = edges[i:i+2]
    if not lo < hi:
        raise ValueError("Breaks must increase")
    symbol = base_fill.clone()
    symbol.setColor(QColor(value))
    ranges.append(QgsRendererRange(lo, hi, symbol, labels[i]))
renderer = QgsGraduatedSymbolRenderer(field, ranges)
layer.setRenderer(renderer)
layer.triggerRepaint()
```

Set the outline in `base_fill`. At a shared break test that `renderer.rangeForValue(b)` selects the earlier class. Use explicit inequality rules if a boundary test fails.

### 4.5 Set the map frame, extent, and visibility

Pass `layers` from top to bottom and use `main` to determine the extent. Expand zero-width bounds at the target scale and split antimeridian crossings first.
```python
from qgis.core import QgsCoordinateTransform
if not layers or not target.isValid() or not main.crs().isValid():
    raise ValueError("Check the layers and CRS")
tx = QgsCoordinateTransform(main.crs(), target, project.transformContext())
box = tx.transformBoundingBox(main.extent())
if box.isEmpty():
    raise ValueError("Empty map extent")
frame.setCrs(target)
frame.setFollowVisibilityPreset(False)
frame.setLayerStyleOverrides({})
frame.setLayers(layers)
frame.setKeepLayerSet(True)
if hasattr(frame, "setVisibility"):
    frame.setVisibility(True)
else:
    frame.setVisible(True)
frame.setExcludeFromExports(False)
frame.zoomToExtent(box)
frame.invalidateCache()
frame.refresh()
```

Use `item.setVisible(True)` for ordinary graphics items. Prefer the layout-specific `setVisibility(True)` when available to respect group visibility.

### 4.6 Link the legend and exclude the basemap

Rebuild only a disposable legend tree. Preserve intentional group names and hierarchy in existing layouts.
```python
legend.setLinkedMap(frame)
legend.setVisibility(True)
legend.setExcludeFromExports(False)
legend.setTitle(metric_with_unit)
legend.setTitleAlignment(align)
legend.setAutoUpdateModel(False)
root = legend.model().rootGroup()
root.removeAllChildren()
for layer in thematic_layers:
    root.addLayer(layer)
legend.updateLegend()
legend.refresh()
```

### 4.7 Export a preview or final page

Select only the current stage. Check font availability and permissions before PDF export. Outlined text loses searchability.
```python
exporter = QgsLayoutExporter(layout)
layout.refresh()
if preview:
    cfg = QgsLayoutExporter.ImageExportSettings()
    cfg.dpi = 150
    result = exporter.exportToImage(str(png_path), cfg)
else:
    cfg = QgsLayoutExporter.PdfExportSettings()
    cfg.dpi = dpi
    cfg.rasterizeWholeImage = False
    cfg.forceVectorOutput = safe_vector_effects
    cfg.textRenderFormat = Qgis.TextRenderFormat.AlwaysOutlines
    result = exporter.exportToPdf(str(pdf_path), cfg)
if result != success:
    raise RuntimeError((result, exporter.errorFile()))
```

## §5 Runtime checks

Inspect local enum names, template results, and PDF options before changing calls.
```python
print(Qgis.QGIS_VERSION, qVersion(), dir(QgsLayoutExporter.ExportResult))
help(QgsPrintLayout.loadFromTemplate)
print(dir(QgsLayoutExporter.PdfExportSettings()))
```
