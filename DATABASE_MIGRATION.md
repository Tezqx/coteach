# Move CoTeach from Render SQLite to durable PostgreSQL

The app already selects PostgreSQL when `DATABASE_URL` starts with `postgres://`
or `postgresql://`. There is no separate Supabase API key in the frontend.

## Preserve the currently running database first

Do not redeploy the web service or change its environment until its existing
SQLite database has been backed up. A new deployment may discard the old
ephemeral filesystem. If the instance offers no shell/SSH access, arrange a
source export before proceeding; a new empty PostgreSQL database does not
recover old accounts or lesson history. Do not place database dumps in GitHub.

Where server shell access is available, create a consistent SQLite snapshot
using Python's `sqlite3.Connection.backup`, with the existing DB_PATH as source.
Copy the snapshot to private storage. Confirm counts before switching:

```bash
python scripts/migrate_sqlite_to_postgres.py /private/path/coteach-backup.db --check
```

The snapshot contains password hashes and private lesson data; keep it private.
Pause new lesson submissions/signups while taking the final snapshot and
switching databases so writes cannot be lost during the handover.

## Connect Supabase PostgreSQL

Create or choose the intended Supabase project on the Free plan. Get the
PostgreSQL connection string from its Connect dialog. When the Render network
needs IPv4, use the **Session pooler**, normally port **5432**; do not select
transaction pooling for this migration. Require TLS (`sslmode=require`).
Use the private server/owner connection. CoTeach enables row-level security on
its PostgreSQL tables and grants no browser Data API policies; the app performs
account authorization on its server. Do not expose this connection string or
create anonymous read policies for account, session or lesson tables.
Supabase's Free tier can pause after a week of inactivity; it is independent
of Render redeploys, but it is not a guarantee of uninterrupted availability.

Provide the secret as `TARGET_DATABASE_URL` in a private process environment,
not a command-line argument, repository file, chat message or build log. Run:

```bash
python scripts/migrate_sqlite_to_postgres.py /private/path/coteach-backup.db
```

The script checks SQLite integrity/references, refuses nonempty destination
tables, copies all eight application/account tables in dependency order,
restores ID sequences and verifies row values. Database copying is transactional;
it never deletes source rows or truncates destination tables. It prints counts
only, not passwords, session hashes, lesson text or connection strings.

## Switch Render only after verification

Set the web service's secret `DATABASE_URL` to the target PostgreSQL connection
string, then deploy the current app. Retain the backup. Verify:

- `/api/config` reports `db: "postgres"`.
- Existing accounts can sign in and see their own lessons/programs.
- Other accounts' analyses remain inaccessible.
- A new lesson is still visible after another service restart/deployment.

On connection errors, fix the PostgreSQL connection. Do not silently fall back
to an empty SQLite database. If a target already has data, stop and reconcile
it explicitly; the migration script intentionally does not overwrite it.

References: [Render ephemeral storage](https://render.com/docs/free),
[Supabase database connections](https://supabase.com/docs/guides/database/connecting-to-postgres),
[Supabase Free project pausing](https://supabase.com/docs/guides/platform/free-project-pausing).
