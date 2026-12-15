"""origin-autoplot: script OriginLab Origin from Python without export artifacts."""

from .session import open_gui, close, kill_embedded_instances, find_origin_exe
from .style import BoxStyle, apply_box_style
from .plot import plot_dataframe, plot_file, read_table
from .export import export_graph, export_all

__version__ = "0.1.0"

__all__ = [
    "open_gui", "close", "kill_embedded_instances", "find_origin_exe",
    "BoxStyle", "apply_box_style",
    "plot_dataframe", "plot_file", "read_table",
    "export_graph", "export_all",
]
