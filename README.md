# SHWM Weather Station Reader v1.0.0

Local reception of compatible 433.92 MHz EM3390 / Emax weather transmitters using an ESP32 and CC1101, integrated with Home Assistant through ESPHome. No Tuya cloud, original display or RF transmission is needed.

The reference EM3390-TX MAIN VER1.5 receiver was field-tested using the v1.0.0 upgrade configuration. No claim is made that every retail model or ESP32 board is compatible. New-install browser firmware is a separate build candidate.

## Manual installation

Download the full English YAML `SHWM-Weather-Station-Reader-1.0.0.yaml` and configure private values using `secrets.example.yaml` as a template. Validate and compile in ESPHome 2026.12.2, then flash over USB.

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

## Browser installer candidate

This is a credential-free factory source candidate, not a compiled or hardware-accepted firmware release. Use ESPHome 2026.12.x and Home Assistant with runtime API key provisioning. Reference target: ESP32 DevKit V1 / ESP32-WROOM-32 4 MB, CC1101 433 MHz, EM3390-TX MAIN VER1.5. Other boards require separate builds and acceptance.

1. Run the GitHub Actions workflow to compile from the exact committed source. For local builds, record the real source commit SHA.
2. Run `esphome config SHWM-Weather-Station-Reader-1.0.0-factory.yaml` then `esphome compile SHWM-Weather-Station-Reader-1.0.0-factory.yaml` on a build machine with sufficient RAM. Keep the actual build log. Use the resulting **factory** merged binary, not the OTA binary.
3. Run `python package_bundle.py --help` and supply the actual commit, ESPHome, ESP-IDF, toolchain, UTC build time and factory binary. No shared Wi-Fi or API credentials are embedded. Do not falsify metadata.
4. In WordPress Suite 1.9.20.36.65.13, go to **Weather Station Installer** and import the JSON bundle, then select it for private testing.
5. On a spare ESP32, use the private installer from Chrome or Edge over HTTPS. Test fresh erase/flash, USB Improv Wi-Fi provisioning, HA discovery, unique API key provisioning and persistence after reboot, RF decode and reconnection. During setup use a trusted network; the provisioning window closes after ten minutes, restart the board if it expires. Verify no open network OTA service. Confirm the local API refuses unencrypted/incorrect-key connections after onboarding. Do not approve public installation if any check fails.
6. Only after these checks explicitly enable that exact release. A new approved release needs a new opt-in. The article shortcode is `[shwm_weather_station_reader]`. Old ULTIMEA routes remain authenticated/private.

No visitor-side cloud compilation, no credentials sent to WordPress, no OTA in factory candidate. Manual YAML with per-device secrets remains available separately.
Official docs: https://esphome.io/components/improv_serial/ · https://esphome.io/components/provisioning/ · https://esphome.github.io/esp-web-tools/
Protocol reference: https://github.com/merbanan/rtl_433/blob/master/src/devices/emax.c (upstream rtl_433 decoder, GPL-2.0-or-later). This independent receiver is not affiliated with the weather station manufacturer or ESPHome.

Rain detection is based on new mechanical counter tips, not a first-drop detector. The raw cumulative counter and recorded rainfall are separate sensors. Calibration of wind, rain, UV and illumination should be checked against the physical station.

## Additional receiver boards (candidates)

The `variants/` directory contains board-specific factory configurations for ESP32-C3 SuperMini (4 MB), XIAO ESP32-S3 (8 MB, without Sense add-on), ESP32-S3-DevKitC-1 N8 (8 MB, UART connector) and XIAO ESP32-C6 (4 MB). See the wiring in each configuration; use a 3.3 V CC1101 module. The separate GitHub Actions matrix builds each candidate without embedded credentials. All new boards require physical USB, Wi-Fi, encrypted API and RF acceptance before the blog enables that board. The tested classic ESP32 build remains unchanged.
