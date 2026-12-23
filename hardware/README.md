# Hardware

ESP32-H2 Zigbee 4-20 mA tank level monitor, rev 1.0. A 2-layer, 60 x 45 mm board with 24 V in, one two-wire 4-20 mA loop input read by an ADS1115, an ESP32-H2-MINI-1 for Zigbee, and USB-C for flashing.

**Status: built and working.** Five boards were assembled by JLCPCB in December 2026. They power up, flash over USB-C, join Zigbee2MQTT and read a 4-20 mA probe. Buck converter ripple, RF range, ADC accuracy and thermal behaviour have not been measured.

## What's here

| Path | Use |
|---|---|
| `kicad/` | KiCad project: schematic, PCB, project symbol and footprint libraries, module 3D model. Saved in KiCad 7 format; opens in KiCad 7, 8 and 9 |
| `scripts/` | The Python scripts that generated the project (parts and nets, placement, router, exports) |
| `fab/rev1.0/gerbers.zip` | Upload to JLCPCB as the PCB (Gerbers plus PTH/NPTH drill files) |
| `fab/rev1.0/bom.csv` | Upload at the assembly step (JLCPCB format, LCSC part numbers) |
| `fab/rev1.0/cpl.csv` | Upload at the assembly step (placement, with rotation corrections) |
| `fab/rev1.0/bom-detailed.csv` | Human-readable BOM: MPN, description, library class, JLCPCB stock on 2026-11-27 |
| `fab/rev1.0/schematic.pdf` | Schematic |
| `fab/rev1.0/assembly-top.pdf` | Assembly drawing (fab layer plus silkscreen) |
| `fab/rev1.0/board.step` | 3D model of the assembled board, for enclosure work |
| `fab/rev1.0/previews/` | Renders of the copper layers and the buck converter area |

The scripts are kept as they were run, with the absolute paths of the workspace they ran in. Treat them as a record of how the board was generated. They need those paths edited before they will run anywhere else.

## How the built boards differ from these files

Read this before you order from the fab files.

- **U1 is an ESP32-H2-MINI-1-H4S (LCSC C47967030) on the built boards.** `bom.csv` lists the ESP32-H2-MINI-1-N4 (C18203134), which was not available when the order was placed. The H4S was bought separately through JLCPCB's parts sourcing and placed from that stock.
- **Some placements were corrected in JLCPCB's placement viewer at order time.** J4 (USB-C), LED2 and J3 (sensor terminal) were adjusted there, and those corrections are not in `cpl.csv`. Check every polarised and directional part in the viewer before you pay.
- **J2 (second 24 V terminal) is not fitted.**

## Where the design departs from the original spec, and why

1. **I2C is on GPIO5 (SDA) and GPIO10 (SCL), not GPIO5/GPIO6.** The ESP32-H2-MINI-1 has no GPIO6 or GPIO7. Its pins are GPIO0-5, 8-14 and 22-27. GPIO10 is the pad next to GPIO5. The status LED stays on GPIO4.
2. **The buck converter makes 5 V (AP63205), not 3.3 V (AP63203).** Diode-ORing two 3.3 V sources would leave the logic rail near 3.0 V, the bottom of the ESP32-H2's range. Instead the buck's 5 V and USB VBUS are each fed through a Schottky diode into one 3.3 V LDO (ME6211). The rail is a true 3.3 V from either source, and neither source can back-feed the other, so flashing over USB works with 24 V plugged in or not.
3. **Loop input protection is in three stages** instead of a single zener or Schottky:
   - F2 (50 mA resettable fuse) feeds the sensor terminal, so a shorted cable trips it instead of taking the board down.
   - D5 (SMAJ10A TVS) sits across the 100 ohm shunt. It leaks almost nothing at 2 V, so it does not disturb the reading, and it holds the shunt within its short-overload rating until F2 trips.
   - R2 (2.2 k) and D6 (BAT54S to 3.3 V and GND) limit what reaches the ADC pin to a few milliamps. With the 100 nF capacitor the filter corner is about 720 Hz.
