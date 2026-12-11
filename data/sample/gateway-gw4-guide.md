# Relay GW-4 and GW-4X Gateway Installation Guide

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## Models

Kestrelline offers two gateways that look almost identical. Check the label on the underside before ordering accessories.

The Relay GW-4 (KS-GW4-A) connects through Ethernet or Wi-Fi and supports up to 120 sensors. It has no internal battery and no cellular modem.

The Relay GW-4X (KS-GW4X-A) supports up to 250 sensors, adds an LTE modem with a SIM slot, and contains a backup battery that keeps it running for about 6 hours during a power cut.

## Power

Both models accept Power over Ethernet according to 802.3af, or the 12 volt adapter KS-PSU-12. If both are connected, the gateway prefers PoE and treats the adapter as a standby source.

## Placement

Mount the gateway high, ideally 4 metres or more above the floor, in the middle of the area it serves. Avoid placing it behind steel racking filled with liquids, inside metal cabinets or next to Wi-Fi access points. A typical gateway covers about 3,000 square metres of open racking, but run the signal survey in the Console before fixing it permanently.

## Network requirements

The gateway needs only outbound connections. Allow TCP port 8883 to the Kestrelline cloud and UDP port 123 for time synchronisation. No inbound firewall rules and no port forwarding are required. HTTP proxies that inspect TLS traffic are not supported, because the gateway pins the cloud certificate.

## First setup

Connect power, wait until the LED turns solid white, then scan the QR code on the label from the Console to claim the device. Claiming a gateway that already belongs to another organisation is refused; contact support to release it.

## Offline buffering

If the uplink is lost, the gateway stores sensor readings for up to 72 hours and forwards them in order once the connection returns. Sensors with their own buffer keep a copy as well.

## LED states

- Solid white: starting up
- Solid green: online
- Blinking green: join mode is open
- Amber: online with warnings, or running on backup battery
- Red: no cloud connection

## Error codes

### G-101 No uplink

Neither Ethernet, Wi-Fi nor LTE has a working route. Check cabling, switch port and VLAN assignment.

### G-114 Device certificate rejected

The cloud refused the gateway certificate, usually because it has expired after the unit was stored unpowered for more than 18 months. Connect the gateway by Ethernet and hold the service button for 3 seconds to request a new certificate.

### G-120 Sensor table full

The gateway has reached its sensor limit and rejects new pairings. Remove retired sensors or add a second gateway.

### G-207 Local storage nearly full

Less than 10 percent of the offline buffer remains. Restore the uplink before data is lost.

### G-310 SIM not registered

GW-4X only. The LTE modem cannot register on a network. Check that the SIM PIN is disabled and the data plan is active.

## Factory reset

Hold the service button for 12 seconds until the LED turns off. A factory reset erases the network configuration and the offline buffer. Paired sensors stay linked to your organisation and rejoin automatically after the gateway is claimed again.
