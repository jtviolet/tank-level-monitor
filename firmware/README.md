# Firmware

The board runs [ESPHome](https://esphome.io) using its native `zigbee:` component on the ESP32-H2. There is no Wi-Fi and no API key in the config.

| File | Use |
|---|---|
| [`esphome/tank-level-monitor.yaml`](esphome/tank-level-monitor.yaml) | The complete device configuration |

Built and tested with ESPHome 2026.12.1 and Zigbee2MQTT 2.14.4.

## Build and flash

1. Add `tank-level-monitor.yaml` as a new device in ESPHome Device Builder (or use the `esphome` command line).
2. Plug the board into your computer with a USB-C cable.
3. Install over USB. A blank module goes into download mode on its own. If it doesn't, hold BOOT / PAIR, tap RESET, then release.

There is no over-the-air update over Zigbee. Every firmware change means plugging in USB-C again, and Zigbee2MQTT needs the device removed and re-paired if the entities change.

## Pair

1. Turn on **Permit join** in Zigbee2MQTT.
2. Power the board. A freshly flashed board tries to join on its own.
3. If nothing appears, hold BOOT / PAIR for 5 seconds with the board already powered. That resets its Zigbee settings and starts a fresh join.

Do not hold BOOT / PAIR while plugging in power or pressing RESET. The same button selects flashing mode at power-up.

The blue status LED blinks while the board is searching for a network and should go solid once it has joined.

## What it reports

| Entity | Type | Notes |
|---|---|---|
| Loop current | Sensor, mA | Median of 30 one-second samples |
| Tank level | Sensor, % | Between the empty and full points. Not published during a fault |
| Sensor fault | Binary sensor | On below 3.6 mA (open loop, unpowered probe) or above 21 mA (short) |
| Empty current | Number, mA | Calibration: the current with the tank empty. Default 4.0 |
| Full current | Number, mA | Calibration: the current with the tank full. Default 20.0 |

Zigbee2MQTT picks the board up with an automatically generated definition, so the entities arrive with generic names (`analog_input_1` and so on). Rename them in Home Assistant.

By default Zigbee2MQTT only asks the board to report a value when it changes by 1 (1% for level, 1 mA for current). That is fine for a tank. Lower the reporting threshold in Zigbee2MQTT if you want finer steps.

## Calibrate

1. With the tank empty and the probe at the bottom, read **Loop current** and enter it as **Empty current**.
2. Fill the tank, read **Loop current** again and enter it as **Full current**.

Both values are stored on the board and survive a power cycle. On the first tank this was 4.05 mA empty and 12.99 mA full with a 0-1 m probe.

## Pin map

| Function | GPIO |
|---|---|
| I2C SDA / SCL (ADS1115 at 0x48) | 5 / 10 |
| Status LED (blue, active high) | 4 |
| BOOT / PAIR button (active low) | 9 |
| USB D- / D+ | 26 / 27 |

The sensor is on ADS1115 input AIN0 with the +/-4.096 V gain setting. Current in mA is the shunt voltage times 10.
