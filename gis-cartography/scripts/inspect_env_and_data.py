#!/usr/bin/env python3
"""Read-only cartography diagnostics. Stdlib controller, isolated GIS workers."""
import argparse
import concurrent.futures
import importlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from collections import Counter

HERE = Path(__file__).resolve()
WINDOWS = os.name == "nt"
STACK = "matplotlib geopandas cartopy rasterio pyogrio mapclassify matplotlib_scalebar".split()
R_PKGS = "sf terra ggplot2 tmap tidyterra ggspatial classInt".split()
R_EXTRAS = "jsonlite systemfonts ragg showtext svglite".split()
VECTORS = {".shp", ".gpkg", ".geojson", ".fgb"}
RASTERS = {".tif", ".tiff", ".img"}
FONT_KEYS = ("latin_sans", "latin_serif", "cjk_sans", "cjk_serif")


def failure(e):
    return {"available": False, "reason": str(e).strip()[-600:] or type(e).__name__}


def guarded(func, *args):
    try:
        return func(*args)
    except Exception as exc:
        return failure(exc)


def output(obj):
    print(json.dumps(obj, ensure_ascii=True, allow_nan=False, indent=2))


def wsl_path(path):
    p = Path(path).absolute()
    if not WINDOWS or len(p.drive) != 2:
        raise ValueError("WSL requires a mounted drive")
    return "/mnt/" + p.drive[0].lower() + p.as_posix()[2:]


def child(exe, task, inputs=None, wsl=False):
    script = wsl_path(HERE) if wsl else str(HERE)
    args = (["wsl.exe", "--exec"] if wsl else []) + [str(exe), "-B", script, "--worker", task]
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
    timeout = 1200 if inputs else (240 if task == "linux" else 100)
    proc = subprocess.run(args, capture_output=True, env=env, timeout=timeout,
                          input=json.dumps(inputs).encode("ascii"))
    marker = b"GIS_RESULT="
    if marker not in proc.stdout:
        data = proc.stderr or proc.stdout
        msg = data.decode("utf-16-le" if b"\0" in data else "utf8", "replace")
        raise RuntimeError(msg or f"{exe} exited with {proc.returncode}")
    result = json.loads(proc.stdout.rsplit(marker, 1)[1].splitlines()[0])
    if task == "python" and proc.stderr.strip():
        result["diagnostics"] = proc.stderr.decode("utf8", "replace").strip()[-600:]
    return result


