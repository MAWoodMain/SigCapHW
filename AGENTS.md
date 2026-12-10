# SigCap agent entry point

This repository contains REV A hardware and its firmware handoff. Begin firmware work with:

1. [Firmware handoff](docs/FIRMWARE-HANDOFF.md): scope, verified hardware status, implementation stages and acceptance checks.
2. [ESP32 configuration](docs/ESP32.md): GPIO/pad mapping, USB recovery and ADC setup.
3. [REV A board configuration](docs/board-rev-a.json): machine-readable GPIO assignments and nominal conversion constants.
4. [Board overview](README.md) and [theoretical performance](docs/THEORETICAL-PERFORMANCE.md).

The native KiCad schematic/PCB defines wiring; the README records ordered component substitutions. `AFE-design-notes.md`, `AFE_BOM.csv`, root `BOM.csv`, and PDFs outside the current release directory are historical. In particular, the sheet title “ADS8363 and ESP32-S3” does not identify the fitted ADC: use **ADS8681W**.

Keep firmware work separate from fabrication exports. Place an initial ESP-IDF project under `firmware/` if working in this repository; none exists yet. Record the chosen ESP-IDF version and reproducible build/flash commands. Do not regenerate hardware/manufacturing assets as part of firmware implementation.

Preserve USB GPIO19/20, memory GPIO26 and the ADC output directions. Do not invent an LED, ADC-reset GPIO or shared SPI/CS connection. Test initial firmware with USB power and mains disconnected. Ask the user to perform any physical rewiring, mains energisation or instrument measurements; report only observations actually obtained. Do not burn eFuses or enable secure boot/flash encryption as a bring-up step.

Use raw capture data and measured timing to substantiate sample-rate/throughput claims. Report requested and achieved rates separately, along with any dropped samples and current/voltage skew.
