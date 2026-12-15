"""Closed-box ("journal style") formatting for Origin graph layers."""

from dataclasses import dataclass

import originpro as op


@dataclass
class BoxStyle:
    """Formatting applied by :func:`apply_box_style`.

    Defaults are sized for Origin's default page; scale them down for small
    (single-column) pages.
    """

    frame_width: float = 2.0      # axis line thickness, pt
    tick_label_size: float = 22   # tick label font size, pt
    axis_title_size: float = 26   # axis title font size, pt
    font: str = "Arial"


def _activate_layer(graph, layer_index: int) -> None:
    # LabTalk commands act on the *active* layer, so activate it explicitly.
    op.lt_exec(f"win -a {graph.name}; layer -s {layer_index + 1};")


def apply_box_style(graph=None, layer_index: int = 0, style: BoxStyle | None = None,
                    xlabel: str | None = None, ylabel: str | None = None):
    """Draw a closed frame (all four sides), ticks on bottom/left only,
    and set fonts for tick labels and axis titles.

    graph: an originpro GPage; ``None`` means the active graph.
    """
    style = style or BoxStyle()
    g = graph or op.find_graph()
    if g is None:
        raise RuntimeError("No graph window found.")
    layer = g[layer_index]
    _activate_layer(g, layer_index)

    op.lt_exec(
        # showaxes=3 draws both the primary and the opposite axis -> closed box
        "layer.x.showaxes=3; layer.y.showaxes=3;"
        # no ticks on the top/right frame lines
        "layer.x2.ticks=0; layer.y2.ticks=0;"
        f"layer.x.thickness={style.frame_width}; layer.y.thickness={style.frame_width};"
        f"layer.x.label.pt={style.tick_label_size}; layer.y.label.pt={style.tick_label_size};"
    )

    if xlabel is not None:
        layer.axis("x").title = xlabel
    if ylabel is not None:
        layer.axis("y").title = ylabel

    font_id = op.lt_int(f"font({style.font})")
    for name in ("xb", "yl"):  # bottom and left axis titles
        lab = layer.label(name)
        if lab:
            lab.set_int("font", font_id)
            lab.set_float("fsize", style.axis_title_size)

    op.lt_exec("doc -uw;")
    return g