4. **Reverse-polarity protection is a series Schottky (SS34).** It costs about 0.4 V, which does not matter at 24 V.
5. **The board is 2-layer.** The bottom layer is an almost unbroken ground plane, with 100+ stitching vias, including ground vias placed directly at the buck converter input and output capacitors.

## Pin map

| Function | GPIO | Notes |
|---|---|---|
| USB D- / D+ | 26 / 27 | Native USB Serial/JTAG |
| BOOT / PAIR button | 9 | Active low, 10 k pull-up |
| I2C SDA | 5 | 4.7 k pull-up |
| I2C SCL | 10 | 4.7 k pull-up |
| Status LED (blue) | 4 | Active high |
| Strapping | 8 | 10 k pull-up (needed for download mode) |
| Reset | EN | 10 k / 1 uF, RESET button |

ADS1115: address 0x48, sensor on AIN0 (AIN1-3 grounded). Use the +/-4.096 V gain setting.

Current in mA = V(AIN0) x 10. So 4 mA = 0.400 V and 20 mA = 2.000 V.

The source resistance in front of the ADC (2.2 k) against the ADS1115 input impedance gives a fixed gain error of roughly 0.05%. Calibrating the empty and full points in firmware removes it.

## Sensor terminal (J3)

Facing the wire openings: the left terminal is `+24V_SENS` (probe positive, usually red) and the right terminal is `SENS_IN` (probe return, usually black). The return wire does not go to ground. It goes to `SENS_IN`, through the shunt.

## Ordering at JLCPCB

1. Upload `gerbers.zip`. Settings: 2 layers, 60 x 45 mm, 1.6 mm, 1 oz copper. Smallest features: 0.2 mm track, 0.2 mm clearance, 0.6 mm via with 0.3 mm hole.
2. Turn on PCB Assembly, top side. Upload `bom.csv` and `cpl.csv`.
3. Sort out U1 first. No ESP32-H2 module was in JLCPCB's assembly stock on 2026-11-27, so it had to be pre-ordered through their parts sourcing before the board order. The module's pads are underneath it, including nine ground pads under the body, so hand-soldering needs hot air or a hotplate with solder paste.
4. J1 (barrel jack) and J3 (sensor terminal) are through-hole. JLCPCB will hand-solder them for a fee, or you can solder them yourself.
5. In the placement preview, check the orientation of every polarised part against the silkscreen before paying.

## Things to know

- **Input voltage ceiling.** The AP63205 is rated for 32 V operating, 35 V absolute maximum. The SMAJ28A TVS starts conducting around 31-34 V. That suits a regulated 24 V supply. It is not protection against large surges on a long, exposed supply cable.
- **12 V operation.** The board runs from 12 V, but most 4-20 mA level sensors need 10-12 V across themselves, and the shunt, fuse and diode take about 3 V at 20 mA. Use 24 V for the loop.
- **Layout.** Tracks were placed by a routing script, not by hand. The result passes KiCad's design rule check and the boards work, but a human pass over the buck converter area is still worthwhile if you plan to build on this design.
- **Schematic style.** Nets are joined by labels and not drawn wires. It is electrically complete and matches the board, but it reads more like a net list than a hand-drawn schematic.
- **J1 barrel jack.** 5.5 x 2.1 mm, centre positive.

## What was checked in the design

- KiCad design rule check on the final board: 0 violations, 0 unconnected items.
- The schematic's exported netlist, the PCB's pad nets and the source parts table agree on all 27 nets and all 53 footprints.
- No copper on either layer under or beside the antenna (strip across the top edge, x = 8-52 mm).
- No signal tracks under the module body or under the inductor.
- Pin functions for the module were taken from Espressif's own KiCad library; regulator, ADC and diode pinouts from KiCad's standard library symbols.
