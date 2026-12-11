# TremorGuard VB-50 Vibration Sensor Manual

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## Purpose

The TremorGuard VB-50 monitors the condition of rotating equipment in warehouses, such as conveyor drive motors, sorter rollers, lift gearboxes and extraction fans. It measures vibration on three axes and reports a summary value to the gateway, helping maintenance teams plan repairs before a breakdown. It is not a safety device and must not be used to stop machinery. The order code is KS-VB50-A.

## Measurement

- Frequency band: 2 Hz to 1 kHz
- Maximum acceleration: 16 g
- Reported value: RMS velocity in millimetres per second, plus peak acceleration
- Surface temperature: -20 to 85 degrees Celsius
- Enclosure rating: IP66
- Default measurement: one 4 second capture every 30 minutes

## Alarm thresholds

Out of the box the VB-50 raises a warning when RMS velocity exceeds 4.5 mm/s and a critical alert when it exceeds 7.1 mm/s. Both values are starting points. After installation, let the sensor collect a baseline for 14 days and then adopt the suggested thresholds shown in the Console, which are derived from the behaviour of that particular machine.

## Mounting

Mounting quality has a larger effect on accuracy than any other factor. The preferred method is the M6 stud KS-STD-M6 screwed into a drilled and tapped hole on the bearing housing, tightened to 5 newton metres. Where drilling is not allowed, glue the flat adapter KS-ADP-GL with a two component epoxy and wait 24 hours before commissioning. Magnetic mounts are suitable only for temporary surveys. Never mount the sensor on a thin motor cooling cover, which resonates and produces high readings that mean nothing.

## Orientation

The arrow on the lid marks the X axis. Point it along the shaft. Record the orientation in the device notes, so that a replacement sensor can be installed the same way and trend data remains comparable.

## Power

The VB-50 is powered by the lithium pack KS-BAT-VB. Expected life is two years with the default capture schedule. Each manual capture requested from the Console costs about as much energy as one day of scheduled operation.

## Error codes

### E21 Mesh join failed

No gateway accepted the sensor. Metal machine frames often block the signal, so a repeater may be needed.

### E41 Mounting loose

The spectrum shows the pattern of a sensor that is rattling on its base. Check the stud torque or the glue joint. Readings recorded while E41 is active are excluded from the baseline.

### E42 Sensor saturated

Acceleration exceeded the measurable range during a capture. This is typically caused by impacts, for instance parcels hitting a diverter arm close to the sensor. Move the sensor to a bearing housing further from the impact point.

### E14 Low battery

Replace the battery pack within one month.

## Reading the trend

A slow, steady rise over weeks usually points to bearing wear or growing imbalance. A sudden step is more often a loosened coupling, a damaged belt or a change in load. Compare readings taken at similar machine speed. The Console can ignore captures taken while the machine was stopped if you set a running threshold, which is 0.5 mm/s by default.
