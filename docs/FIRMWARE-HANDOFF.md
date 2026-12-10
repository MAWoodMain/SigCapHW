# SigCap REV A — firmware handoff

## Objective and current status

Implement an ESP-IDF application that configures both ADCs, captures current and voltage waveforms, and exports raw samples plus calibrated engineering units to a PC. Preserve as much of the roughly 300 kHz analogue bandwidth as practical. Use the existing ESP32-S3 and two independent SPI buses; no FPGA or additional circuitry.

As of 10 December 2026:

- Hardware has arrived. The user reports checking the isolated-side rails successfully; individual voltage readings were not logged here.
- A read-only ROM-loader query over native USB succeeded: **ESP32-S3 revision v0.2, 40 MHz crystal, embedded 4 MB XMC flash and 2 MB AP_3v3 PSRAM**. PSRAM functionality has not yet been exercised by an application.
- This PC exposed `/dev/ttyACM0`, USB VID:PID **303a:1001**, Espressif USB Serial/JTAG. Enumerate again before use; port numbers can change. `/dev/serial/by-id/` gives the persistent device link.
- No firmware was flashed during that check. ADC communication, lane order, conversion scheduling and calibration are the next bring-up work.
- There is no firmware project in this repository yet. Create it under `firmware/`, with an SDK version, build instructions and tracked defaults. Hardware and release exports stay separate.

## Configuration to start with

Use [ESP32.md](ESP32.md) for the complete pin/pad map and [board-rev-a.json](board-rev-a.json) for GPIO/constants. GPIO numbers in JSON are ESP GPIOs, not module pad numbers. SPI-host choices are suggested software assignments.

Target ESP32-S3; configure 4 MB flash and 2 MB **Quad** PSRAM. Start flash/PSRAM at 40 MHz and enable USB Serial/JTAG console. Keep radio and sleep disabled initially. Use USB power with mains disconnected for digital bring-up. There is no user LED to blink and no GPIO for ADC reset. Preserve native USB on GPIO19/20 and module PSRAM on GPIO26.

Initial acquisition: mode 0, 1 MHz SCLK, single SDO, 1 kSPS per channel, internal reference, ±2.56 V range. These are conservative bring-up choices; target capture rate is a separate setting.

### Startup and restart

1. Keep both ADC SDO pins as inputs, set SDI and SCLK low, and initialise both CS outputs high without glitches. Read GPIO1 as an input for power-source status.
2. Allow 100 ms initially for power/reference startup. Use bounded RVS waits and report channel-specific timeout errors.
3. Configure each ADC explicitly, then read back the settings. Keep mode 0 as an invariant in the first implementation so an ESP-only restart can talk to ADCs left running.
4. The ADCs have **no software-reset command**, and their RST pins are pulled high without an ESP connection. `RSTn_APP` selects the hardware pin's reset behaviour; it does not issue a reset. If a prior program leaves the serial protocol unknown, power-cycle the board. Avoid sleep/power-down modes in the initial firmware.
5. Discard initial/settling samples; do not export a pending register response as a conversion. An ESP reset, SW1 or `idf.py flash` does not power-cycle the ADCs.

## ADC protocol implementation

Use TI **ADS868xW datasheet Rev. A, SBASAY5A**, sections 6.4–7. The schematic's ADS8363 sheet title is historical. Keep register encoding in one driver and byte order explicit.

```c
// 32-bit wire commands, MSB first; addr is a byte address.
write16 = 0xD0000000u | ((uint32_t)(addr & 0x1FEu) << 16) | value;
read16  = 0xC8000000u | ((uint32_t)(addr & 0x1FEu) << 16);
nop     = 0x00000000u;
```

Examples: write ±2.56 V range `0xD0140004`; read it `0xC8140000`, followed by a NOP frame to receive the response. Writes require 32 SDI clocks; result-only frames can be shorter. In single-SDO mode the 16-bit result occupies the first 16 output bits. `DEVICE_ID_REG` contains a configurable device address, not a unique silicon-ID signature.

First use GPIO bit-banging for configuration and slow capture: SDI is wired separately from the two receive lanes. Register readback and ADC test-pattern checks should pass independently on U7 and U8 before switching to hardware SPI. Test-pattern selection is in `DATAOUT_CTL_REG`; restore conversion output afterwards.

For dual reception, follow the lane mapping in ESP32.md. The ESP D/MOSI lane is connected to **SDO-0**, not SDI: do not let ordinary SPI transmit phases drive it. Stop the host before GPIO reconfiguration and ensure the receive pins are inputs. Use receive-only half-duplex DIO with zero command/address/dummy phases; keep separate SDI low. Verify packed bit order against patterns before interpreting samples.

