# AI Service Database Scripts

This directory contains PostgreSQL initialization scripts for `ai-service`.

## Files

- `migration/V1__init_ai_service_schema.sql`: creates tables, constraints, and indexes.
- `migration/V2__seed_ai_service_reference_data.sql`: writes an initialization log row.
- `run-migrations.ps1`: runs SQL migrations with `psql`.

## Default Connection

The current `code/docker-compose.yml` uses:

```text
database: smartlearn
username: smart
password: smartpass
container host: postgres
port: 5432
```

The compose file does not expose PostgreSQL to the Windows host by default. To run from Windows with `psql`, add a port mapping to the `postgres` service first:

```yaml
ports:
  - "5432:5432"
```

Then run:

```powershell
cd F:\smart_learn\smart_learn\script
.\db\run-migrations.ps1
```

If `psql` is not installed but Python is available, use the lightweight runner:

```powershell
cd F:\smart_learn\smart_learn\script
$env:PGHOST="localhost"
$env:PGPORT="5432"
$env:PGDATABASE="smartlearn"
$env:PGUSER="smart"
$env:PGPASSWORD="smartpass"
python .\db\run-migrations.py
```

If running inside the postgres container, apply the SQL files in order:

```bash
psql -U smart -d smartlearn -v ON_ERROR_STOP=1 -f /path/to/V1__init_ai_service_schema.sql
psql -U smart -d smartlearn -v ON_ERROR_STOP=1 -f /path/to/V2__seed_ai_service_reference_data.sql
```

## Flyway

The SQL files follow Flyway naming rules and can be moved directly into a standard Flyway migration directory:

```text
db/migration/
```
