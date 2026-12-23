# Build guide

How to go from this repo to a tank level in Home Assistant.

## What you need

| Item | Notes |
|---|---|
| The board | Order from the files in [`hardware/fab/rev1.0/`](../hardware/fab/rev1.0/). Read the [hardware README](../hardware/README.md) first |
| 24 V DC power adapter | 5.5 x 2.1 mm barrel plug, centre positive, 0.5 A or more. A straight plug, if you use case v2 |
| 4-20 mA level probe | Two-wire, runs on 24 V. Pick a range a little taller than your tank. The first build uses a 0-1 m stainless submersible probe |
| The case | Print from [`enclosure/print/v2/`](../enclosure/print/v2/) |
| Screws | 2 x M3 x 6 and 2 x M3 x 10, pan head |
| USB-C cable | For flashing |
| Cable gland | Optional, for passing the probe cable through the tank lid |
| 1.5 mm plastic optical fiber | Optional, for bringing the status LEDs out to the side of the case |

You also need Home Assistant with Zigbee2MQTT and a Zigbee coordinator.

Check that the probe's wetted materials and cable suit what is in your tank. Stainless is a cost compromise for hydrogen peroxide; PTFE is the more resistant choice.

## 1. Flash the firmware

Follow [`firmware/README.md`](../firmware/README.md). Flash before the board goes into the case.

## 2. Pair it

Turn on Permit join in Zigbee2MQTT and power the board. It should appear as a new device made by "esphome" with the model `tank-level-monitor`. Rename it.

## 3. Assemble the case

1. Drop the board onto the two pegs in the tray, with the antenna end at the top.
2. Fit the two M3 x 6 screws in the remaining corners.
3. Feed the probe cable up through the hole in the underside.
4. Wire the probe to the screw terminal. Facing the wire openings: positive (usually red) on the left, `+24V_SENS`; return (usually black) on the right, `SENS_IN`.
5. Lay the cable in the cradle and screw the clamp down over it with the two M3 x 10 screws.
6. If the probe cable has a thin vent tube inside it, leave the tube's end open to the air inside the case. Do not pinch it in the clamp.
7. Hook the lid in at the top and press the bottom until it clicks.

Polarity matters. If the two wires are swapped, most probes pass no current, and the board reports a sensor fault.

## 4. Install the probe

Lower the probe until it hangs just off the bottom of the tank. With power connected and the probe in an empty tank or in air, Loop current should read close to 4 mA.

## 5. Calibrate

1. Tank empty: copy **Loop current** into **Empty current**.
2. Tank full: copy **Loop current** into **Full current**.

Tank level now reads 0-100%. On a 0-1 m probe, each 10 cm of water adds about 1.6 mA, which is a quick way to check the reading makes sense.

## 6. Home Assistant

![Propane and peroxide tanks on one Home Assistant page](images/home-assistant-tanks.png)

The page above uses only built-in cards: a gauge for the level with red, orange and green bands, tiles for loop current, sensor fault and the two calibration points, and a history graph.

## If something is wrong

| What you see | Likely cause |
|---|---|
| Red 24V LED off | No power at the barrel jack, or the plug is not centre positive |
| Blue STAT LED blinking | Not joined. Turn on Permit join, then hold PAIR for 5 seconds |
| Loop current 0 mA and Sensor fault on | Open loop: a loose wire, swapped wires, or no 24 V to the probe |
| Reading stuck near 4 mA with liquid in the tank | A protective cap or air bubble on the probe's sensing end, or a blocked vent tube |
| Zigbee2MQTT times out talking to the board | The board is unpowered or has dropped off the network |
