# Calibration and Verification Procedure

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its products do not exist.

## Scope

This procedure explains how field technicians check that installed Kestrelline sensors still measure correctly. Verification compares a sensor against a reference instrument. Adjustment means entering an offset in the Console. Both are recorded in the device history. Procedure identifier: KS-PROC-CAL-07.

## Intervals

- TH-200 and TH-210: verify every 12 months.
- TH-300: verify every 6 months, because it is used for regulated goods.
- VB-50: verify every 24 months.

Verify immediately, regardless of the schedule, after a sensor has been dropped, after condensation has been found inside the housing, or when its readings differ noticeably from neighbouring devices.

## Equipment

The reference thermometer must have a valid certificate from an accredited laboratory and an uncertainty of 0.1 degrees Celsius or better. For humidity checks use a portable chamber with saturated salt references at 33 and 75 percent RH. For vibration sensors use a handheld calibrator producing 10 mm/s RMS at 80 Hz.

## Temperature verification

Place the reference probe within 5 centimetres of the sensing element, inside the same insulated box. Allow both to settle for at least 30 minutes with the lid closed. Record three pairs of readings, five minutes apart, and average the differences.

If the average difference is within the published accuracy of the model, mark the sensor as passed and change nothing. If it exceeds the accuracy but is no larger than 1.0 degrees Celsius, enter a correction offset on the device page and repeat the verification once. If the difference is larger than 1.0 degrees Celsius, do not adjust it. Take the sensor out of service and open a return request.

## Humidity verification

Seal the probe or sensor in the chamber and wait 90 minutes at each salt point. A deviation of more than 5 percent RH at either point means the device fails. Humidity offsets may be entered only by technicians who have completed the metrology course.

## Vibration verification

Attach the VB-50 to the calibrator with its normal stud and trigger a manual capture. The reported RMS velocity must lie between 9.5 and 10.5 mm/s. The VB-50 has no field adjustment; units outside this band are returned to the factory.

## Labelling and records

After a successful verification, attach a label showing the date, the technician initials and the next due date. In the Console, open Devices, then Calibration, and upload a photo of the reference certificate. Records are retained with the device history even if the sensor is later moved to another site.

## Excursions found during verification

If a TH-300 fails verification, inform the site quality manager within one business day. The quality manager decides whether goods stored since the last successful check are affected. Technicians must not make this judgement themselves and must not delete or annotate historical readings on their own.

## Reminders

The Console sends a reminder 30 days before a verification is due. Overdue devices are marked with a grey badge, but they keep measuring and alarming normally.
