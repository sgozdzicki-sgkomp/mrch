# MariaDB Replication Health Checker

A lightweight web application that monitors MariaDB replication status and provides HTTP health check endpoints.

## Features

- Returns HTTP 200 when replication is healthy
- Returns HTTP 500 when replication has issues
- JSON response with status details
- Docker support with health checks
- Minimal dependencies

## Quick Start

### 1. Create Database User

On your MariaDB replica, create a monitoring user:

```sql
CREATE USER 'repl_monitor'@'%' IDENTIFIED BY 'your-secure-password';
GRANT REPLICATION CLIENT ON *.* TO 'repl_monitor'@'%';
FLUSH PRIVILEGES;
```

### 2. Configure Environment

Copy the example environment file and edit it:

```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Build and Run

Using Docker Compose:

```bash
docker-compose up -d
```

Or build manually:

```bash
docker build -t mariadb-repl-check .
docker run -d \
  -p 8080:8080 \
  -e DB_HOST=your-replica-host \
  -e DB_USER=repl_monitor \
  -e DB_PASSWORD=your-password \
  mariadb-repl-check
```

## Usage

Check replication status:

```bash
# Should return 200 if healthy, 500 if not
curl http://localhost:8080/health

# Example healthy response:
# {"status":"healthy","message":"Replication OK (lag: 0s)"}

# Example unhealthy response:
# {"status":"unhealthy","message":"IO: Yes, SQL: No"}
```

## Integration with Monitoring

### Kubernetes Liveness/Readiness Probe

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 10
  periodSeconds: 30
```

### Docker Swarm Health Check

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
  interval: 30s
  timeout: 3s
  retries: 3
```

### Prometheus Monitoring

Use blackbox_exporter to monitor the endpoint:

```yaml
- job_name: 'mariadb-replication'
  metrics_path: /probe
  params:
    module: [http_2xx]
  static_configs:
    - targets:
      - http://mariadb-repl-check:8080/health
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| DB_HOST | Yes | localhost | MariaDB replica hostname |
| DB_PORT | No | 3306 | MariaDB port |
| DB_USER | Yes | repl_monitor | Database user |
| DB_PASSWORD | Yes | - | Database password |

## Response Codes

- **200 OK**: Replication is working (both IO and SQL threads running)
- **500 Internal Server Error**: Replication issues or connection problems

## Files

- `app.py` - Main application
- `Dockerfile` - Container image definition
- `docker-compose.yml` - Compose manifest
- `requirements.txt` - Python dependencies
- `.env.example` - Example environment configuration

## Security Notes

- The monitoring user only needs `REPLICATION CLIENT` privilege
- Run as non-root user inside container
- Use strong passwords
- Consider network isolation using Docker networks
- Use secrets management for production deployments