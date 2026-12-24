# GreenGrid Monitoring Runbook

## Incident INC-001: Solar Operations Portal Unavailable

### 1. Verify baseline health

```bash
curl --fail --silent --show-error http://127.0.0.1/health
curl --fail --silent --show-error http://127.0.0.1/metrics
```

Expected health response:

```json
{"status":"healthy","version":"v1.0.0"}
```

### 2. Trigger the controlled failure

Only perform this with explicit approval:

```bash
cd /opt/greengrid/app
sed -n 's/^SIMULATE_FAILURE=.*/&/p' /etc/greengrid/greengrid.env
sudo sed -i 's/^SIMULATE_FAILURE=.*/SIMULATE_FAILURE=true/' /etc/greengrid/greengrid.env
sudo docker compose up -d --force-recreate greengrid
```

Do not edit application source. This changes the existing environment file and recreates only the application container.

### 3. Detect the failure

Expected response:

```bash
curl -i http://127.0.0.1/health
```

It should return HTTP 503. In Prometheus, verify:

```promql
probe_success{job="greengrid-health"}
```

It should become 0. The `GreenGridApplicationDown` alert should fire after 2 minutes.

### 4. Collect evidence

```bash
sudo docker compose logs --tail=200 greengrid
sudo docker compose -f docker-compose.monitoring.yml logs --tail=200 prometheus
sudo docker compose -f docker-compose.monitoring.yml logs --tail=200 grafana
sudo docker compose -f docker-compose.monitoring.yml logs --tail=200 alertmanager
sudo journalctl -u docker --since "30 minutes ago" --no-pager
```

Application logs include request IDs. The request ID is returned in the `X-Request-ID` response header and logged with method, path, status, and duration.

### 5. Identify root cause

Check the exact failure sequence:

1. `/health` response status.
2. Container status and restart count.
3. Application logs for `Controlled failure simulation enabled`.
4. Prometheus `probe_success` and `up` values.
5. CPU and memory from Grafana or Prometheus.

The `/metrics` endpoint may remain available while `/health` returns 503.

### 6. Restore service

```bash
sudo sed -i 's/^SIMULATE_FAILURE=.*/SIMULATE_FAILURE=false/' /etc/greengrid/greengrid.env
sudo docker compose up -d --force-recreate greengrid
curl --fail --silent --show-error http://127.0.0.1/health
```

Verify `probe_success` returns 1 and `GreenGridApplicationDown` returns to normal.

## Alerting Notes

Prometheus evaluates the alert rules. Alertmanager routes firing and resolved alerts to the configured approved webhook destination. Prometheus rules do not send notifications by themselves. A notification destination is working only after a firing and resolved alert are tested against the approved endpoint.

## High CPU

```promql
100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m])))
```

The alert fires above 80% for 5 minutes.

## High HTTP Error Rate

```promql
sum(rate(flask_http_request_total{status=~"5.."}[5m]))
/
sum(rate(flask_http_request_total[5m]))
```

The alert includes sufficient request traffic and fires when 5xx responses exceed 5% for 5 minutes.
