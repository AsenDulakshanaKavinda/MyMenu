# Auth Service — Database Migration Guide

**Project:** MyMenu Auth Service  
**Database:** PostgreSQL  
**Migration Tool:** Goose  
**Backend:** Go + Gin

---

## 1. Overview

The Auth Service uses Goose to manage PostgreSQL database schema changes.

Instead of manually creating or modifying database tables, every schema change should be represented by a version-controlled SQL migration file.

The migration system manages these tables:

| Table | Purpose |
|---|---|
| `users` | Stores user accounts and authentication information |
| `refresh_tokens` | Stores hashed refresh tokens and session information |
| `email_verifications` | Manages email verification tokens |
| `password_resets` | Manages password reset tokens |
| `audit_logs` | Records security-related events |

### Migration workflow

1. Create a migration file.
2. Write the SQL schema changes.
3. Apply the migration locally.
4. Verify the database schema.
5. Commit the migration file to Git.
6. Apply pending migrations during deployment.

---

## 2. Project Structure

Recommended structure:

```text
auth-service/
├── cmd/
│   └── server/
│       └── main.go
├── internal/
│   ├── config/
│   ├── handlers/
│   ├── repositories/
│   ├── models/
│   └── routes/
├── migrations/
│   ├── 202612170001_create_auth_tables.sql
│   └── 202612180001_add_user_last_login.sql
├── keys/
│   ├── private.pem
│   └── public.pem
├── .env
├── .env.example
├── .gitignore
├── go.mod
└── README.md
```

All database migrations should be stored inside the `migrations/` directory.

---

## 3. Install Goose

Install Goose using Go:

```bash
go install github.com/pressly/goose/v3/cmd/goose@latest
```

Verify the installation:

```bash
goose -version
```

If the command is not found, ensure your Go binary directory is included in `PATH`:

```bash
export PATH="$PATH:$(go env GOPATH)/bin"
```

---

## 4. Configure the Database Connection

Create a `.env` file in the Auth Service root directory.

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/mymenu_auth
```

Connection string format:

```text
postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
```

Example:

```text
postgresql://postgres:mysecretpassword@localhost:5432/mymenu_auth
```

### Important

Goose expects a standard PostgreSQL connection URL.

Use:

```text
postgresql://...
```

Do not use SQLAlchemy-specific URLs such as:

```text
postgresql+asyncpg://...
```

Add `.env` to `.gitignore`:

```gitignore
.env
keys/private.pem
```

Never commit database passwords or private JWT signing keys.

---

## 5. Create a Migration

Use Goose to generate a new SQL migration:

```bash
goose -dir migrations create create_auth_tables sql
```

Goose generates a timestamped file, for example:

```text
migrations/202612170001_create_auth_tables.sql
```

A migration contains two sections:

- `Up`: applies the schema changes.
- `Down`: reverses those changes.

### Example migration

```sql
-- +goose Up

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(320) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    password_hash TEXT NOT NULL,

    email_verified_at TIMESTAMPTZ,

    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    role VARCHAR(20) NOT NULL DEFAULT 'employee',

    groups TEXT NOT NULL DEFAULT '',

    organization VARCHAR(150),
    title VARCHAR(150),
    location VARCHAR(150),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT users_status_check
        CHECK (status IN ('pending', 'active', 'disabled')),

    CONSTRAINT users_role_check
        CHECK (role IN ('employee', 'admin'))
);

CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_role ON users(role);


-- +goose Down

DROP TABLE IF EXISTS users;
```

For the complete initial Auth Service schema, the first migration should also create:

- `refresh_tokens`
- `email_verifications`
- `password_resets`
- `audit_logs`

Drop tables in reverse dependency order inside the `Down` section.

---

## 6. Run Migrations

Load your environment variables:

```bash
set -a
source .env
set +a
```

Apply all pending migrations:

```bash
goose -dir migrations postgres "$DATABASE_URL" up
```

Check migration status:

```bash
goose -dir migrations postgres "$DATABASE_URL" status
```

Apply only the next pending migration:

```bash
goose -dir migrations postgres "$DATABASE_URL" up-by-one
```

Check the current database version:

```bash
goose -dir migrations postgres "$DATABASE_URL" version
```

---

## 7. Rollback Migrations

Rollback the most recently applied migration:

```bash
goose -dir migrations postgres "$DATABASE_URL" down
```

Rollback all migrations:

```bash
goose -dir migrations postgres "$DATABASE_URL" reset
```

**Warning:** `reset` removes all migration-managed schema changes. It can destroy data. Do not run it against production unless you intentionally want to remove the entire migrated schema.

After rolling back, verify the migration status:

```bash
goose -dir migrations postgres "$DATABASE_URL" status
```

---

## 8. Verify Database Tables

Connect to PostgreSQL:

```bash
psql "$DATABASE_URL"
```

List tables:

```sql
\dt
```

Inspect a table:

```sql
\d users
```

Inspect refresh token columns:

```sql
\d refresh_tokens
```

Check migration history:

```sql
SELECT *
FROM goose_db_version
ORDER BY version_id;
```

Exit PostgreSQL:

```sql
\q
```

---

## 9. Adding Future Migrations

Never modify an already-applied migration to introduce a new schema change.

Instead, create another migration.

Example: adding a `last_login_at` column to users.

Create the migration:

```bash
goose -dir migrations create add_user_last_login sql
```

Migration:

```sql
-- +goose Up

