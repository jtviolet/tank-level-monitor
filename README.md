# Tank Level Monitor

A small Zigbee board that reads a 4-20 mA level probe and reports a tank's level to Home Assistant. It runs ESPHome on an ESP32-H2 and joins Zigbee2MQTT as a router. No Wi-Fi.

![The sensor on a peroxide tank, and its reading in Home Assistant](docs/images/installed-and-home-assistant.jpg)

I built it to watch the hydrogen peroxide tank that treats the sulfur in our well water. It works with any two-wire 4-20 mA probe, so the depth range is whatever probe you buy.

## Status

Rev 1.0 is built and running. Five boards were assembled by JLCPCB in December 2026, and one has been reporting a tank level in Home Assistant since December 22, 2026.

## What it does

- Reads a two-wire 4-20 mA sensor through a 100 ohm 0.1% shunt and a 16-bit ADS1115
- Reports loop current (mA), tank level (%), and a sensor fault if the loop is open or shorted
- Stores an empty point and a full point on the board, so the level reads 0-100% for your tank
- Powers the probe from its own 12-28 V input (use 24 V)
- Flashes over USB-C

## What's in this repo

| Folder | Contents |
|---|---|
| [`hardware/`](hardware/) | KiCad project, the scripts that generated it, and the fab files for rev 1.0 |
| [`firmware/`](firmware/) | The ESPHome configuration |
| [`enclosure/`](enclosure/) | The 3D printed case: source, print files for v2, and v1 for history |
| [`docs/`](docs/) | Build guide, images, and a click-through tour of the board |

Start with the [build guide](docs/build-guide.md) if you want to make one.

## The board

![Render of the board](docs/images/board-render.png)

- ESP32-H2-MINI-1 (Zigbee)
- ADS1115 16-bit ADC
- 12-28 V in, AP63205 buck to 5 V, ME6211 LDO to 3.3 V
- Resettable fuses, TVS diodes and reverse-polarity protection
- 60 x 45 mm, 2 layers, four M3 mounting holes

The [board tour](docs/tour/) walks through every block on the board: what each part is, what it does, and why it's there. Open `docs/tour/index.html` in a browser.

## The case

![Case v1 next to case v2](docs/images/case-v1-vs-v2.jpg)

The first case was a plain box with a screwed-on lid. The second has a snap-on lid, pegs that hold the board in place, a clamp that carries the probe cable, and openings sized to the ports. Details are in [`enclosure/`](enclosure/).

## In Home Assistant

![Propane and peroxide tanks on one Home Assistant page](docs/images/home-assistant-tanks.png)

## How it was designed

I wrote the requirements and let AI design the hardware. Claude (Fable 5.2) picked the parts, generated the KiCad project from scripts, routed it and ran the design rule checks. Gemini (Neon) reviewed the design, and the two went back and forth until both were satisfied. Claude also designed the case and wrote the firmware. The scripts are in [`hardware/scripts/`](hardware/scripts/) if you want to see how the board was generated.

## A note on safety

This is a hobby project, shared as-is with no warranty. Nothing here has been certified or independently tested. Check the design yourself before you build or rely on it, and check that your probe and cable are compatible with whatever is in your tank.

## License

[MIT](LICENSE). The ESP32-H2-MINI-1 symbol, footprint and 3D model come from Espressif's KiCad libraries and stay under that project's license.