def font_choices(mpl_only=False):
    tokens = json.loads((HERE.parents[1] / "assets/design_tokens.json").read_text("utf8"))
    stacks = tokens["typography_defaults"]["stacks"]
    system = {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux")
    families = set()
    if mpl_only:
        from matplotlib.font_manager import fontManager
        families.update(f.name for f in fontManager.ttflist if Path(f.fname).is_file())
    elif WINDOWS:
        import ctypes as ct
        from ctypes import wintypes as wt
        # LOGFONTW, DEFAULT_CHARSET. Enumerate installed families without substitution.
        callback = ct.WINFUNCTYPE(ct.c_int, ct.c_void_p, ct.c_void_p, wt.DWORD, wt.LPARAM)
        @callback
        def collect(ptr, metrics, typ, param):
            families.add(ct.wstring_at(ptr + 28))
            return 1
        gdi = ct.windll.gdi32
        gdi.CreateCompatibleDC.restype = wt.HDC
        dc = wt.HDC(gdi.CreateCompatibleDC(None))
        lf = (ct.c_ubyte * 92)()
        lf[23] = 1
        try:
            gdi.EnumFontFamiliesExW(dc, lf, collect, 0, 0)
        finally:
            gdi.DeleteDC(dc)
        for local, english in {"\u5fae\u8f6f\u96c5\u9ed1": "Microsoft YaHei", "\u5b8b\u4f53": "SimSun",
                               "\u9ed1\u4f53": "SimHei", "\u4eff\u5b8b": "FangSong",
                               "\u601d\u6e90\u9ed1\u4f53 SC": "Source Han Sans SC",
                               "\u601d\u6e90\u5b8b\u4f53 SC": "Source Han Serif SC"}.items():
            if local in families:
                families.add(english)
    elif shutil.which("fc-list"):
        names = subprocess.check_output(["fc-list", "--format=%{family}\n"], timeout=12)
        families.update(names.decode("utf8", "replace").replace(",", "\n").splitlines())
    elif not families:
        try:
            from matplotlib.font_manager import fontManager
            families.update(f.name for f in fontManager.ttflist if Path(f.fname).is_file())
        except ImportError:
            pass
    found = {name.casefold() for name in families}
    return {k: next((f for f in stacks[k][system] if f.casefold() in found), None)
            for k in FONT_KEYS}


def runtime():
    return {"executable": sys.executable, "version": platform.python_version()}


def raster_crs():
    from rasterio.crs import CRS
    codes = [4326, 8857]
    for code in codes:
        CRS.from_epsg(code)
    return dict(available=True, epsg=codes)


def python_stack():
    packages = {}
    for key in STACK:
        try:
            module = importlib.import_module(key)
            version = getattr(module, "__version__", None)
            if not version:
                from importlib.metadata import version as distribution_version
                version = distribution_version(key)
            packages[key] = {"available": True, "version": str(version)}
        except Exception as exc:
            packages[key] = failure(exc)
    mpl = packages["matplotlib"]["available"]
    result = dict(runtime(), packages=packages, system_fonts=guarded(font_choices),
                  fonts=guarded(font_choices, True) if mpl else dict.fromkeys(FONT_KEYS),
                  available=mpl)
    if packages["rasterio"]["available"]:
        result["raster_crs"] = guarded(raster_crs)
        prefix = Path(sys.prefix)
        db = prefix / "share/proj/proj.db"
        if (prefix / "conda-meta").is_dir() and db.is_file():
            # Simulate the Conda PROJ_DATA override only in an isolated process.
            result["raster_crs_with_prefix_proj"] = guarded(child, sys.executable, "prefix_crs")
    if not result["available"]:
        result["reason"] = packages["matplotlib"]["reason"]
    return result


def score(result):
    p = result.get("packages", {})
    return (bool(result.get("available")), sum(v["available"] for v in p.values()))


def linux_stack():
    # Import each candidate independently, even when another has more packages.
    home = Path.home()
    roots = [home / name for name in ("anaconda3", "miniconda3", "miniforge3", "mambaforge")]
    envs = [home / ".venv", *roots, *home.glob(".conda/envs/*"), *home.glob(".virtualenvs/*")]
    for root in roots:
        envs.extend(root.glob("envs/*"))
    def geospatial(root):
        return any((site / name).exists() for site in root.glob("lib/python*/site-packages")
                   for name in STACK[1:])
    candidates = sorted(p for p in set(envs) if (p / "bin/python").is_file() and geospatial(p))
    best = python_stack()
    environments = {}
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        jobs = {p: pool.submit(guarded, child, p / "bin/python", "python") for p in candidates}
        for p, job in jobs.items():
            item = job.result()
            item.setdefault("executable", str(p / "bin/python"))
            environments[p.name if p.name not in environments else str(p)] = item
            if score(item) > score(best):
                best = item
    return dict(best, distribution=os.getenv("WSL_DISTRO_NAME"), platform="wsl",
                environments=environments)


def choose_python():
    native = dict(guarded(child, sys.executable, "python"), platform="native")
    if WINDOWS and shutil.which("wsl.exe"):
        other = guarded(child, "python3", "linux", None, True)
        if score(other) > score(native):
            other["native"] = native
            return other
        native["wsl"] = other
    return native


def desktop_probe(name):
    if name == "arcpy":
        import arcpy
        info = arcpy.GetInstallInfo()
        return dict(available=True, python=runtime(), version=info["Version"],
                    install_dir=info.get("InstallDir"), license=arcpy.ProductInfo())
    from qgis.core import Qgis
    from qgis.PyQt.QtCore import qVersion
    return dict(available=True, python=runtime(), version=Qgis.QGIS_VERSION,
                prefix=os.getenv("QGIS_PREFIX_PATH"), qt_version=qVersion(),
                qt_major=int(qVersion().split(".")[0]))


def installations(kind):
    override = os.getenv("GIS_" + kind.upper() + "_LAUNCHER")
    if override:
        yield Path(override).expanduser()
    if kind == "r":
        yield shutil.which("Rscript")
    else:
        yield sys.executable
    if not WINDOWS:
        return
    import ctypes
    import string
    roots = []
    if os.getenv("ProgramFiles"):
        roots.append(Path(os.environ["ProgramFiles"]))
    if os.getenv("LOCALAPPDATA"):
        roots.append(Path(os.environ["LOCALAPPDATA"]) / "Programs")
    # Only inspect conventional locations on fixed local drives.
    drives = ctypes.windll.kernel32.GetLogicalDrives()
    for index, letter in enumerate(string.ascii_uppercase):
        drive = Path(letter + ":/")
        if drives & (1 << index) and ctypes.windll.kernel32.GetDriveTypeW(str(drive)) == 3:
            roots.extend((drive, drive / "Program Files"))
    for base in dict.fromkeys(roots):
        if kind == "arcpy":
            for sub in ["ArcGIS/Pro", "ArcGISPro"]:
                yield base / sub / "bin/Python/envs/arcgispro-py3/python.exe"
        elif kind == "pyqgis":
            for folder in sorted(base.glob("QGIS*"), reverse=True) + [base / "OSGeo4W"]:
                yield from folder.glob("bin/python-qgis*.bat")
        else:
            for pattern in ("R/R-*/bin/Rscript.exe", "R-*/bin/Rscript.exe"):
                yield from sorted(base.glob(pattern), reverse=True)


def probe_r(exe):
    # Respect normal .Renviron / .Rprofile library paths. Ignore unrelated startup output.
    code = r'''
emit <- function(...) {
  fields <- gsub("[\\r\\n\\t]", " ", enc2utf8(c(...)), perl=TRUE)
  cat(paste(c("GIS_R", fields), collapse="\t"), "\n", sep="")
}
emit("version", as.character(getRversion()))
for (lib in .libPaths()) emit("lib", lib)
for (p in c(PACKAGES)) {
  path <- find.package(p, quiet=TRUE)
  if (!length(path)) {
    emit(p, "missing", "not found in current .libPaths()")
  } else {
    tryCatch({
      loadNamespace(p)
      emit(p, "ok", as.character(packageVersion(p)), path[1])
    }, error=function(e) emit(p, "load_error", conditionMessage(e), path[1]))
  }
}
'''.replace("PACKAGES", ",".join(map(json.dumps, R_PKGS + R_EXTRAS)))
    run = subprocess.run([str(exe), "-"], input=code.encode(), capture_output=True, timeout=90)
    if run.returncode:
        raise RuntimeError(run.stderr.decode("utf8", "replace"))
    paths, packages, version = [], {}, None
    for line in run.stdout.decode("utf8", "replace").splitlines():
        if not line.startswith("GIS_R\t"):
            continue
        _, key, value, *rest = line.split("\t")
        if key == "lib":
            paths.append(value)
        elif key == "version":
            version = value
        else:
            packages[key] = dict(available=True, version=rest[0]) if value == "ok" else failure(rest[0])
            if len(rest) > 1:
                packages[key]["path"] = rest[1]
    if not version or not set(R_PKGS + R_EXTRAS).issubset(packages):
        return failure("Incomplete Rscript response; check startup configuration")
    tm = packages["tmap"].get("version")
    return dict(available=True, version=version, lib_paths=paths, startup="normal",
                packages={k: packages[k] for k in R_PKGS},
                extra_packages={k: packages[k] for k in R_EXTRAS},
                tmap_major=int(tm.split(".")[0]) if tm else None)


def find_runtime(kind):
    errors = []
    for path in dict.fromkeys(installations(kind)):
        if not path or not Path(path).is_file():
            continue
        info = guarded(probe_r, path) if kind == "r" else guarded(child, path, kind)
        if info.get("available"):
            return dict(info, launcher=str(path))
        errors.append(f"{path}: {info.get('reason')}")
    return failure(" | ".join(errors) or "No interpreter found")


def environment():
    env = {"os": platform.platform(), "current_python": runtime()}
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        jobs = {k: pool.submit(guarded, find_runtime, k) for k in ("arcpy", "pyqgis", "r")}
        env["python"] = guarded(choose_python)
        env.update({k: job.result() for k, job in jobs.items()})
    native = env["python"].get("native", env["python"])
    env["fonts"] = native.get("system_fonts") or guarded(font_choices)
    return env


def spatial(crs, bounds):
    box = list(map(float, bounds)) if bounds is not None else []
    valid = len(box) == 4 and all(map(math.isfinite, box))
    info = dict(crs=None, bbox=box if valid else None, aspect_ratio=None, bbox_wgs84=None)
    if valid and box[3] > box[1]:
        info["aspect_ratio"] = (box[2] - box[0]) / (box[3] - box[1])
    if not crs:
        info["crs_warning"] = "Unknown CRS; do not infer from bounds"
        return info
    try:
        from pyproj import CRS, Transformer
        ref = CRS.from_user_input(crs)
        unit = ref.axis_info[0].unit_name if ref.is_projected and ref.axis_info else None
        info["crs"] = dict(epsg=ref.to_epsg(), wkt=ref.to_wkt(),
                           is_geographic=ref.is_geographic, linear_unit=unit)
        if valid:
            tx = Transformer.from_crs(ref, 4326, always_xy=True)
            info["bbox_wgs84"] = list(tx.transform_bounds(*box, densify_pts=21, errcheck=True))
    except Exception as exc:
        info["crs_warning"] = str(exc)
        if not info["crs"]:
            info["crs"] = dict(wkt=crs.to_wkt() if hasattr(crs, "to_wkt") else str(crs),
                               epsg=crs.to_epsg() if hasattr(crs, "to_epsg") else None,
                               is_geographic=getattr(crs, "is_geographic", None),
                               linear_unit=getattr(crs, "linear_units", None))
    return info


def counts(n, total):
    return dict(non_null=n, null_fraction=(total-n)/total if total else None)


def numeric(chunks, total, limit=1000000):
    """Exact counts, extrema, mean and strict upper share. Uniform priority sample for quantiles."""
    import numpy as np
    rng = np.random.default_rng(0)
    sample = np.empty(0)
    keys = np.empty(0)
    n = 0
    lo, hi, summed = math.inf, -math.inf, 0.
    for block in chunks():
        a = block[np.isfinite(block)].astype("float64", copy=False)
        if not a.size:
            continue
        n += int(a.size)
        lo, hi = min(lo, float(a.min())), max(hi, float(a.max()))
        summed += float(a.sum())
        if n > limit:
            if not keys.size:
                keys = rng.random(sample.size)
            keys = np.concatenate([keys, rng.random(a.size)])
        sample = np.concatenate([sample, a])
        if n > limit and sample.size > limit * 2:
            idx = np.argpartition(keys, limit-1)[:limit]
            sample, keys = sample[idx], keys[idx]
    if sample.size > limit:
        sample = sample[np.argpartition(keys, limit-1)[:limit]]
    percentiles = [1, 5, 25, 50, 75, 95, 99]
    stats = dict(counts(n, total), type="numeric", quantile_sample_size=int(sample.size),
                 min=None, max=None, mean=None, above_mean_share=None, extreme_outlier=None)
    stats.update({f"P{q}": None for q in percentiles})
    if not n:
        return stats
    mean = summed/n
    if n > limit:
        above = sum(int(np.count_nonzero((a > mean) & np.isfinite(a))) for a in chunks())
    else:
        above = int(np.count_nonzero(sample > mean))
    stats.update(zip([f"P{q}" for q in percentiles], np.percentile(sample, percentiles).tolist()))
    spread = 3 * (stats["P75"] - stats["P25"])
    return dict(stats, min=lo, max=hi, mean=mean, above_mean_share=above/n,
                extreme_outlier=lo < stats["P25"]-spread or hi > stats["P75"]+spread)


def vector(path):
    import geopandas as gpd
    import pandas as pd
    layers = [None]
    if path.suffix.lower() == ".gpkg":
        try:
            import pyogrio
            layers = [row[0] for row in pyogrio.list_layers(path) if row[1] is not None]
        except ImportError:
            import fiona
            layers = fiona.listlayers(path)
    def inspect(name):
        frame = gpd.read_file(path, **({"layer": name} if name is not None else {}))
        result = spatial(frame.crs, frame.total_bounds)
        fields = {}
        for k, series in frame.items():
            if k == frame.geometry.name:
                continue
            if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series):
                a = series.to_numpy(dtype=float, na_value=float("nan"))
                fields[k] = numeric(lambda: (a,), len(frame), max(1, len(frame)))
            else:
                freq = Counter(str(v) for v in series.dropna())
                fields[k] = dict(counts(sum(freq.values()), len(frame)), type="categorical",
                                 unique_count=len(freq), top=freq.most_common(10))
        return dict(result, name=name or path.stem, feature_count=len(frame),
                    geometry_types=frame.geom_type.dropna().unique().tolist(), fields=fields)
    records = [dict(guarded(inspect, name), layer=name or path.stem) for name in layers]
    if not any("feature_count" in r for r in records):
        raise ValueError(str(records) if records else "No spatial layers")
    return dict(kind="vector", layers=records)


