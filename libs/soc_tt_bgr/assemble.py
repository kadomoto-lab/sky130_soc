"""soc_tt_bgr/tt_bgr: the tile's layout as literal tool calls (decision D9), run by `python -m kit.tt
libs/soc_tt_bgr/tile.yaml prepare` inside its changeset. ctx.call fills in lib, cell and the reason (kit/tt/prepare.py).

Floorplan (tile um, 1x2 = 161 x 225.76; the VGND / VDPWR stripes and the ua pads are tt_frame's):
- x_glue (tt_bgr_glue, 27.6 x 21.76) under the TT pin row at x 71.76: LibreLane put its uo_out pins from the second slot
  (local x 3.22 .. 22.54), so uo_out[7] lands on the template pin at 74.98 (gen printed 74.52, the first slot);
- x_bgr (bgr_core = ana_bgr's layout, 118 x 85.7) at (5, 95): VREF leaves on its east edge (y 102.88);
- x_aux (bgr_aux, 46 x 21) at (100, 62) between the bandgap and the buffer;
- x_buf (bgr_vbuf = ana_vbuf's layout with its two psdm boxes moved, 46.5 x 42.5) at (100, 8), its OUT (met2, east edge)
  to ua[0];
- x_bias (ana_ibias_bmr, 44.3 x 30.4) at (50, 4.7), west of the buffer: IOUT_P0 (met2, east edge) is the bias.
Routes (Undine's route / tt_connect_pin / tt_power; no add_box): the channel x 93 .. 100 between x_bias and x_buf
carries IIN (met4, x 94.5), IOUT (met3, x 96) and VF (met2, x 97.5); bias_en leaves the glue's W edge on met3 and runs
on met4 down x 50 (clear of ana_bgr's own met4 and its MIM at local x 85.5 .. 117.4) to bgr_aux's EN; VREF is met1
then met2 east of the bandgap. ana_vbuf's MIM covers most of it: no met4 over it. x_bias's rails reach x_buf's on met1
(its straps would cross the channel), and x_buf's, x_aux's and x_bgr's rails reach the stripes with tt_power.
"""

LABELS = ["clk", "rst_n"]               # inputs nothing connects: tt_frame labels them (ena: tt_connect_pin)
GLUE_AT = (71.76, 188.0)
BGR_AT, AUX_AT, BUF_AT, BIAS_AT = (5.0, 95.0), (100.0, 62.0), (100.0, 8.0), (50.0, 4.7)
# bgr_aux pin pads (blocks.py PINS, cell-local) in tile um
AUX = {"VREF": (140.97, 81.5), "VF": (100.8, 76.0), "IOUT": (104.1, 73.4), "IIN": (109.0, 72.9),
       "EN": (106.375, 78.2), "VSS": (145.0, 62.65)}


def assemble(ctx):
    c = ctx.call
    c("tt_frame", tiles="1x2", labels=LABELS)
    # blocks (package macros before any standard cell: derive.md section 10)
    c("place_cell", child="bgr_core", x=BGR_AT[0], y=BGR_AT[1], name="x_bgr")
    c("place_cell", child="bgr_vbuf", x=BUF_AT[0], y=BUF_AT[1], name="x_buf")
    c("place_cell", child="ana_ibias_bmr", child_lib="sky130_ana_ip", x=BIAS_AT[0], y=BIAS_AT[1], name="x_bias")
    c("place_cell", child="bgr_aux", x=AUX_AT[0], y=AUX_AT[1], name="x_aux")
    c("place_cell", child="tt_bgr_glue", x=GLUE_AT[0], y=GLUE_AT[1], name="x_glue")
    c("tt_floorplan")
    # TT pins: uo_out on the glue's N edge, ena and ui_in[0] to its E edge, ua[0] from the buffer
    for k in range(8):
        c("tt_connect_pin", pin=f"uo_out[{k}]", to={"instance": "x_glue", "pin": f"uo_out[{k}]"})
    c("tt_connect_pin", pin="ena", to={"instance": "x_glue", "pin": "ena"})
    c("tt_connect_pin", pin="ui_in[0]", to={"instance": "x_glue", "pin": "buf_off"})
    c("route", **{"from": [146.3, 27.56], "to": [149.5, 27.56]}, layer="met2", width=1.0, net="ua[0]")
    c("tt_connect_pin", pin="ua[0]", to=[149.5, 27.56], to_layer="met2", layer="met2", run_y=3.0)
    # VREF: ana_bgr's VREF strip out east on met1, then met2 to bgr_aux's VREF
    c("route", **{"from": [122.8, 102.88], "to": [124.5, 102.88]}, layer="met1", net="vref")
    c("route", **{"from": [124.5, 102.88], "to": list(AUX["VREF"])}, layer="met2", net="vref",
      through=[[AUX["VREF"][0], 102.88]])
    # bias_en: glue W edge (met3) -> met4 down x 50 -> bgr_aux EN
    c("route", **{"from": [72.06, 197.86], "to": [69.0, 197.86]}, layer="met3", net="bias_en")
    c("route", **{"from": [69.0, 197.86], "to": list(AUX["EN"])}, layer="met4", net="bias_en",
      through=[[50.0, 197.86], [50.0, 88.0], [AUX["EN"][0], 88.0]])
    # the channel: IIN (met4), IOUT (met3), VF (met2); the buffer's input strips led out west on met1 first
    c("route", **{"from": [92.9, 28.8], "to": [94.5, 28.8]}, layer="met2", net="ib_src")
    c("route", **{"from": [94.5, 28.8], "to": list(AUX["IIN"])}, layer="met4", net="ib_src",
      through=[[94.5, AUX["IIN"][1]]])
    c("route", **{"from": [100.2, 17.675], "to": [98.8, 17.675]}, layer="met1", net="ib_buf")
    c("route", **{"from": list(AUX["IOUT"]), "to": [98.8, 17.675]}, layer="met3", net="ib_buf",
      through=[[96.0, AUX["IOUT"][1]], [96.0, 17.675]])
    c("route", **{"from": [100.2, 31.45], "to": [98.8, 31.45]}, layer="met1", net="vf")
    c("route", **{"from": list(AUX["VF"]), "to": [98.8, 31.45]}, layer="met2", net="vf",
      through=[[97.5, AUX["VF"][1]], [97.5, 31.45]])
    # supplies: x_bias's rails to x_buf's on met1; rails to the stripes
    c("route", **{"from": [92.8, 37.8], "to": [100.4, 49.9]}, layer="met1", width=1.0, net="VDPWR",
      through=[[96.5, 37.8], [96.5, 49.9]])
    c("route", **{"from": [92.8, 8.5], "to": [100.4, 8.5]}, layer="met1", width=0.8, net="VGND")
    c("tt_power", at=[146.0, 49.9], layer="met1", net="VDPWR")
    c("tt_power", at=[146.0, 8.5], layer="met1", net="VGND")
    c("tt_power", at=list(AUX["VSS"]), layer="met1", net="VGND")
    c("tt_power", at=[119.0, 180.0], layer="met1", net="VDPWR")   # x 122.5 abuts ana_bgr's own via1 at x 122.6
    c("tt_power", at=[122.5, 96.3], layer="met1", net="VGND")
    c("tt_power", instance="x_glue", y_top=211.5, y_bot=186.0)
    c("tt_tie_row")
    c("tt_floorplan")
