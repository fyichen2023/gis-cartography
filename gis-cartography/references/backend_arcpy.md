# ArcPy cartography

## §1 Scope and version requirements

Choose this backend for ArcGIS Pro projects, editable layouts, Maplex labeling, and existing layer styles.
Exclude ArcMap-only systems and machines without a working Pro license.
Open a copy when a project must remain unchanged. Export to a new path.
Use the Pro Python distribution and its native DLL paths.

- Verify `env.arcpy.available`, `version`, `launcher`, and `license` before opening a project.
- Use the Pro Python Command Prompt when the account needs its environment settings.
- Use `arcpy.mp` and CIM V3. Exclude ArcMap's `arcpy.mapping`, MXD workflows, and CIM V2 writes.
- Pass a project path in a standalone process. Reserve `"CURRENT"` for an active Pro session.
- Pro 3.0.1 lacks `ArcGISProject.createLayout`. Use an existing layout or import a PAGX there.
- On 3.0.1, edit a legend through its layout definition. The legend element lacks an independent CIM getter.
- Consult the corresponding 3.x [Esri CIM specification](https://github.com/Esri/cim-spec) and verify actual object properties.
- Update only the target nodes. Fetch a new definition after another edit to avoid overwriting recent changes.

## §2 Read the design tokens

Supply the directory of this guide as `refs`, the current inspection report as `probe_path`, a `medium`, and a sequential `palette`.
Choose `k` after removing empty classes. Confirm that the [design tokens](../assets/design_tokens.json) contain that class count.

```python
import json, arcpy, arcpy.cim
from pathlib import Path
read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
tokens = read(Path(refs) / "../assets/design_tokens.json")
env = read(probe_path)["env"]
page = tokens["canvas_presets"][medium]
mm, dpi, pt = page["size_mm"], page["dpi"], page["font_pt"]
width, height = mm["width"], mm["height"]
colors = tokens["palettes"]["sequential"][palette][str(k)]
semantic = tokens["palettes"]["semantic"]
latin, cjk = (env["fonts"][key] for key in ("latin_sans", "cjk_sans"))
if not (latin and cjk):
    raise ValueError("Check the required Windows fonts and character coverage")
def rgba(h, alpha=1.0):
    return [*bytes.fromhex(h.lstrip("#")), round(100 * alpha)]
```

Check the detected host fonts against the actual characters and embedding permissions.
The fourth ArcGIS RGB component is opacity on a scale of 0 to 100. Convert the 0 to 1 alpha once.
For diverging values use `tokens["palettes"]["diverging"][palette][str(k)]` directly in ascending data order.

## §3 Common failures and compatibility

| Symptom | Cause | Prevention |
| --- | --- | --- |
| Color changes vanish after import | A PAGX introduced a map with the same name | Start at the intended frame and verify the map URI |
| Only a small region appears or features have cyan outlines | A selection controls the extent | Inspect selections and pass `selection_only=False` for the full layer |
| A visible layer exports blank | Broken source, hidden parent, scale range, or query | Check `isBroken`, group visibility, scale limits, and filters |
| End classes shift | Changing the field or count recalculated breaks | Set the field and count before writing bounds, labels, and colors |
| Relief almost disappears | Fractional alpha passed as a percentage | Convert with `rgba` and check for another layer opacity setting |
| Legend title remains hidden | The visibility flag is off | Set both title fields and check text overflow |
| Glyphs vanish on another account | Per-user fonts or embedding restrictions | Test the rendering account and inspect the PDF font list |
| A later export stalls or looks stale | Viewer or project retains a file lock | Use fresh paths and release cursors and derived objects |
| PDF colors change or text is rasterized | Incompatible color management or full-page rasterization | Check sRGB, embed the profile, and disable full-page image output |

## §4 Independent examples

Use each fragment only for the relevant operation. Supply names, paths, limits, and text for the current project.
Single-element unpacking requires unique matches. Inspect object names if a lookup fails.

### 1. Open a project, layout, and layer file independently

Set `pagx_path` to an empty value when reusing a layout. Import a template into a project copy only once.

```python
project = arcpy.mp.ArcGISProject(str(aprx_path))
if pagx_path:
    project.importDocument(str(pagx_path), reuse_existing_maps=False)
layout, = [x for x in project.listLayouts() if x.name == layout_name]
frames = layout.listElements("MAPFRAME_ELEMENT")
frame, = [x for x in frames if x.name == frame_name]
target_map = frame.map
if lyrx_path:
    source = arcpy.mp.LayerFile(str(lyrx_path))
    added = target_map.addLayer(source, "TOP")
    if any(x.isBroken for x in added):
        raise ValueError("The layer file references a missing source")
```

Check any data connections in the layer file. When borrowing only the style, map fields and use `ApplySymbologyFromLayer`.
Use `update_symbology="MAINTAIN"` to preserve planned breaks and verify the result. Use `saveACopy` for editable delivery.

### 2. Check selections and frame the full layer

Use this only when the intended scope is the full filtered layer. Preserve intentional user selections.

```python
if layer.isBroken or not layer.isFeatureLayer:
    raise ValueError("Expected a feature layer with a valid source")
if layer.getSelectionSet():
    arcpy.management.SelectLayerByAttribute(layer, "CLEAR_SELECTION")
if layer.getSelectionSet():
    raise RuntimeError("Could not clear the selection")
extent = frame.getLayerExtent(layer, selection_only=False, symbolized_extent=True)
frame.camera.setExtent(extent)
```

Check other visible layers for selections. After changing projection, compute a new extent in the map's coordinates.

### 3. Edit a polygon fill through the CIM

This example targets one enabled solid fill in a simple polygon symbol. Keep strokes and textures intact.

```python
definition = layer.getDefinition("V3")
renderer = definition.renderer
if type(renderer).__name__ != "CIMSimpleRenderer":
    raise TypeError("Expected a simple renderer")
parts = renderer.symbol.symbol.symbolLayers
fill, = [x for x in parts if type(x).__name__ == "CIMSolidFill" and x.enable]
color = arcpy.cim.CreateCIMObjectFromClassName("CIMRGBColor", "V3")
color.values = rgba(semantic["basemap_land"])
fill.color = color
layer.setDefinition(definition)
```

### 4. Set class breaks and legend labels

Include the first lower limit and all upper limits in `edges`. Include the minimum in the first class. Use `(a, b]` thereafter.

```python
sym = layer.symbology
sym.updateRenderer("GraduatedColorsRenderer")
r = sym.renderer
r.classificationField = field
r.breakCount = len(colors)
if len(r.classBreaks) != len(labels) or len(labels) != len(edges)-1:
    raise ValueError("Check the class, break and label counts")
if len(colors) != len(labels) or any(a >= b for a, b in zip(edges, edges[1:])):
    raise ValueError("Check repeated breaks and empty classes")
r.lowerBound = edges[0]
for item, top, text, h in zip(r.classBreaks, edges[1:], labels, colors):
    item.upperBound = top
    item.label = text
    item.symbol.color = {"RGB": rgba(h)}
layer.symbology = sym
```

Writing upper bounds switches to manual intervals. Read the values and endpoint colors back. Add a missing-data key separately.

### 5. Add a light halo to dynamic labels

Apply only where crossing lines, imagery, or relief obscure text. Stored annotation features require separate treatment.

```python
definition = layer.getDefinition("V3")
label, = [x for x in definition.labelClasses if x.name == class_name]
text = label.textSymbol.symbol
text.fontFamilyName, text.height = cjk, pt["map_label"]
make = arcpy.cim.CreateCIMObjectFromClassName
rgb = make("CIMRGBColor", "V3")
rgb.values = rgba(semantic["halo_light"])
fill = make("CIMSolidFill", "V3")
fill.color, fill.enable = rgb, True
halo = make("CIMPolygonSymbol", "V3")
halo.symbolLayers = [fill]
text.haloSymbol, text.haloSize = halo, page["halo_pt"]
definition.labelVisibility = label.visibility = True
layer.setDefinition(definition)
```

### 6. Set a legend title through its layout

This targets a top-level legend. For a nested legend traverse the group's elements and verify its map frame.

```python
doc = layout.getDefinition("V3")
leg, = [e for e in doc.elements if type(e).__name__ == "CIMLegend"
        and e.name == legend_name]
leg.title, leg.showTitle = metric_and_unit, True
symbol = leg.titleSymbol.symbol
symbol.fontFamilyName = cjk
symbol.height = pt["legend_title"]
layout.setDefinition(doc)
```

### 7. Preserve page size and color settings

Check the layout's `pageUnits`, `pageWidth`, and `pageHeight` against the preset in millimeters.
Run only the PNG branch for the preview.

```python
if preview:
    layout.exportToPNG(str(png_path), resolution=150,
                       color_mode="32-BIT_WITH_ALPHA", transparent_background=False,
                       embed_color_profile=True, clip_to_elements=False)
else:
    layout.exportToPDF(str(pdf_path), resolution=dpi, image_quality="BEST",
                       image_compression="DEFLATE", embed_fonts=True,
                       output_as_image=False, embed_color_profile=True,
                       clip_to_elements=False)
```

Use the preset DPI for final PNG output. PDF resolution controls raster content. Embedding a profile alone does not convert color spaces.
On Pro 3.4 and later check `Layout.export` and the relevant format object first. The older methods above support Pro 3.0.1.

## §5 Runtime checks

Run these in Pro Python to verify the installation, renderer type, and export parameters.

```python
print(arcpy.GetInstallInfo()["Version"], arcpy.ProductInfo())
print(type(layer.getDefinition("V3").renderer), dir(layer.getDefinition("V3").renderer))
help(layout.exportToPDF)
```
