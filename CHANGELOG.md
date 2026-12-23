# Changelog

Hardware, enclosure and firmware are versioned separately. Hardware revisions match the silkscreen on the board.

## Hardware

### rev 1.0 (November 2026)

- First design. 60 x 45 mm, 2-layer board.
- Five boards assembled by JLCPCB in December 2026. See [`hardware/README.md`](hardware/README.md) for how the built boards differ from the fab files.

## Enclosure

### v2 (December 2026)

- New compact case: snap-on lid with a pry notch, no lid screws.
- Two pegs locate the board; two M3 screws hold it down.
- Internal clamp carries the probe cable so it does not hang on the screw terminal.
- Openings sized to the barrel jack and USB-C port.
- Three side holes for fiber light pipes from the status LEDs.
- Paperclip holes for RESET and PAIR.

### v1 (December 2026)

- Wall-mount box with screw tabs and a screwed-on lid.

## Firmware

### ESPHome, December 2026

- First version. Zigbee router with loop current, tank level, sensor fault, and empty and full calibration points.
- Built and tested with ESPHome 2026.12.1 and Zigbee2MQTT 2.14.4.
