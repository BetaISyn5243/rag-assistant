# StrataSense TH-300 Cold Chain Logger Manual

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## Overview

The StrataSense TH-300 is a sealed temperature and humidity logger built for freezer rooms, blast chillers and pharmaceutical cold stores. Unlike the other TH models, it is designed to keep a complete local record even when radio coverage is lost, which is common inside insulated panel rooms. The order code is KS-TH300-C.

## Specifications

- Temperature range: -40 to 60 degrees Celsius
- Temperature accuracy: plus or minus 0.2 degrees Celsius between -30 and 10 degrees
- Relative humidity accuracy: plus or minus 3 percent RH
- Enclosure rating: IP67
- Default reporting interval: 5 minutes
- Onboard buffer: 30,000 readings, oldest first overwrite disabled by default
- Power: replaceable lithium pack, part number KS-BAT-CR3

## Battery life in the cold

Expected battery life is three years at the default 5 minute interval in a room held at -25 degrees Celsius. Change the battery outside the freezer and wait until the housing has reached room temperature and is completely dry before opening it. Opening a cold unit lets moisture condense on the circuit board. Replace the lid gasket KS-GSK-30 every time the lid is opened.

## Minimum software versions

The TH-300 requires gateway firmware 2.6.0 or newer. Older gateways will pair the logger but silently drop its backfilled history.

## Installation

Install the logger at the warmest representative point of the room, usually near the door and at the top shelf, as identified by your temperature mapping study. Use the stainless bracket KS-MB-30. Adhesive pads fail below freezing and must not be used. If the radio signal through the wall panel is weak, place a repeater just outside the door.

## Defrost cycle suppression

Evaporator defrost cycles cause short temperature spikes that do not reflect product temperature. When defrost suppression is enabled, an alarm is raised only if the temperature stays above the threshold for longer than the configured delay. The default delay is 25 minutes and the maximum is 60 minutes. All raw readings are still recorded, so audit reports show the spikes.

## Backfill after lost coverage

When the logger reconnects, it uploads the buffered readings from oldest to newest while continuing to send live values. A full buffer takes about two hours to transfer. Alarms are evaluated on backfilled data and are marked as delayed in the Console.

## Error codes

### E13 Condensation detected

Moisture is present inside the housing. Remove the logger from service, let it dry open at room temperature for 24 hours, fit a new gasket and run a verification check before reinstalling.

### E14 Low battery

The TH-300 raises E14 when the estimated remaining capacity drops below 15 percent. Replace the pack within 30 days.

### E15 Buffer full

The logger has had no gateway contact for so long that no space remains. Because overwrite is disabled by default, new readings are discarded until the buffer is uploaded or overwrite is enabled on the device page.

### E32 Clock not synchronised

Timestamps are estimated until the logger reaches a gateway with network time. Review such records before including them in a compliance report.

## Compliance records

The Console produces a signed PDF temperature report per logger and per calendar month. Readings cannot be edited. Comments explaining an excursion can be added by users with the Quality role, and each comment keeps its author and time.
