# StrataSense TH-210 Product Manual

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## Overview

The StrataSense TH-210 is a temperature and humidity sensor with a detachable external probe. It is intended for places where the electronics should stay outside the measured space or where splashing water is expected, for example wash-down bays, chilled loading docks, brine tanks and the inside of reefer staging rooms. The order code is KS-TH210-B. The probe is sold separately.

## Probes

Two probe lengths are available: KS-PRB-2M with a 2 metre cable and KS-PRB-5M with a 5 metre cable. Extension cables are not supported, because added resistance introduces an offset that cannot be calibrated out. Screw the probe connector in until the orange seal ring is fully hidden. A visible ring means the connection is not watertight.

## Specifications

- Probe temperature range: -40 to 80 degrees Celsius
- Electronics housing operating range: -20 to 55 degrees Celsius
- Temperature accuracy: plus or minus 0.3 degrees Celsius
- Relative humidity accuracy: plus or minus 2.5 percent RH
- Enclosure rating: IP65 with probe attached or with the blanking cap fitted
- Default reporting interval: 15 minutes
- Onboard buffer: 8,000 readings

## Power

The TH-210 uses a single 3.6 volt lithium thionyl chloride cell, size A, part number KS-BAT-LT36. Expected life is five years at the default 15 minute interval. This cell chemistry has a very flat discharge curve, so the remaining capacity shown in the Console is an estimate based on elapsed transmissions rather than on voltage alone. After changing the cell, press Reset battery counter on the device page, otherwise the estimate stays low.

## Mounting

Fix the housing to a flat surface with the two screws provided or with bracket KS-MB-11. Route the probe cable downward from the housing so that condensation drips off before reaching the connector. Keep the cable at least 20 centimetres away from variable frequency drive wiring to avoid electrical noise.

## Pairing

Open join mode on the gateway in Kestrelline Console, then hold the front button on the TH-210 for 5 seconds until the LED flashes blue. Pairing with the probe disconnected is possible, but the sensor will immediately report E12.

## Error codes

### E11 Sensing element fault

The probe returns an impossible value. Swap in a known good probe. If the fault follows the probe, discard it; if it stays with the housing, request a replacement unit.

### E12 Probe not detected

No probe answers on the connector. Unscrew the probe, check the pins for green corrosion, dry the connector and reattach it. E12 also appears if the blanking cap is fitted while the sensor is active.

### E14 Low battery

The TH-210 raises E14 when the cell voltage under transmit load falls below 3.1 volts. Plan a cell change within two weeks. In very cold rooms this warning could appear too early on older firmware, so update before replacing a nearly new cell.

### E21 Mesh join failed

No gateway accepted the sensor. Check join mode, gateway capacity and radio obstructions.

## Humidity limitations

Humidity is measured at the probe tip. Continuous exposure above 95 percent RH can saturate the element and cause readings that stick near 100 percent for several hours. This recovers on its own once the probe dries and does not indicate damage. In permanently wet locations, disable humidity alerts and monitor temperature only.

## Maintenance

Inspect the seal ring and cable jacket every six months. Replace any probe with cracks, kinks or exposed shielding. Clean the probe tip with lukewarm water only, and let it dry for ten minutes before relying on the readings again.