### Conversion scheduling

CS rising starts a conversion. With CS high, RVS indicates completion; with CS low in the selected SPI protocol it remains low. Read a completed result during CS low, then raise CS to launch the next conversion. Data-transfer completion and the next sample's conversion start are different events; keep sample indices aligned with the launch that produced each result.

The ADC's timing budget is **665 ns maximum conversion + at least 335 ns acquisition**, and at least 1 µs between conversion starts. Respect CS/SCLK setup/hold as well. Eight dual-SDO clocks at 40 MHz occupy only 200 ns, so the ADC still needs additional acquisition time. A long DMA transfer with CS continuously low does not generate repeated conversions.

The ADCs have independent CS, SCLK and RVS. Hardware SPI transactions on two hosts are not automatically simultaneous. Record or characterise conversion-start skew; never assume that samples are synchronous merely because they share an array index. Do not service a 1 MHz sample schedule with a normal FreeRTOS delay or one logging/queue operation per sample. Choose and measure an appropriate hardware/low-level scheduling method after slow capture works.

## Capture and export contract

Begin with a bounded capture, for example **4096 sample pairs at 1 kSPS/channel**, then transfer the completed block. Keep original unsigned 16-bit codes. Each capture should describe:

- Firmware version, board revision, ADC range/reference and single/dual-SDO mode.
- Requested/achieved sample rates, sample count, current/voltage timing relationship and any gaps/overruns.
- Calibration version, offsets and scale factors, with units and polarity.

Offer a small console interface for status, register readback, one-shot readings and finite captures. CSV is convenient for initial captures; use a framed binary format for larger blocks, with a defined byte order and integrity check. Keep logs out of binary payloads and transfer only after acquisition initially. Expose raw values even when calibration is absent.

At 1 MSPS/channel, two 16-bit samples produce **4 MB/s**. Native full-speed USB's 12 Mbit/s raw line rate cannot carry that continuously. Use finite capture buffers, reduced-rate streaming or separately measured wireless transfer. Theoretical use of all 2 MiB PSRAM holds 524,288 pairs, about 0.524 s at 1 MSPS/channel; real capacity is smaller after allocations. Start DMA in internal DMA-capable memory; check the chosen IDF version before relying on PSRAM DMA support.

## Engineering units and calibration

For ±2.56 V, use a signed intermediate:

```text
signal_V = (int32(raw_code) - 32768) × 5.12 / 65536
current_A = signal_V / 0.0408333333
line_V    = signal_V / (2 / 481)
```

The current constant includes typical U1 input loading; retain it as a nominal default. `0x8000` represents zero, not the two's-complement value −32768. `0x0000` is −2.56 V and `0xFFFF` is +2.559921875 V at the ADC input. Confirm actual current polarity before deriving real power.

Store per-channel zero code and scale in NVS with a version/valid flag; keep raw captures independent of calibration. Support the zero-and-known-resistive-load procedure in [theoretical performance](THEORETICAL-PERFORMANCE.md). For AC span, use reference-meter RMS values after removing offset; signed average current is not a span. Measure line voltage separately. Calibration does not correct sampling skew or frequency-dependent phase.

## Implementation stages and acceptance

| Stage | Deliverable / acceptance |
| --- | --- |
| 1. Platform | Reproducible ESP-IDF build/flash; USB console survives reboot; report actual flash/PSRAM size and mux status |
| 2. ADC control | Separate driver instances; register write/readback on both ADCs; bounded errors; ESP-only restart reapplies configuration |
| 3. Slow capture | Correct test patterns and code format, finite two-channel raw export; known signals agree in sign/scaling with BNCs |
| 4. Dual lanes | Known patterns decode identically to single-SDO; no GPIO contention; preserve configuration access |
| 5. Throughput | Increase rate in steps; log achieved rate, jitter/skew and dropped samples; bounded buffer ownership and export |
| 6. Calibration | Persistent per-channel calibration; known-load RMS agrees with reference after applying coefficients |

Unit tests are useful for command packing, signed code conversion, lane unpacking, framing and calibration persistence. Build success cannot establish ADC or timing behaviour; keep hardware observations in a dated bring-up log. Next scope is firmware implementation, not changes to the PCB.

## References

- [ADS8681W datasheet](https://www.ti.com/lit/ds/symlink/ads8681w.pdf): commands, register map and timing.
- [ESP-IDF SPI master](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/spi_master.html): DIO, DMA and GPIO routing.
- [ESP-IDF USB Serial/JTAG](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/usb-serial-jtag-console.html): console, flashing and recovery.
