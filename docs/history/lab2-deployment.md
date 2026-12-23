# Lab 2 deployment and API Gateway (superseded)

> Lab 2 instructions, kept for reference. To run the current system, use the
> [README quick start](../../README.md#quick-start-lab-5). Since Lab 4, services call each other
> over gRPC through the Message Broker, the Gateway serves players only, and the old
> `http://gateway:8080/<service>` routes return `404`.

## Running the system

Every service is published on DockerHub as a **public image tagged with its version**. The team
deployment in [`deploy/legacy/docker-compose.lab2.yml`](../../deploy/legacy/docker-compose.lab2.yml) runs those images directly.
It uses no Dockerfiles and builds nothing. Each domain service gets its own PostgreSQL 16 database,
persisted in a named volume; the stateless Gateway needs no database.

### Requirements

- Docker with Docker Compose v2 (Docker Desktop on Windows and macOS)
- Free host ports `8080` (API Gateway) and `8002` (Game Service WebSocket). The other services
  are not published: everything goes through the gateway
- Internet access on the first run, to pull the images

### Published images for the default Lab 2 Compose file

| Service | Owner | Image | Version | Port | Postman collection |
| --- | --- | --- | --- | --- | --- |
| Player Service | Islam Abu Koush | [`geografix/player-service`](https://hub.docker.com/r/geografix/player-service) | `2.0.2` | `8001` | [`postman/player-service.postman_collection.json`](../../postman/player-service.postman_collection.json) |
| Game Service | Islam Abu Koush | [`geografix/game-service`](https://hub.docker.com/r/geografix/game-service) | `2.0.1` | `8002` | [`postman/game-service.postman_collection.json`](../../postman/game-service.postman_collection.json) |
| Exam Service | Ilico Artemie | [`artflow/exam-service`](https://hub.docker.com/r/artflow/exam-service) | `2.0.0` | `8003` | [`postman/exam-service.postman_collection.json`](../../postman/exam-service.postman_collection.json) |
| World Service | Ilico Artemie | [`artflow/world-service`](https://hub.docker.com/r/artflow/world-service) | `2.0.0` | `8004` | [`postman/world-service.postman_collection.json`](../../postman/world-service.postman_collection.json) |
| Zombie Service | Roenco Maxim | [`unstoppabledestroyer/zombie-service`](https://hub.docker.com/r/unstoppabledestroyer/zombie-service) | `2.0.0` | `8005` | [`postman/zombie-service.postman_collection.json`](../../postman/zombie-service.postman_collection.json) |
| Resource Service | Roenco Maxim | [`unstoppabledestroyer/resource-service`](https://hub.docker.com/r/unstoppabledestroyer/resource-service) | `2.0.0` | `8006` | [`postman/resource-service.postman_collection.json`](../../postman/resource-service.postman_collection.json) |
| Base Service | Gancear Nichita | [`nnick34567890/base-service`](https://hub.docker.com/r/nnick34567890/base-service) | `2.1.2` | `8007` | [`postman/base-service.postman_collection.json`](../../postman/base-service.postman_collection.json) |
| Crafting Service | Gancear Nichita | [`nnick34567890/crafting-service`](https://hub.docker.com/r/nnick34567890/crafting-service) | `2.1.2` | `8008` | [`postman/crafting-service.postman_collection.json`](../../postman/crafting-service.postman_collection.json) |
| Gateway Service | Ilico Artemie | [`artflow/gateway`](https://hub.docker.com/r/artflow/gateway) | `2.1.0` | `8080` | [`postman/gateway.postman_collection.json`](../../postman/gateway.postman_collection.json). Every collection goes through the gateway |

Each owner adds a row here when their service is published, together with its block in
`deploy/legacy/docker-compose.lab2.yml`. Service ports are internal to the Docker network since Lab 2;
`docker compose --project-directory deploy -f deploy/legacy/docker-compose.lab2.yml -f deploy/legacy/docker-compose.lab2.direct-ports.yml up -d` publishes them
for debugging.

### Start

```bash
python deploy/generate-env.py
docker compose --project-directory deploy -f deploy/legacy/docker-compose.lab2.yml up -d
docker compose --project-directory deploy -f deploy/legacy/docker-compose.lab2.yml ps        # every *-db is healthy and every service is Up
```

- Gateway health: `GET http://localhost:8080/health`
- Health of every service, through the gateway: `GET http://localhost:8080/health/upstreams`
- One service: `GET http://localhost:8080/<service>/api/v1/health`, e.g. `/exam-service/api/v1/health`
- Gateway Swagger UI: `http://localhost:8080/gateway/docs`. Service Swagger UIs (`:8003/docs`,
  `:8004/docs`) need the direct-ports override above
- Each service applies its database migrations on startup, so a fresh volume is usable at once.
  Data survives `docker compose down`. Only `docker compose down -v` deletes it.
- `SERVICE_JWT_SECRET` must be the **same for every service**, since they sign and verify each other's
  service tokens with it. `GATEWAY_IDENTITY_SECRET` (at least 32 characters) is shared by the gateway
  and every service that trusts its identity headers.

### Database scripts

The schema for each database is published in [`deploy/db/`](../../deploy/db/), so the stack can create a
database without anyone cloning a private repository. Each file is mounted into its Postgres
container's `/docker-entrypoint-initdb.d/`, which runs only on a first, empty volume; every service
also applies its own schema at boot, so an existing database is left alone either way.

### Testing a service

Start the published Lab 5 stack and generate a private fixture environment
before running a collection. The [Postman setup guide](../../postman/README.md) lists
the individual collections, the full team run and the native gRPC examples.

### Running only part of the team's stack

Every service treats an **empty** `*_SERVICE_URL` as *not deployed* and mocks that dependency: the
call is logged rather than sent, and a deterministic answer comes back. So any subset of the eight
services runs on its own, and pointing a variable at a real service removes the mock with no code
change. What each mock returns is documented in that service's own README.

### Test

Use Collection Runner for the [combined Lab 5 suite](../../postman/lab5.postman_collection.json)
or any individual service collection. For command-line runs, use the
[Newman runner instructions](../../postman/README.md#execute-actual-postman-assertions-from-the-terminal).

### Optional dependency mocks

A service whose URL is empty in `deploy/.env` is **mocked by its callers**: the request or event is
logged as `[mock <service>]` with a contract-shaped response instead of being sent. So any subset of
the team's services can run on its own, and connecting a real one means setting its URL. Game
Service validates real Player Service tokens through `PLAYER_JWKS_URL`; its development-token route
remains available only while `AUTH_DEV_TOKENS=true`.

Inside the stack Exam Service already calls World Service. Passing an exam whose course unlocks a
wing, such as `math-101` or `pad-201`, opens that wing in the player's lobby.

---

## API Gateway (Lab 2)

The gateway ([`gateway-service`](../../gateway-service), Python) is the **single point of entry**. Every REST request,
from the client and between services, goes through it. Its README is the full reference. These are
the rules every service relies on.

### Routing

| Style | Example | Used by |
| --- | --- | --- |
| Contract path | `GET /api/v1/courses` → Exam | The client: the paths of this contract, unchanged |
| Service prefix | `POST /world-service/api/v1/events` → World `/api/v1/events` | Services calling each other, and paths every service has (`/events`, `/health`, `/ready`) |

A service's `<NAME>_SERVICE_URL` is `http://gateway:8080/<name>-service`. HTTP clients must
**append** the path to that base and not replace it: `new URL(path, base)` in TypeScript drops the
prefix. Paths no service owns get `404 ROUTE_NOT_FOUND`.

### Authentication: verified at the gateway, never forwarded

The gateway verifies every token: player tokens with Player Service's JWKS (RS256), service
tokens with `SERVICE_JWT_SECRET` (HS256, `aud` = the target, e.g. `exam-service`; the short
`exam` and `gateway` are accepted). A protected route without a valid token gets `401` there.
**`Authorization` is not forwarded.** The service receives the verified caller in signed headers:

| Header | Value |
| --- | --- |
| `X-Auth-Kind` | `player` or `service` |
| `X-Auth-Subject` | player id, or calling service name |
| `X-Auth-Roles` | comma-separated roles |
| `X-Auth-Username` | player username (empty for services) |
| `X-Auth-Timestamp` | Unix seconds at signing |
| `X-Auth-Signature` | hex HMAC-SHA256 of the canonical string, keyed with `GATEWAY_IDENTITY_SECRET` |

Canonical string: `v1`, kind, subject, roles, username, timestamp, `X-Request-Id`, joined by `\n`.
A service recomputes the HMAC, compares it in constant time, rejects timestamps older than 60
seconds, and ignores `Authorization` entirely. The gateway drops any `X-Auth-*` header a client
sends. Services still verifying tokens themselves are listed in `GATEWAY_LEGACY_AUTH_SERVICES` and keep
receiving the token until they migrate: see
[`docs/lab2-gateway-migration.md`](../../docs/lab2-gateway-migration.md).

### WebSockets: negotiated, never carried

`GET /ws/v1/lobbies/{lobby_id}` on the gateway (player token) answers
`{ "url": "ws://<game>/ws/v1/lobbies/{lobby_id}?token=…", "expires_at": … }`. The client opens the
socket **directly on Game Service** (`GAME_WS_PUBLIC_URL`, port `8002`), so a long-lived stream
never occupies the gateway. A socket opened on the gateway gets one `redirect` message and close
code `4302`.

### Timeouts and concurrency limits

The gateway and every service bound their work and say so in the error envelope:

| Status | Code | Meaning |
| --- | --- | --- |
| `429` | `CONCURRENCY_LIMIT_REACHED` | Too many requests in progress (gateway, one service through the gateway, or the service itself). `Retry-After: 1` |
| `504` | `TASK_TIMEOUT` | The request did not finish within the task timeout |
| `504` | `UPSTREAM_TIMEOUT` | The gateway gave up waiting for the service |
| `503` | `DEPENDENCY_UNAVAILABLE` | The gateway cannot reach the service |

### Releases

Every repository publishes from GitHub Actions on merge to `main`: `<owner>/<service>:<version>`
and `:latest`. The major version is the lab number (`2.x.y` for Lab 2), and a published version is
never overwritten.