ALTER TABLE users
ADD COLUMN last_login_at TIMESTAMPTZ;


-- +goose Down

ALTER TABLE users
DROP COLUMN IF EXISTS last_login_at;
```

Apply it:

```bash
goose -dir migrations postgres "$DATABASE_URL" up
```

This approach preserves migration history and makes schema changes reproducible.

---

## 10. Production Deployment Workflow

Migrations should be applied before starting a new application version that depends on the changed schema.

Recommended deployment sequence:

```text
          New Application Release
                    |
                    v
           Build Docker Image
                    |
                    v
          Connect to PostgreSQL
                    |
                    v
           Check Migration Status
                    |
                    v
          Apply Pending Migrations
                    |
                    v
           Verify Migration Result
                    |
                    v
           Deploy Auth Service
                    |
                    v
              Health Check
```

Example deployment command:

```bash
goose -dir migrations postgres "$DATABASE_URL" up
```

Run this as a dedicated deployment step rather than independently from every application replica.

### Production precautions

- Back up the database before risky schema changes.
- Test migrations against a staging database.
- Do not run destructive migrations without a recovery plan.
- Avoid editing previously applied migration files.
- Keep migrations in Git alongside the application.
- Do not run `goose reset` in production.
- Ensure the database user has the necessary migration permissions.
- Use a single migration runner to avoid competing deployment processes.

---

## 11. Migration Best Practices

### 11.1 Use reversible migrations

Every migration should have both `Up` and `Down` sections whenever a safe rollback is possible.

### 11.2 Keep migrations small

Prefer one logical schema change per migration.

Examples:

- Create authentication tables.
- Add a user column.
- Add an index.
- Change a column constraint.

### 11.3 Never store raw authentication tokens

Store SHA-256 hashes of refresh, email verification, and password reset tokens.

Example in Go:

```go
tokenHash := sha256.Sum256([]byte(rawToken))
```

Store the resulting 32-byte hash in PostgreSQL `BYTEA`.

### 11.4 Use transactions for sensitive operations

For example, refresh-token rotation should revoke the old token and insert the replacement within the same database transaction.

### 11.5 Be careful with destructive changes

For production databases, prefer expand-and-contract migrations:

1. Add the new column or table.
2. Deploy code that supports both old and new structures.
3. Backfill existing data if necessary.
4. Switch application reads and writes.
5. Remove the old structure in a later deployment.

---

## 12. Common Commands Reference

| Task | Command |
|---|---|
| Create migration | `goose -dir migrations create name sql` |
| Apply all pending | `goose -dir migrations postgres "$DATABASE_URL" up` |
| Apply one migration | `goose -dir migrations postgres "$DATABASE_URL" up-by-one` |
| Roll back one | `goose -dir migrations postgres "$DATABASE_URL" down` |
| Show status | `goose -dir migrations postgres "$DATABASE_URL" status` |
| Show version | `goose -dir migrations postgres "$DATABASE_URL" version` |
| Roll back all | `goose -dir migrations postgres "$DATABASE_URL" reset` |

---

## 13. Initial Setup Checklist

- [ ] PostgreSQL is running.
- [ ] Auth Service database has been created.
- [ ] `DATABASE_URL` is configured.
- [ ] Goose is installed.
- [ ] `migrations/` directory exists.
- [ ] Initial authentication migration is created.
- [ ] All five authentication tables are included.
- [ ] Migration runs successfully.
- [ ] Database tables have been verified.
- [ ] Migration files are committed to Git.
- [ ] `.env` and private keys are excluded from Git.

---

**Final rule:** The migration files in Git are the source of truth for the Auth Service database schema. A developer or deployment environment should be able to create the required schema by applying the migration history to an empty PostgreSQL database.