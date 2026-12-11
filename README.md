# Docker Compose: Production-Style Demo Stack

```
Browser ──► proxy (Nginx :8080) ──► app (Flask + Gunicorn) ──► db (Postgres)
            └──── frontend network ────┘    └──── backend network (internal) ────┘
```

## Run it
```bash
cp .env.example .env
mkdir -p secrets && echo "ChangeMe123" > secrets/db_password.txt && chmod 644 secrets/db_password.txt
docker compose up -d --build --wait
curl localhost:8080          # {"message": "...", "visits": 1, "served_by": "<container-id>"}
```

## Production practices shown (point to these lines in compose.yaml)
| Practice | Where |
|---|---|
| Pinned image versions | `nginx:1.27-alpine`, `postgres:16-alpine` |
| Reverse proxy, single exposed port | `proxy` service, only it has `ports:` |
| Network isolation | `backend` is `internal: true`; proxy can't reach db |
| Secrets as files, not env vars | `secrets:` + `POSTGRES_PASSWORD_FILE` |
| Config outside the image | `.env` file + `${VAR}` substitution |
| Healthchecks on every service | `healthcheck:` blocks |
| Start order by health, not just start | `depends_on: condition: service_healthy` |
| Self-healing | `restart: unless-stopped` |
| Persistent data | named volume `db_data` |
| Resource limits | `deploy.resources.limits` |
| Log rotation | `logging` in `x-defaults` |
| DRY config | YAML anchor `x-defaults` / `<<: *defaults` |
| Non-root container, prod server | `app/Dockerfile` (`USER appuser`, Gunicorn) |

## Classroom exercises
```bash
docker compose ps                          # see health status
docker compose logs -f app                 # follow logs
docker compose up -d --scale app=3 && docker compose restart proxy
curl localhost:8080; curl localhost:8080   # "served_by" changes = load balancing
docker compose stop db                     # watch app turn "unhealthy"
docker compose start db                    # and recover
docker compose exec proxy ping -c1 db      # fails: network isolation works
docker compose down && docker compose up -d   # visit count survives (volume)
docker compose down -v                     # removes the volume: data gone
```