def raster(path):
    import numpy as np
    try:
        import rasterio
        from rasterio.windows import Window
    except ImportError:
        from osgeo import gdal
        src = gdal.Open(str(path), gdal.GA_ReadOnly)
        if src is None:
            raise ValueError("GDAL could not open raster")
        w, h, count = src.RasterXSize, src.RasterYSize, src.RasterCount
        gt = src.GetGeoTransform()
        xy = [gdal.ApplyGeoTransform(gt, x, y) for x in (0,w) for y in (0,h)]
        xs, ys = zip(*xy)
        info = spatial(src.GetProjection(), [min(xs), min(ys), max(xs), max(ys)])
        res = [math.hypot(gt[1], gt[4]), math.hypot(gt[2], gt[5])]
        def read(i, x, y, width, height):
            band = src.GetRasterBand(i)
            return np.ma.array(band.ReadAsArray(x,y,width,height),
                               mask=band.GetMaskBand().ReadAsArray(x,y,width,height) == 0)
        nodata = [src.GetRasterBand(i+1).GetNoDataValue() for i in range(count)]
    else:
        src = rasterio.open(path, "r")
        w, h, count = src.width, src.height, src.count
        info, res, nodata = spatial(src.crs, src.bounds), src.res, src.nodatavals
        def read(i, x, y, width, height):
            return src.read(i, window=Window(x, y, width, height), masked=True)
    try:
        bands = []
        for i, nd in enumerate(nodata, 1):
            def chunks():
                for y in range(0, h, 1024):
                    for x in range(0, w, 1024):
                        block = read(i,x,y,min(1024,w-x),min(1024,h-y))
                        if np.iscomplexobj(block):
                            raise ValueError("Choose magnitude or phase for complex rasters")
                        yield block.compressed()
            stats = numeric(chunks, w*h)
            bands.append(dict(stats, band=i, nodata=nd if nd is None or math.isfinite(nd) else str(nd)))
        return dict(info, kind="raster", rows=h, columns=w, pixel_size=res, band_count=count, bands=bands)
    finally:
        if hasattr(src, "close"):
            src.close()


