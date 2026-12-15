"""Plot examples/example.csv in Origin and export PNG + PDF."""

from pathlib import Path

import origin_autoplot as oa

here = Path(__file__).parent

oa.open_gui()  # must come before any other originpro call
g = oa.plot_file(here / "example.csv", x=0, y=[1, 2], kind="line+symbol",
                 xlabel="Time (s)", ylabel="Normalised signal")
for f in oa.export_graph(g, here / "figures", formats=["png", "pdf"]):
    print("wrote", f)
oa.close(save_as=here / "figures" / "example.opju")
