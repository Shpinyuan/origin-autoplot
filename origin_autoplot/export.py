"""Export Origin graphs and verify that the files were actually written."""

import time
from pathlib import Path

import originpro as op

RASTER = {"png", "jpg", "jpeg", "tif", "tiff", "bmp"}


def export_graph(graph, out_dir, formats=("png", "pdf"), width: int = 1600,
                 stem: str | None = None) -> list[Path]:
    """Export one graph page to each format in ``formats``.

    The old file is deleted first and the new one is checked afterwards:
    Origin's export can silently skip writing, leaving a stale image that
    looks like a successful export.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = stem or graph.name
    written = []
    for ext in formats:
        ext = ext.lower().lstrip(".")
        path = out_dir / f"{stem}.{ext}"
        if path.exists():
            path.unlink()
        t0 = time.time()
        graph.save_fig(str(path), width=width if ext in RASTER else 0)
        if not path.exists() or path.stat().st_mtime < t0 - 1:
            raise RuntimeError(f"Origin did not write {path}")
        written.append(path)
    return written


def export_all(out_dir, formats=("png", "pdf"), width: int = 1600,
               names=None) -> list[Path]:
    """Export every graph page in the open project (or only ``names``)."""
    written = []
    for g in op.pages("g"):
        if names and g.name not in names:
            continue
        written += export_graph(g, out_dir, formats, width)
    return written
