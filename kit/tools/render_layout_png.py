"""render_layout_png: a PNG of a GDS / OASIS cell with the sky130 layer colours, for READMEs (kit/tt png runs it).

    klayout -zz -rd gds=<file.gds> -rd png=<out.png> [-rd lyp=<sky130A.lyp>] [-rd width=1600] [-rd height=0]
            [-rd hide=<layer/dt,...>] [-rd cell=<name>] -r kit/tools/render_layout_png.py

-zz runs KLayout without a window but with a layout view, so the picture uses the real layer properties (colours,
stipples) of the PDK's .lyp. height 0 keeps the cell's aspect ratio. Layers listed in hide (e.g. 235/4 prBoundary)
are switched off. cell picks a sub-cell of the GDS instead of its top cell.
"""
import pya

g = globals()
gds = g.get("gds")
png = g.get("png")
lyp = g.get("lyp")
width = int(g.get("width", 1600))
height = int(g.get("height", 0))
cell = g.get("cell")
hide = [h for h in (g.get("hide") or "").split(",") if h]
if not gds or not png:
    raise SystemExit("need -rd gds=... -rd png=...")

view = pya.LayoutView()
view.set_config("background-color", "#ffffff")
view.set_config("grid-visible", "false")
view.set_config("text-visible", "false")
view.load_layout(gds, True)
if lyp:
    view.load_layer_props(lyp)
if cell:
    view.active_cellview().cell_name = cell
view.max_hier()
for lp in view.each_layer():
    if f"{lp.source_layer}/{lp.source_datatype}" in hide:
        lp.visible = False
view.zoom_fit()
bb = view.active_cellview().cell.dbbox()
if height <= 0:
    height = max(1, int(round(width * bb.height() / bb.width())))
view.save_image_with_options(png, width, height, 0, 0, 0, bb.enlarged(bb.width() * 0.01, bb.height() * 0.01), False)
print(f"wrote {png} {width}x{height} from {gds}")
