"""Create Origin graphs from tabular data."""

from pathlib import Path

import originpro as op
import pandas as pd

from .style import BoxStyle, apply_box_style

PLOT_TYPES = {"line": "l", "scatter": "s", "line+symbol": "y"}
# colour-blind-safe (Okabe-Ito) series colours
PALETTE = ["#000000", "#D55E00", "#0072B2", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]
SYMBOLS = [2, 1, 3, 4, 5, 6]  # circle, square, up-triangle, down-triangle, diamond, cross


def read_table(path) -> pd.DataFrame:
    path = Path(path)
    if path.suffix.lower() in (".xls", ".xlsx"):
        return pd.read_excel(path)
    return pd.read_csv(path, sep=None, engine="python")  # sniffs , ; \t


def plot_dataframe(df: pd.DataFrame, x: int = 0, y=(1,), kind: str = "line",
                   xlabel: str | None = None, ylabel: str | None = None,
                   name: str = "Graph1", style: BoxStyle | None = None,
                   legend: bool | None = None):
    """Put ``df`` in a new worksheet and plot columns ``y`` against column ``x``.

    Column indices are 0-based. Returns the originpro GPage.
    """
    if kind not in PLOT_TYPES:
        raise ValueError(f"kind must be one of {list(PLOT_TYPES)}")
    y = list(y)

    wks = op.new_sheet(lname=f"{name} data")
    wks.from_df(df)

    g = op.new_graph(template="line", lname=name)
    layer = g[0]
    for i, yi in enumerate(y):
        p = layer.add_plot(wks, coly=yi, colx=x, type=PLOT_TYPES[kind])
        p.color = PALETTE[i % len(PALETTE)]
        if kind != "line":
            p.symbol_kind = SYMBOLS[i % len(SYMBOLS)]
    layer.rescale()

    style = style or BoxStyle()
    apply_box_style(
        g, style=style,
        xlabel=xlabel if xlabel is not None else str(df.columns[x]),
        ylabel=ylabel if ylabel is not None else str(df.columns[y[0]]),
    )

    if legend is None:
        legend = len(y) > 1
    if layer.label("legend"):
        if legend:
            # refresh, then pin the legend inside the top-right corner of the frame
            op.lt_exec(
                f"legend -r; legend.fsize={style.tick_label_size}; legend.background=0;"
                "legend.x = layer.x.to - legend.dx/2 - (layer.x.to - layer.x.from)*0.03;"
                "legend.y = layer.y.to - legend.dy/2 - (layer.y.to - layer.y.from)*0.03;"
            )
        else:
            layer.label("legend").remove()
    return g


def plot_file(path, **kwargs):
    """Read a CSV/TSV/Excel file and call :func:`plot_dataframe`."""
    kwargs.setdefault("name", Path(path).stem)
    return plot_dataframe(read_table(path), **kwargs)
