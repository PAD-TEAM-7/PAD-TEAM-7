# Superseded deployments

These are the Lab 2 and Lab 3 deployments, kept for reference and for their CI checks. To run the
current system, use [`deploy/docker-compose.yml`](../docker-compose.yml) as the
[README quick start](../../README.md#quick-start-lab-5) describes.

| File | Lab | Notes |
| --- | --- | --- |
| `docker-compose.lab2.yml` | 2 | Gateway on `8080`, HTTP service-to-service calls, `2.x` images |
| `docker-compose.lab2.direct-ports.yml` | 2 | Debug overlay publishing each Lab 2 service port |
| `docker-compose.lab3.yml` | 3 | Discovery, scaling and fault isolation, `3.x` images |
| `docker-compose.lab3.build.yml` | 3 | Local builds from the service submodules |

The files are unchanged from their labs, so run them from the CPR root with
`--project-directory deploy`. Their relative paths and `deploy/.env` then resolve as before:

```sh
docker compose --project-directory deploy -f deploy/legacy/docker-compose.lab3.yml up -d
```
