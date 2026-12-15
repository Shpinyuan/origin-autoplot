# origin-autoplot

Script [OriginLab Origin](https://www.originlab.com/) from Python (`originpro`) and get
publication-ready exports without the usual surprises.

- **Artifact-free exports.** Graphs exported from a hidden Origin instance
  (`op.set_show(False)` or the COM server `Origin64.exe -Embedding`) can come out with a
  short horizontal stroke above text, most visibly on bold labels. The `.opju` itself
  is fine, and changing fonts, export formats or templates does not help.
  `origin-autoplot` always drives a normal, visible Origin window, so this does not happen.
- **No accidental hidden instances.** `op.attach()` quietly starts a *new hidden* instance
  if it is called before the Origin GUI has finished starting. `open_gui()` waits for the
  main window, attaches, and checks that it really got the visible instance.
- **Verified exports.** Origin's export can silently skip writing a file, leaving last
  week's image in place. Every export deletes the old file first and checks that a new
  one was written.
- **Closed-box styling.** One call gives the frame-on-all-four-sides look common in
  journals: ticks on bottom/left only, consistent fonts, colour-blind-safe series colours
  and a legend kept inside the frame.

![example output](docs/example.png)

## Install

Requires Windows, Origin 2021 or newer, and Python 3.10+.

```powershell
pip install git+https://github.com/Shpinyuan/origin-autoplot
```

If Origin is not under `C:\Program Files\OriginLab\`, point to it:

```powershell
$env:ORIGIN_EXE = "D:\OriginLab\Origin2024\Origin64.exe"
```

## Command line

```powershell
# plot columns 1 and 2 against column 0, export PNG + PDF, keep the project
origin-autoplot plot data.csv --y 1 2 --kind line+symbol --xlabel "Time (s)" --ylabel "Signal" --out figures --save figures/data.opju

# re-export every graph in an existing project
origin-autoplot export project.opju --out figures --formats png pdf svg

# kill leftover hidden Origin64 -Embedding processes
origin-autoplot cleanup
```

## Python

```python
import origin_autoplot as oa

oa.open_gui()                      # call before any other originpro function
g = oa.plot_file("data.csv", x=0, y=[1, 2], kind="line+symbol",
                 xlabel="Time (s)", ylabel="Signal")
oa.export_graph(g, "figures", formats=["png", "pdf"])
oa.close(save_as="figures/data.opju")
```

Style an existing graph:

```python
oa.open_gui("project.opju")
import originpro as op
oa.apply_box_style(op.find_graph("Graph1"),
                   style=oa.BoxStyle(frame_width=1.5, tick_label_size=18, axis_title_size=20))
oa.export_all("figures")
```

See [`examples/quickstart.py`](examples/quickstart.py) for a runnable example.

## Origin scripting pitfalls

Things that cost hours and are not obvious from the documentation:

| Symptom | Cause / fix |
|---|---|
| Short line above text in exported PNG/PDF | Exported from a hidden instance. Export from the visible GUI (`open_gui`). |
| An extra `Origin64.exe -Embedding` process appears | Any `originpro` call made before Origin is ready starts one. Attach only after the main window exists; `origin-autoplot cleanup` removes leftovers. |
| Export "succeeds" but the image did not change | `expGraph` / `save_fig` did not write. Delete the old file first and check its modification time. |
| LabTalk command changed the wrong layer | `lt_exec` acts on the *active* layer: run `win -a Name; layer -s n;` first. |
| `save "C:\path\file.opju"` does nothing | Quoted paths fail silently; use `save C:\path\file.opju;` (or plain `save;`). |
| Script hangs | `type -b` opens a modal dialog. Avoid it in automation. |
| Stacked-panel template recolours everything | `PAN2VERT` forces colour grouping; build stacked panels from separate layers instead. |

## License

MIT
