# Enclosure

A 3D printed case for the rev 1.0 board. v2 is the current one. v1 is kept for history.

![Case v1 next to case v2](../docs/images/case-v1-vs-v2.jpg)

| Path | Use |
|---|---|
| `print/v2/case.3mf` | Print this. Tray, lid and cable clamp laid out on one plate with their settings |
| `print/v2/tray.stl`, `lid.stl`, `cable-clamp.stl` | The same three parts as plain STL, each in its print orientation |
| `print/v2/case.step` | The whole case with the board, for opening in other CAD software |
| `print/v1/base.stl`, `lid.stl` | The first case |
| `source/` | The case's CAD source (Partdown text files, made in Claude's 3D Builds) |

## Case v2

64.8 x 75.6 x 26 mm. The ports, light holes and cable clamp are all in the tray, so the lid comes off without disturbing any wiring.

- **Lid:** hooks in at the top and snaps in at the bottom. A notch in the underside lets you pop it off with a fingernail or a flat screwdriver.
- **Board:** drops onto two pegs (top-left and bottom-right mounting holes), then two M3 screws go in the other two corners.
- **Probe cable:** enters from below and is held by a screw-down clamp, which is meant to carry the probe's weight so nothing hangs on the screw terminal.
- **Power:** the DC plug reaches the jack through a tunnel about 25 mm deep. It needs a straight plug.
- **USB-C:** an opening on the right side.
- **Status lights:** three 1.7 mm holes beside the USB-C port, in line with the three LEDs. They are sized for 1.5 mm plastic optical fiber used as light pipes.
- **Buttons:** two 1.8 mm paperclip holes in the lid, RESET on the left and PAIR on the right.

### Print settings

Printed in PLA on a Bambu P1S. No supports.

| Part | Orientation | Walls | Infill | Layer |
|---|---|---|---|---|
| Tray | Back down | 3 | 20% | 0.16 mm |
| Lid | Face down | 3 | 100% | 0.16 mm |
| Cable clamp | Flat side down | 4 | 40% | 0.16 mm |

About 45 g of filament. The 3MF carries these settings. An STL does not, so set them yourself if you print from the STLs.

### Hardware

| Qty | Part | For |
|---|---|---|
| 2 | M3 x 6 pan head screw | Board |
| 2 | M3 x 10 pan head screw | Cable clamp |

The screws thread straight into printed holes.

### Sizes you may need to change

These are parameters in `source/slab_tray.part` and `source/slab_cap.part`. The defaults were estimates.

| Parameter | Default | What it fits |
|---|---|---|
| `cable_d` | 7 mm | Sensor cable diameter (clamp and entry hole) |
| `plug_d` | 10 mm | DC plug body diameter (tunnel and jack port) |
| `fibre_d` | 1.5 mm | Light fiber diameter |
| `peg_d` | 2.8 mm | Board locating pegs |
| `pin_d` | 1.8 mm | Paperclip holes |

### Things to know

- The snap arms on the lid print standing up, so they flex across the layers. Do not yank the lid; use the notch.
- Once fibers are glued to the LEDs and through the side holes, the board cannot come out without freeing them.
- The case is not sealed against splashes.
- The snap, peg and clamp fits were sized by calculation. One case has been printed and is in use, but the fits have not been tested across different printers or filaments.

## Case v1

A wall-mount box with screw tabs and a lid held by four M3 screws. It worked, but the board slid around during assembly and the probe cable hung directly off the screw terminal, which is why v2 exists.

## Before you rely on it

Have someone qualified check the design before it is used, especially if your install puts weight on the cable or sits near anything wet or corrosive.
