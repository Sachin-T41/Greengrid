# GreenGrid Monitoring Phase 6

## Components

- Prometheus: metrics collection and alert rule evaluation
- Grafana: dashboards and metrics visualization
- Node Exporter: EC2 CPU and memory metrics
- Prometheus Flask Exporter: Flask request metrics
- Blackbox Exporter: HTTP `/health` availability probes
- Alertmanager: approved webhook notification routing

## Security

Monitoring ports are bound to `127.0.0.1`:

- Grafana: `3000`
- Prometheus: `9090`
- Node Exporter: `9100`

Use SSH port forwarding for local access. Grafana password and webhook destination are environment variables or secrets; they are not committed to source control.

## Grafana credentials

Set these values outside source control before starting monitoring:

```bash
export GRAFANA_ADMIN_PASSWORD='approved-strong-password'
export GRAFANA_ADMIN_USER='admin'
export ALERTMANAGER_WEBHOOK_URL='https://approved.example/green-grid-alerts'
```

The webhook URL must be approved and tested. The default Alertmanager destination is unreachable and must not be treated as a working notification.

## Deployment files

The application uses `docker-compose.yml`. Monitoring uses `docker-compose.monitoring.yml` and the shared external network `greengrid-network`.

## SSH forwarding

Run locally:

```bash
ssh -i /approved/key/path -L 3000:127.0.0.1:3000 -L 9090:127.0.0.1:9090 ubuntu@<EC2_PUBLIC_IP>
```

Then open:

- Grafana: `http://127.0.0.1:3000`
- Prometheus: `http://127.0.0.1:9090`

## Validation

On the local machine:

```bash
cd Greengrid
docker compose -f docker-compose.yml config
docker compose -f docker-compose.monitoring.yml config
```

On EC2:

```bash
cd /opt/greengrid/app
sudo docker compose up -d --build
sudo docker compose -f docker-compose.monitoring.yml up -d
sudo docker compose ps
sudo docker compose -f docker-compose.monitoring.yml ps
curl --fail --silent http://127.0.0.1/health
curl --fail --silent http://127.0.0.1/metrics
```

## Prometheus targets

Open Prometheus and use **Status > Target health**. The targets should include:

- `greengrid`
- `node-exporter`
- `prometheus`
- `greengrid-health`

All intentional targets should be `UP`.

## Logs

```bash
sudo docker compose logs --tail=200 greengrid
sudo docker compose -f docker-compose.monitoring.yml logs --tail=200 prometheus
sudo docker compose -f docker-compose.monitoring.yml logs --tail=200 grafana
sudo journalctl -u docker --since "30 minutes ago" --no-pager
```

## Screenshot evidence

Capture:

1. `/metrics` endpoint.
2. Prometheus targets showing UP.
3. GreenGrid SRE dashboard.
4. Availability panel.
5. CPU panel.
6. Request count panel.
7. HTTP error rate panel.
8. Response-time panel.
9. Application logs with request IDs.
10. Prometheus alert rule configuration.
11. A controlled alert firing.
12. The alert resolved after restoring `/health`.
