# Incident Runbook: Cloud Ingestion Pipeline

> SAMPLE DATA: this document is entirely invented for a software demo. Kestrelline Sensing and its systems do not exist.

## When to use this runbook

Use it when sensor readings are delayed or missing in Kestrelline Console for more than one customer. A single site with missing data is normally a local gateway or network problem and belongs to customer support, not to the platform on-call engineer. Runbook identifier: KS-RB-ING-02.

## Severity levels

- SEV1: no readings are being ingested for any customer, or data has been lost.
- SEV2: readings are delayed by more than 15 minutes, or alarms are not being sent.
- SEV3: degraded performance without customer-visible delay.

## Roles and communication

The on-call engineer acknowledges a page within 10 minutes. If nobody acknowledges, the page escalates to the secondary and, after another 10 minutes, to the engineering manager. For SEV1 and SEV2, appoint an incident commander who coordinates and does not debug. Post a status page update every 30 minutes for SEV1 and every 60 minutes for SEV2, even if there is nothing new to report.

## ALRT-ING-01: consumer lag

This alert fires when the oldest unprocessed message is more than 5 minutes old. Check whether a deployment happened in the last hour and roll it back if so. Otherwise scale the ingest workers from the usual 6 replicas to 12. Do not go above 12, because each worker holds database connections and the pool will be exhausted.

## ALRT-ING-04: broker connections dropping

This alert fires when more than 20 percent of gateways disconnect within five minutes. First check the certificate expiry dashboard. If the broker certificate has expired, follow the emergency rotation steps below. Gateways buffer readings locally while disconnected, so a short broker outage delays data but does not lose it.

## ALRT-DB-02: database disk usage

This alert fires at 85 percent disk usage on the time series database. Run the partition maintenance job to compress partitions older than 30 days. If usage is still above 85 percent, extend the volume by 20 percent. Never delete partitions by hand during an incident.

## Emergency certificate rotation

Only two people may perform this: the platform lead or the security on-call. Retrieve the signing key from the vault using the break-glass procedure, issue a new broker certificate valid for 90 days, and reload the brokers one at a time. Wait until connection counts recover before reloading the next one.

## Replaying messages

If messages were rejected because of a software bug, they are kept in the dead letter queue for seven days. After the fix is deployed, replay them with the replay tool in batches of 10,000 and watch consumer lag between batches. Replayed readings do not trigger customer notifications unless the flag for delayed alarms is set.

## Closing the incident

Declare the incident resolved only after lag has stayed below one minute for 30 minutes. Write a blameless post-incident review within five business days for every SEV1 and SEV2. The review must list a timeline, the contributing causes and action items with named owners.

## Contacts

Platform on-call is reached through the paging tool, service name ingest-platform. Customer support has its own queue and should be given a plain-language summary that they can forward to customers.
