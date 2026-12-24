# GreenGrid SLI, SLO, and Error Budget

## Service Level Indicator

The GreenGrid availability SLI is the percentage of successful HTTP health probes:

```promql
avg_over_time(probe_success{job="greengrid-health"}[30d]) * 100
```

Prometheus Blackbox Exporter sends HTTP requests to `http://greengrid:5000/health`. A probe is successful only when the health endpoint returns HTTP 200. A Prometheus target being `UP` is not an availability SLI because it does not prove that `/health` is healthy.

## Service Level Objective

- SLO: 99% availability over a rolling 30-day period
- Target: 99 successful health probes out of every 100 probe observations
- Measurement window: 30 days
- 30-day period: 43,200 minutes
- Error budget: 1% of 43,200 minutes
- Allowed downtime: 432 minutes
- Allowed downtime: 7.2 hours

Solar facility status is not part of the availability SLI. A warning or offline solar facility can be valid data while the portal itself remains available.

## Error Budget

The error budget is the permitted failed availability budget before the SLO is breached:

```text
Error budget = 100% - 99% = 1%
Monthly budget = 43,200 minutes * 1% = 432 minutes
```

At 99% availability, the service may be unhealthy for up to 432 minutes in the 30-day measurement window. Teams should slow feature deployment or prioritize reliability when the remaining error budget approaches zero.

## Measurement Notes

- The `probe_success` metric is produced by Prometheus Blackbox Exporter.
- The `/health` endpoint remains separate from `/metrics`; a simulated 503 from `/health` does not necessarily stop metric scraping.
- If the application is intentionally down, zero observations may be ambiguous. Use Grafana and Prometheus alert status to verify the event.
