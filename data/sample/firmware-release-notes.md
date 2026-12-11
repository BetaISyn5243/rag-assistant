# Firmware Release Notes 2026

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## How updates are rolled out

Updates are offered in Kestrelline Console under Fleet and Updates. By default they install automatically during the maintenance window between 01:00 and 04:00 local site time. Administrators can postpone a release for up to 60 days. Security releases can be postponed for no more than 7 days. Update gateways before sensors.

## Gateway firmware 2.8.0 (September 2026)

- Added support for 802.1X authentication on the wired Ethernet port.
- The signal survey now shows the second best gateway for every sensor.
- Reduced start-up time from about two minutes to 45 seconds.
- Fixed a memory leak that restarted GW-4 units with more than 100 sensors roughly once a week.

Known issue in 2.8.0: on the GW-4X, switching from LTE back to Ethernet can take up to ten minutes. No data is lost during the delay. A fix is planned for 2.8.1.

## Gateway firmware 2.7.1 (June 2026)

Security release. Closed a flaw in the local diagnostics page that allowed a user on the same network to read the Wi-Fi password. The diagnostics page is now disabled by default and, when enabled, switches itself off after 30 minutes. We recommend changing the Wi-Fi password on sites that ran an earlier version.

## Gateway firmware 2.6.0 (February 2026)

- Added backfill support for loggers with large onboard buffers, required for the TH-300.
- Added the G-207 warning for a nearly full offline buffer.
- Removed support for TLS 1.1.

## Sensor firmware 3.4.2 (October 2026)

- TH-210: fixed false E14 low battery warnings in rooms colder than -15 degrees Celsius.
- TH-300: backfill transfer is now about 30 percent faster.
- VB-50: no changes.

## Sensor firmware 3.4.0 (August 2026)

- TH-200 and TH-210: added an adaptive reporting mode that shortens the interval to 1 minute while a temperature threshold is exceeded, then returns to normal.
- VB-50: added the E41 loose mounting detection.
- All sensors: join attempts now back off progressively to save battery when no gateway is available.

Known issue in 3.4.0: TH-200 sensors may report a humidity value of zero for one reading directly after the update. Delete the point from charts by enabling the Hide outliers option.

## Sensor firmware 3.3.0 (April 2026)

- TH-300: raised the maximum defrost suppression delay from 45 to 60 minutes.
- VB-50: running threshold became configurable.
- TH-200: the green heartbeat LED can now be switched off.

## Rolling back

Sensor firmware cannot be rolled back. Gateway firmware can be rolled back one version from the device page within 14 days of the update. Rolling a gateway back below 2.6.0 is blocked if any TH-300 logger is paired with it.

## Before you update a large site

Check the Fleet and Updates page for sensors that were skipped last time, typically because of a weak battery or poor signal. For sites with more than 200 sensors, expect the rollout to spread over two or three nights, since each gateway updates only a few devices at once. Alarms stay active throughout, apart from the short restart of each individual sensor.
