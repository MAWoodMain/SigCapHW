# SigCap REV A — theoretical performance

Conditions: 25°C, high-impedance BNC loads; ADCs on ±2.56 V at 1 MSPS/channel. Voltage figures refer to line voltage unless labelled “output”. Figures cover the board, excluding the connected scope/Saleae.

## Main figures

| Quantity | Current BNC | Voltage BNC | Current ADC | Voltage ADC |
| --- | --- | --- | --- | --- |
| Measurement range, peak | ≈±50 A | ≈±481 V | Same | Same |
| Sensitivity | ≈40.83 mV/A | ≈4.158 mV/V | Same analogue signal | Same analogue signal |
| ADC resolution | — | — | **1.91 mA/count** | **18.8 mV/count** |
| RMS noise, 100 kHz bandwidth¹ | ≈8.3 mA | ≈60 mV | ≈8.8 mA | ≈66 mV |
| −3 dB bandwidth² | ≈330 kHz | ≈350 kHz | ≈230 kHz | ≈240 kHz |
| Bandwidth for ≤1% amplitude loss² | ≈47 kHz | ≈51 kHz | ≈36 kHz | ≈37 kHz |

¹ Typical amplifier noise dominates. ADC noise assumes white converter noise reduced to a 100 kHz digital bandwidth.

² Cascaded-pole model of the conditioning electronics, with a resistive shunt and lumped input capacitance. −3 dB means 29% amplitude loss; the 1% row describes frequency-response loss.

## Uncalibrated accuracy

DC/low-frequency error budget, using arithmetic sums:

| Path | Error budget |
| --- | --- |
| Current BNC | **±(1.42% of reading + 0.18 A)** |
| Current ADC | **±(1.45% of reading + 0.26 A)** |
| Voltage BNC | **±(2.43% of reading + 1.2 V)** |
| Voltage ADC | **±(2.46% of reading + 1.9 V)** |

The budget covers initial component errors at 25°C. It applies to instantaneous/DC readings; RMS processing treats offset and noise differently. Zero/span calibration removes initial gain and offset error.

## Where the errors come from

Output errors below are voltages at the BNC/ADC input. Divide by **40.83 mV/A** or **4.158 mV/V** to refer them to the measured signal.

| Contributor | Current channel | Voltage channel |
| --- | --- | --- |
| Shunt / divider tolerance | R7: ±1% gain | R1–R5: ±2% gain |
| Isolated-amplifier gain | ±0.2% | ±0.2% |
| 0.1% receiver resistors | Up to ±0.20% gain and ±2.98 mV output offset from common-mode leakage | Same |
| Isolated-amplifier offset | ±2.05 mV output | ±0.60 mV output |
| OPA2320 offset | ±0.30 mV output | Same |
| Input resistors / bias allowance | ≈0.40 mV output | ≈0.20 mV output |
| Isolated-amplifier nonlinearity allowance³ | 1.23 mV output | 0.80 mV output |
| ADC-only additions | Up to ≈2.93 mV budget: offset 1.40 mV, gain 1.28 mV, INL 0.156 mV, input loading ≈0.094 mV | Same |
| ADC reference allowance | Additional ±0.0244% scale allowance; may overlap the ADC gain specification | Same |

³ Conservatively calculated against the full peak-to-peak output span.

The current sensitivity includes **−0.4065% typical loading** from R6/R8 into U1's input resistance: `41 mV/A × 4900/4920`. This is a nominal correction, not another independent tolerance. Voltage sensitivity is `2/481 V/V`. ADC step size is `5.12 V / 65536 = 78.125 µV`.

## After zero-and-span calibration

Use zero input to determine each channel's offset, then a high-current resistive load to set the scale. Measure the load's **actual current and line voltage with a reference meter**; use these readings rather than its nameplate wattage. For AC, subtract offset and compare RMS over complete cycles—the signed average of the waveform is not a span reading. Calibrate voltage separately: no load gives zero current, but does not give zero line voltage.

This removes the initial shunt/divider tolerance, amplifier gain and offset, receiver mismatch, and ADC gain/reference offset terms. The remaining error comes from reference-meter accuracy, nonlinearity, noise and temperature change.

| Remaining contribution | Current BNC | Voltage BNC | Current ADC | Voltage ADC |
| --- | --- | --- | --- | --- |
| Component nonlinearity, input-referred¹ | ±0.030 A | ±0.19 V | ±0.034 A | ±0.23 V |
| RMS noise, 100 kHz bandwidth | 8.3 mA | 60 mV | 8.8 mA | 66 mV |
| Calibration reference | Reference current error | Reference voltage error | Reference current error | Reference voltage error |

¹ Isolator nonlinearity plus ADC INL where applicable, using the full-span convention above. These are the underlying nonlinear error terms, not a complete post-calibration bound: a fitted zero/span line also includes nonlinearity at its calibration points. Extrapolation beyond the calibration load increases its scale-error contribution.

For example, a **0.1% current reference at 10 A** contributes **0.01 A** of scale uncertainty at 10 A, alongside the nonlinear and noise terms. Averaging reduces random noise; it does not remove nonlinearity. Calibrate after thermal settling, with the same BNC loading used in service. Calibration leaves ADC resolution and bandwidth unchanged.

## Temperature and timing

- **Shunt drift:** ±50 ppm/°C, corresponding to ±0.2% gain change for a 40°C temperature change.
- **Other drift:** receiver resistor matching and voltage-divider tracking affect gain and offset.
- **Channel timing:** independent ADC conversion triggers determine current/voltage sampling skew.

Sources: [AMC3302-Q1](https://www.ti.com/lit/ds/symlink/amc3302-q1.pdf), [AMC3330](https://www.ti.com/lit/ds/symlink/amc3330.pdf), [OPA2320](https://www.ti.com/lit/ds/symlink/opa320.pdf), [ADS8681W](https://www.ti.com/lit/ds/symlink/ads8681w.pdf), [shunt](https://www.vishay.com/docs/30189/wsk1216.pdf), [receiver resistors](https://yageogroup.com/component-documentation/download/specsheet/RT0402BRD0710KL).