def dataset(path):
    p = Path(path)
    ext = p.suffix.lower()
    if ext not in VECTORS | RASTERS:
        raise ValueError("Unsupported file extension")
    if not p.is_file():
        raise FileNotFoundError(path)
    result = (vector if ext in VECTORS else raster)(p)
    # A malformed numeric field or transform must not invalidate the other inputs.
    json.dumps(result, allow_nan=False)
    return dict(available=True, **result)


def datasets(env, paths):
    # Preserve input order. Retry only failed inputs in a runtime with other readers.
    results = [dict(path=p, available=False, attempts=[]) for p in paths]
    py = env["python"]
    runtimes = [(py.get("executable"), py.get("platform") == "wsl"),
                (sys.executable, False), (env["pyqgis"].get("launcher"), False)]
    for exe, wsl in dict.fromkeys(runtimes):
        todo = [r for r in results if not r["available"]]
        if not exe or not todo:
            continue
        try:
            files = [wsl_path(r["path"]) if wsl else r["path"] for r in todo]
            batch = child(exe, "data", files, wsl)
            if not isinstance(batch, list):
                raise RuntimeError(str(batch))
        except Exception as exc:
            batch = [failure(exc)] * len(todo)
        for row, item in zip(todo, batch):
            if item["available"]:
                row.update(item, reader=exe)
                row.pop("attempts")
            else:
                row["attempts"].append(f"{exe}: {item['reason']}")
    for row in results:
        if not row["available"]:
            row["reason"] = " | ".join(row.pop("attempts"))
    return results


def worker(task):
    if task == "prefix_crs":
        os.environ["PROJ_DATA"] = str(Path(sys.prefix) / "share/proj")
        return raster_crs()
    if task == "data":
        os.environ.update(GDAL_PAM_ENABLED="NO", PROJ_NETWORK="OFF")
        return [guarded(dataset, p) for p in json.load(sys.stdin)]
    if task == "python":
        return python_stack()
    if task == "linux":
        return linux_stack()
    return desktop_probe(task)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--env-only", action="store_true")
    mode.add_argument("--inputs", nargs="+", metavar="PATH")
    args = parser.parse_args()
    env = environment()
    report = dict(env=env)
    if args.inputs:
        report["datasets"] = datasets(env, args.inputs)
    return report


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        print("GIS_RESULT=" + json.dumps(guarded(worker, sys.argv[2]), ensure_ascii=True))
    else:
        try:
            output(main())
        except Exception as error:
            output(failure(error))
