"""{{lib}}/{{cell}}: the tile's layout as literal tool calls (decision D9), run by `python -m kit.tt
libs/{{lib}}/tile.yaml prepare` inside its changeset. ctx.call fills in lib, cell and the reason (kit/tt/prepare.py).

A blank tile:
- the frame (prBoundary, the template pins, the VGND / VDPWR stripes), with the labels of the inputs the schematic
  has as ports but nothing connects (clk, rst_n, ena: kit/tt/pins.ports; LVS matches only labelled pins);
- ua[0] on an antenna diode (a tap and a diode_2 in a row of their own, its rails strapped to the stripes; the diode
  goes into the schematic on ua[0] too): an analog tile uses ua[0] at least, or TT's precheck takes it as a digital
  project whose template has no ua pins (kit/tt/pins.py ua_problems);
- the tie row (one conb_1 per unused uo_out / uio_out / uio_oe, its LO up to the pin; schematic too, so LVS sees the
  same cells).

Add blocks above the tie row, e.g.

    ctx.call("place_cell", child="ana_bgr", child_lib="sky130_ana_ip", x=20, y=10, name="x_bgr")
    ctx.call("tt_connect_pin", pin="ua[1]", to={"instance": "x_bgr", "pin": "VREF"}, layer="met3")
    ctx.call("tt_power", at=[25.0, 12.0], layer="met1", net="VDPWR")
    ctx.call("tt_antenna_diode", at=[60.0, 30.0], net="VREF")   # a pin into a gate: join the net at its diode_um

and check the floorplan with ctx.call("tt_floorplan") before drawing more. A pin a block takes over from the frame's
labels (clk, rst_n, ena) leaves LABELS when tt_connect_pin labels it.
"""

LABELS = ["clk", "rst_n", "ena"]        # inputs nothing connects: tt_frame labels them
UA0_DIODE = [140.0, 20.0]               # the diode row's left end and VGND rail (um); ua[0]'s pad is at x 151.81 .. 152.71


def assemble(ctx):
    ctx.call("tt_frame", tiles="{{tiles}}", labels=LABELS)
    d = ctx.call("tt_antenna_diode", at=UA0_DIODE, net="ua[0]")      # also into the schematic, on ua[0]
    ctx.call("tt_connect_pin", pin="ua[0]", to=d.get("diode_um", "<diode_um>"), to_layer=d.get("layer", "met2"))
    ctx.call("tt_tie_row")
