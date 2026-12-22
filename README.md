# SHWM Weather Station Reader

Local reception of compatible 433.92 MHz EM3390 / Emax weather transmitters using an ESP32 and CC1101, integrated with Home Assistant through ESPHome. No Tuya cloud, original display or RF transmission is needed.

The reference EM3390-TX MAIN VER1.5 receiver logic was field-tested on the author's ESP32 DevKit V1. Other radio revisions and board-specific fresh-install/OTA builds need their own physical tests. GitHub build success and integrity verification are not a physical test.

## Install from the blog (recommended)

Open the weather station guide on https://smarthomewithme.com/, choose your exact receiver board and connect it with a USB data cable in desktop Chrome or Edge. Flash the factory firmware (a fresh install may erase prior settings), provision Wi-Fi via USB Improv and complete unique HA API encryption on a trusted network. After that, Home Assistant can show Firmware Update for the managed release channel.

The article's GitHub installer automatically follows checked release artifacts once assigned. The blog is only the first-install interface, not the update server.

## Managed updates (from 1.0.2)

The official credential-free factory configurations use ESPHome's HTTP request update platform. The device checks its board-specific manifest directly at raw.githubusercontent.com once per hour over HTTPS; the owner chooses Install in Home Assistant. No incoming network OTA service or shared credentials. Updating is never triggered automatically by this code.

All five board versions are compiled separately. CI verifies the OTA application exactly matches the factory application and the pinned OTA partition table before updating the GitHub feed. Older firmware has no update entity and requires a one-time migration to the managed firmware. Use a spare device for the first physical test, verify Wi-Fi and encrypted HA API persistence and RF reception, and retain a backup.

## Advanced / manual builds

For an exact stock configuration with managed updates, download the **firmware.yaml** from the [release for your board](https://github.com/smarthomewithme/shwm-weather-station-reader/releases). It is the same versioned source that CI compiled. Validate and compile with ESPHome 2026.12.2, flash the merged factory image via USB, then provision Wi-Fi and API encryption. Source templates are in the root classic factory YAML and `variants/`.

For your own customized code with private Wi-Fi/API/OTA secrets, use the separate `SHWM-Weather-Station-Reader-1.0.0.yaml` and `secrets.example.yaml`, or adapt the latest factory source. Do not opt custom builds into the official managed channel unless you intend to replace those customizations with stock firmware. A managed stock OTA cannot preserve custom compile-time settings.

## Receiver board wiring (classic)

| CC1101 | ESP32 DevKit V1 |
| --- | --- |
| VCC | 3.3 V only |
| GND | GND |
| SCK | GPIO18 |
| MOSI | GPIO23 |
| MISO | GPIO19 |
| CSN | GPIO5 |
| GDO0 | GPIO4 |
| GDO2 | Not connected |

Additional board configs: ESP32-C3 SuperMini (4 MB), XIAO ESP32-S3 (8 MB without Sense add-on), ESP32-S3-DevKitC-1 N8 (8 MB UART connector), XIAO ESP32-C6 (4 MB). Use the exact wiring in that board's source. Do not substitute firmware between boards, even if they share a chip family.

Rain detection is based on new mechanical counter tips, not a first-drop detector. The raw cumulative counter and recorded rainfall are separate sensors. Calibration of wind, rain, UV and illumination should be checked against the physical station.

See [RELEASE_WORKFLOW.md](RELEASE_WORKFLOW.md) for the automated build and update flow. Official documentation: https://esphome.io/components/update/http_request/ and https://esphome.io/components/ota/http_request/. Protocol: https://github.com/merbanan/rtl_433/blob/master/src/devices/emax.c (GPL-2.0-or-later). Independent project, not affiliated with the weather station manufacturer or ESPHome.
