# StrataSense TH-200 Product Manual

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## Overview

The StrataSense TH-200 is a battery-powered temperature and humidity sensor for dry, indoor warehouse areas such as ambient racking, packing halls and mezzanine storage. It reports readings over the LumaMesh radio network to a Kestrelline gateway, which forwards them to Kestrelline Console. The TH-200 has a built-in sensing element and no external probe connector. For probe-based measurement use the TH-210, and for freezers use the TH-300.

The order code for the standard unit is KS-TH200-A.

## Specifications

- Temperature range: -10 to 55 degrees Celsius
- Temperature accuracy: plus or minus 0.4 degrees Celsius between 0 and 40 degrees
- Relative humidity accuracy: plus or minus 3 percent RH
- Enclosure rating: IP54
- Default reporting interval: 10 minutes
- Onboard buffer: 2,000 readings
- Power: two AA lithium cells, battery pack part number KS-BAT-AA2

## Battery life

At the default 10 minute interval, a fresh battery pack lasts about four years at room temperature. Shortening the interval to 1 minute reduces the expected life to roughly eleven months. Do not mix old and new cells, and do not use alkaline cells, because their voltage drops too early and triggers false low battery warnings.

## Mounting

Mount the sensor at the height of the stored goods, using bracket KS-MB-11 or the supplied adhesive pad. Keep it at least 1.5 metres away from dock doors, heaters and ventilation outlets, since drafts and radiant heat distort the readings. Do not mount the sensor directly on an exterior wall. Where a rack is deeper than 3 metres, we recommend one sensor at the front face and one in the centre of the bay.

## Pairing

To add the sensor to a network, first put the gateway into join mode from Kestrelline Console. Then press and hold the side button on the TH-200 for 3 seconds until the LED blinks green twice per second. Pairing normally completes within 90 seconds. A solid green light for five seconds confirms success. If the LED turns amber, move the sensor closer to the gateway or add a mains-powered repeater and try again.

## Status LED

- Green blink every 30 seconds: normal operation. This heartbeat can be turned off in the Console.
- Amber double blink: a warning is active, check the device page.
- Red blink every 5 seconds: a fault requires action.

## Error codes

### E11 Sensing element fault

The internal element returns values outside its physical range. Restart the sensor by removing the battery for 30 seconds. If E11 returns, the unit must be replaced.

### E14 Low battery

The TH-200 raises E14 when the pack voltage stays below 2.4 volts for six consecutive readings. Replace the battery pack within three weeks.

### E21 Mesh join failed

The sensor could not find a gateway that accepts it. Check that join mode is open, that the gateway has free sensor slots, and that no metal cage surrounds the sensor.

### E32 Clock not synchronised

Readings are stored but their timestamps are estimated. The error clears by itself after the next successful contact with a gateway that has network time.

## Cleaning and care

Wipe the housing with a dry or slightly damp cloth. Never spray cleaning agents into the vent slots on the underside, as solvent residue permanently shifts the humidity reading. During wall painting or floor coating work, remove the sensors or cover them and ventilate the area for two days before reinstalling them.

## Firmware

Firmware updates are delivered over the air through the gateway. An update needs at least 30 percent remaining battery and takes about six minutes per sensor.
