# Prefect on Docker — DB Housekeeping Sample

Sample project that runs [Prefect 3](https://docs.prefect.io/) in Docker and schedules a PostgreSQL housekeeping job
(`hk_delete_transactions_eom()`).

## Architecture

```
┌────────────────────┐      ┌─────────────────┐      ┌──────────────────────┐
│ flow-runner        │─────▶│ prefect-server  │─────▶│ prefect-db (Postgres)│
│ flow.serve() + cron│ API  │ API + UI :4200  │      │ Prefect metadata     │
└─────────┬──────────┘      └─────────────────┘      └──────────────────────┘
          │ SQLAlchemy block
          ▼
   Your business Postgres (host/WSL, port 5435)
```

## Files

| File | Purpose |
|---|---|
| `docker-compose.yaml` | Prefect server, its Postgres metadata DB, and the flow runner |
| `Dockerfile` | Image for the flow runner (Prefect + `prefect-sqlalchemy`) |
| `requirements.txt` | Python dependencies for the flows |
| `create_block.py` | Creates the `pg-housekeeping-block` (SQLAlchemy connection to your business DB) |
| `prefect_hk_postgre.py` | Flow `Daily DB Housekeeping`: calls `hk_delete_transactions_eom()`; scheduled with `.serve()` |
| `housekeeping_flow.py` | Empty placeholder |
| `.env.example` | Template for Prefect DB credentials |

## Prerequisites

- Docker + Docker Compose
- A reachable PostgreSQL containing the function `hk_delete_transactions_eom()`

## Quick start

```bash
cp .env.example .env          # set a real PREFECT_DB_PASSWORD
docker compose up -d prefect-db prefect-server
```

Open the UI at <http://localhost:4200>.

### 1. Create the database block

The block must exist before the flow runs. Run `create_block.py` once against the dockerized server:

```bash
docker compose run --rm --no-deps \
  -e PREFECT_API_URL=http://prefect-server:4200/api \
  flow-runner python create_block.py
```

> **Important:** `create_block.py` currently uses `host="localhost"`. Inside a container that points to the
> container itself, not your Postgres. Change it to `host="host.docker.internal"` (already mapped in
> `docker-compose.yaml`), or to the Postgres container/service name if it lives in another compose network.

### 2. Start the flow runner

```bash
docker compose up -d --build flow-runner
docker compose logs -f flow-runner
```

The deployment `postgre-eom-cleanup` appears in the UI under **Deployments**, scheduled by cron
(`0 14 * * *`, i.e. 14:00 daily; timezone defaults to UTC unless configured). Trigger it manually
with **Run → Quick run** to test.

## Common commands

```bash
docker compose ps                      # status
docker compose logs -f prefect-server  # server logs
docker compose restart flow-runner     # reload after editing a flow file (rebuild if image copies it)
docker compose down                    # stop (keeps data)
docker compose down -v                 # stop and delete Prefect metadata
```

After changing any `.py` file: `docker compose up -d --build flow-runner`.

## Notes

- Port `4200` must be free. Stop any local `prefect server start` running in WSL first.
- The comment in `prefect_hk_postgre.py` says "2 AM" but the cron `0 14 * * *` means 14:00. Adjust whichever you intend.
- Don't commit real credentials. `create_block.py` has the DB password hardcoded; prefer reading it from an
  environment variable before pushing to GitHub.
- `prefecthq/prefect:3-latest` floats with new releases. Pin an exact tag (e.g. `3.x.y-python3.11`) for reproducibility.
