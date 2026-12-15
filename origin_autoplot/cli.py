"""Command line interface.

    origin-autoplot plot data.csv --y 1 2 --xlabel "Time (s)" --out figs
    origin-autoplot export project.opju --out figs --formats png pdf svg
    origin-autoplot cleanup
"""

import argparse

from . import export, plot, session


def main(argv=None):
    p = argparse.ArgumentParser(prog="origin-autoplot")
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("plot", help="plot a CSV/Excel file and export it")
    pp.add_argument("data")
    pp.add_argument("--x", type=int, default=0, help="X column (0-based)")
    pp.add_argument("--y", type=int, nargs="+", default=[1], help="Y column(s)")
    pp.add_argument("--kind", choices=list(plot.PLOT_TYPES), default="line")
    pp.add_argument("--xlabel")
    pp.add_argument("--ylabel")
    pp.add_argument("--out", default="figures")
    pp.add_argument("--formats", nargs="+", default=["png", "pdf"])
    pp.add_argument("--save", help="also save the Origin project (.opju)")

    pe = sub.add_parser("export", help="export all graphs of an .opju")
    pe.add_argument("project")
    pe.add_argument("--out", default="figures")
    pe.add_argument("--formats", nargs="+", default=["png", "pdf"])
    pe.add_argument("--graphs", nargs="*", help="only these graph names")

    sub.add_parser("cleanup", help="kill hidden Origin64 -Embedding processes")

    a = p.parse_args(argv)

    if a.cmd == "cleanup":
        session.kill_embedded_instances()
        return

    if a.cmd == "plot":
        session.open_gui()
        g = plot.plot_file(a.data, x=a.x, y=a.y, kind=a.kind,
                           xlabel=a.xlabel, ylabel=a.ylabel)
        files = export.export_graph(g, a.out, a.formats)
        session.close(save_as=a.save)
    else:
        session.open_gui(a.project)
        files = export.export_all(a.out, a.formats, names=a.graphs)
        session.close()

    for f in files:
        print(f)


if __name__ == "__main__":
    main()
