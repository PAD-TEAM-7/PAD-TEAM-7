# Lab 2 database scripts

> The Lab 5 stack does not mount these files. Every service creates and migrates its own
> schema at start-up, so a fresh volume is usable without them. They remain for the
> [Lab 2 deployment](../legacy/docker-compose.lab2.yml) and as a readable snapshot of the early
> schemas; the service repositories hold the current migrations.

| File | Database | Service |
| --- | --- | --- |
| [`player_db.sql`](./player_db.sql) | `player_db` | Player Service |
| [`game_db.sql`](./game_db.sql) | `game_db` | Game Service |
| [`base_db.sql`](./base_db.sql) | `base_db` | Base Service |
| [`crafting_db.sql`](./crafting_db.sql) | `crafting_db` | Crafting Service |

The other four services never added a script; their own migrations create their schema. Every statement is `CREATE ... IF NOT EXISTS`, so applying a script twice is a no-op.
The Lab 2 deployment mounted each file into its Postgres container's `/docker-entrypoint-initdb.d/`,
which runs only when the data volume is empty.

## Opening a database in the Lab 5 stack

Database ports are not published on the host. Open `psql` inside the container instead. The user
and database follow the service name (`player` / `player_db`, `game` / `game_db`, …):

```sh
docker compose -f deploy/docker-compose.yml exec player-db psql -U player -d player_db
```

`player-db` is the writer until a [failover](../../README.md#postgresql-replication-and-failover)
promotes a standby; `player-db-replica-1` and `-2` are read-only standbys. Check with
`SELECT pg_is_in_recovery();` (`f` on the writer).
