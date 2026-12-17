# GIS Cartography

[English](#english) · [简体中文](#简体中文) · [References / 参考文献](#references) · [MIT](LICENSE)

## English

A skill for agents that create and review static thematic maps. Use it for a study area figure, a district-level choropleth, a terrain map, or a set of maps that share a legend and class breaks.

The agent checks the data and installed software, chooses one rendering backend, writes a script for the task, and reviews a PNG preview before exporting. The included Python inspector reports on the environment and data. The agent assembles and runs the rendering script separately.

### Install in Codex

Ask Codex to install the skill from this repository.

```text
Use $skill-installer to install gis-cartography from https://github.com/fyichen2023/gis-cartography/tree/main/gis-cartography
```

For a manual installation, copy the entire [gis-cartography](gis-cartography/) folder into your agent's skills directory. Keep the folder name and internal structure. You can also point the agent at [SKILL.md](gis-cartography/SKILL.md). If you redistribute the skill, keep the [license](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md) with it.

### Try a map

> Use $gis-cartography to make an 85 mm journal figure from my district polygons. Map population density for the census year, check the area units, and distinguish missing values from zero. Show a preview, then deliver a PDF, the script, and the class breaks.

For review only, supply an existing image, its intended size, and the caption. The [review rubric](gis-cartography/references/visual_review_rubric.md) defines 12 required corrections and 12 quality checks. A review returns issue IDs or a one-line pass. Map production allows at most two visual reviews.

### Inspect data and software

Run either command from the repository root. Replace the sample paths with your files.

```sh
python gis-cartography/scripts/inspect_env_and_data.py --env-only
python gis-cartography/scripts/inspect_env_and_data.py --inputs "areas.gpkg" "elevation.tif"
```

The Python 3 controller uses the standard library. Vector inspection uses GeoPandas and a compatible reader. Raster inspection uses NumPy with Rasterio or GDAL. Use pyproj for transformed bounds. Supported inputs include SHP, GPKG, GeoJSON, FGB, TIFF, and IMG.

Each run prints a fresh JSON object to standard output. It does not install packages, write to input datasets, save the report, or change the skill's defaults. Keep a private copy outside the repository if useful. Reuse it within one task while the environment and data stay unchanged. Recheck when either changes. For reproducible publication, archive the script, the selected versions, and the final breaks with the project.

Only inspect trusted local environments and projects. The inspector starts interpreters, imports packages, and respects R startup settings. On Windows it may start the default WSL distribution and check GIS environments there. Reports can reveal local paths, geographic extents, field names, and category values. Review them before sharing.

### Select a backend

| Guide | Suitable use | Requirements to check |
| --- | --- | --- |
| [ArcPy](gis-cartography/references/backend_arcpy.md) | Editable Pro projects, layouts, and CIM symbols | Licensed ArcGIS Pro 3.x and its Python environment |
| [PyQGIS](gis-cartography/references/backend_pyqgis.md) | QGIS layouts, styles, and atlases | QGIS Python bindings, providers, and Qt version |
| [R](gis-cartography/references/backend_r.md) | Journal figures, shared legends, and rapid thematic maps | sf with ggplot2, or tmap v4. Check terra and tidyterra for grids |
| [Matplotlib](gis-cartography/references/backend_matplotlib.md) | Batch maps, vector and raster overlays, custom panels | GeoPandas or Rasterio as needed. GeoAxes requires Cartopy |

Only the selected backend needs to be usable. For nonstandard installations, set `GIS_ARCPY_LAUNCHER`, `GIS_PYQGIS_LAUNCHER`, or `GIS_R_LAUNCHER` to a local executable or launcher path without command-line arguments. These preferences stay in your environment. Check the interpreter and fonts actually selected in the report.

For design decisions see the [cartographic principles](gis-cartography/references/carto_principles.md) and [design tokens](gis-cartography/assets/design_tokens.json). The presets cover journal columns, reports, slides, and posters. Adapt them to the publisher's requirements.

## 简体中文

GIS Cartography 是一套供智能体制作和审查静态专题地图的技能，适用于科研论文研究区图、分级统计图、地形图，以及需要共用图例和分级断点的系列地图。

智能体先检查地理数据和本机软件，再选择一个制图后端，针对当前任务编写脚本。正式导出前先生成 PNG 预览并审图。随附的 Python 脚本负责检查环境和数据，制图脚本由智能体另行编写并运行。

### 安装到 Codex

在 Codex 中发送以下指令即可安装公开版。

```text
请使用 $skill-installer 安装 https://github.com/fyichen2023/gis-cartography/tree/main/gis-cartography 中的 gis-cartography 技能。
```

手动安装时，将整个 [gis-cartography](gis-cartography/) 文件夹复制到智能体的技能目录，保留目录名和内部结构。也可以让智能体直接读取 [SKILL.md](gis-cartography/SKILL.md)。再分发时请保留[许可证](LICENSE)和[第三方声明](THIRD_PARTY_NOTICES.md)。

### 使用示例

> 用 $gis-cartography 将我提供的区县面数据制成一幅 85 mm 宽的期刊单栏图，展示普查年份的人口密度。先核对面积单位，区分缺测和零值。生成预览并审图后，交付 PDF、复现脚本和分级断点。

仅需审图时，提供地图、目标尺寸和图注即可。[视觉审查标准](gis-cartography/references/visual_review_rubric.md)包含 12 项必须修正的问题和 12 项质量检查。审图只返回问题编号或一行通过结论。制图过程最多审查两轮。

### 检查数据与本机环境

在仓库根目录运行以下任一命令。第二条命令中的文件名需替换为实际数据路径。

```sh
python gis-cartography/scripts/inspect_env_and_data.py --env-only
python gis-cartography/scripts/inspect_env_and_data.py --inputs "区县.gpkg" "高程.tif"
```

主程序以 Python 3 标准库为基础。矢量检查需要 GeoPandas 和兼容的读取组件，栅格检查需要 NumPy 及 Rasterio 或 GDAL。计算经纬度范围时需要 pyproj。支持 SHP、GPKG、GeoJSON、FGB、TIFF 和 IMG。

**每次运行都会重新探测。** 脚本将单个 JSON 对象写到标准输出，不安装软件包、不修改输入数据、不自动保存报告，也不把首次运行结果写回技能。可将报告保存在仓库外的私人目录。同一任务中，环境和输入不变时可复用报告。软件、字体或数据有变化时重新检查。论文复现所需的脚本、软件版本和实际断点建议随项目归档。

请在可信的本地环境和项目中运行。脚本会启动解释器、导入软件包，并读取 R 的正常启动配置。Windows 下还可能启动默认 WSL 发行版，检查其中的地理制图环境。报告可能包含本机路径、地理范围、字段名和分类值，分享前请先检查。

### 选择制图后端

| 后端手册 | 适用任务 | 运行条件 |
| --- | --- | --- |
| [ArcPy](gis-cartography/references/backend_arcpy.md) | 保留 Pro 工程、布局与 CIM 符号 | 有效的 ArcGIS Pro 3.x 授权和配套 Python 环境 |
| [PyQGIS](gis-cartography/references/backend_pyqgis.md) | QGIS 布局、样式与地图集 | 检查 QGIS Python 接口、数据提供程序和 Qt 版本 |
| [R](gis-cartography/references/backend_r.md) | 论文插图、共用图例、快速专题制图 | sf 与 ggplot2，或 tmap v4。栅格任务另查 terra 和 tidyterra |
| [Matplotlib](gis-cartography/references/backend_matplotlib.md) | 批量出图、矢栅叠加、精细排版 | 按需使用 GeoPandas、Rasterio，使用 GeoAxes 时需要 Cartopy |

只需具备所选后端的运行条件。非标准安装位置可通过本机环境变量 `GIS_ARCPY_LAUNCHER`、`GIS_PYQGIS_LAUNCHER` 或 `GIS_R_LAUNCHER` 指定启动程序路径，路径中不附带命令行参数。运行后核对实际选用的解释器和字体。

[制图原则](gis-cartography/references/carto_principles.md)说明地图类型、投影、分级和版式的选择依据。[设计参数](gis-cartography/assets/design_tokens.json)提供期刊单栏、双栏、报告、幻灯片和海报预设。投稿时以目标期刊要求为准。

## References

### Cartography books / 制图学参考书目

The following books informed the design guidance. The numerical presets and review thresholds are project defaults. The books are not included.

本项目参考以下著作整理制图方法。具体画幅、字号和审图阈值为项目预设。仓库不包含参考书原文。

1. Brewer, C. A. (2016). *Designing Better Maps: A Guide for GIS Users* (2nd ed.). Esri Press. ISBN 978-1-58948-440-5 (print), 978-1-58948-437-5 (electronic).
2. Peterson, G. N. (2009). [*GIS Cartography: A Guide to Effective Map Design*](https://doi.org/10.1201/9781420082142). CRC Press. ISBN 978-1-4200-8213-5.
3. Slocum, T. A., McMaster, R. B., Kessler, F. C., & Howard, H. H. (2022). [*Thematic Cartography and Geovisualization*](https://doi.org/10.1201/9781003150527) (4th ed.). CRC Press. ISBN 978-1-000-63107-4 (electronic).

### Color and software / 色带与软件参考资料

- [ColorBrewer](https://colorbrewer2.org/) · [Okabe and Ito, Color Universal Design](https://jfly.uni-koeln.de/color/) · [viridis](https://github.com/BIDS/colormap) · [cividis](https://doi.org/10.1371/journal.pone.0199239) · [Crameri, Scientific colour maps](https://doi.org/10.5281/zenodo.8409685)
- [ArcPy mapping](https://pro.arcgis.com/en/pro-app/latest/arcpy/mapping/introduction-to-arcpy-mp.htm) · [Esri CIM](https://github.com/Esri/cim-spec) · [PyQGIS developer cookbook](https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/)
- [sf](https://r-spatial.github.io/sf/) · [terra](https://rspatial.github.io/terra/) · [ggplot2](https://ggplot2.tidyverse.org/) · [tmap](https://r-tmap.github.io/tmap/)
- [Matplotlib](https://matplotlib.org/stable/) · [GeoPandas](https://geopandas.org/) · [Rasterio](https://rasterio.readthedocs.io/) · [Cartopy](https://cartopy.readthedocs.io/)

## License / 许可

Original code and documentation are available under the [MIT License](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md) for palette credits and redistribution terms. GIS software, fonts, and map data are obtained separately.

本项目原创代码和文档采用 [MIT 许可证](LICENSE)。第三方色带的署名和再分发条件见[第三方声明](THIRD_PARTY_NOTICES.md)。GIS 软件、字体及地图数据由使用者另行获取，遵循各自的许可。

This product includes color specifications and designs developed by Cynthia Brewer (http://colorbrewer.org/).
