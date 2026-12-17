
-- +goose Up

-- =========================================================
-- 1. USERS
-- =========================================================

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    email VARCHAR(320) NOT NULL UNIQUE,
    name VARCHAR(150) NOT NULL,
    password_hash TEXT NOT NULL,

    email_verified_at TIMESTAMPTZ,

    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    role VARCHAR(20) NOT NULL DEFAULT 'employee',

    -- Global user information.
    -- Restaurant-specific membership belongs to core-service.
    groups TEXT NOT NULL DEFAULT '',
    organization VARCHAR(150),
    title VARCHAR(150),
    location VARCHAR(150),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT ck_users_status
        CHECK (status IN ('pending', 'active', 'disabled')),

    CONSTRAINT ck_users_role
        CHECK (role IN ('employee', 'admin')),

    CONSTRAINT ck_users_email_not_empty
        CHECK (LENGTH(TRIM(email)) > 0),

    CONSTRAINT ck_users_name_not_empty
        CHECK (LENGTH(TRIM(name)) > 0)
);

CREATE INDEX idx_users_status
    ON users(status);

CREATE INDEX idx_users_role
    ON users(role);

CREATE INDEX idx_users_created_at
    ON users(created_at);


-- =========================================================
-- 2. REFRESH TOKENS
-- =========================================================
-- Each refresh token belongs to a token family.
-- When a refresh token is rotated:
--   1. Revoke the old token.
--   2. Insert the replacement token.
--   3. Set replaced_by_token_id.
--
-- Store SHA-256 hashes, never raw refresh tokens.
-- Access JWTs are stateless and do not need database rows.

CREATE TABLE refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    family_id UUID NOT NULL,

    token_hash BYTEA NOT NULL UNIQUE,

    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ,

    replaced_by_token_id UUID
        REFERENCES refresh_tokens(id) ON DELETE SET NULL,

    user_agent TEXT,
    ip_address INET,

    last_used_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT ck_refresh_tokens_hash_length
        CHECK (OCTET_LENGTH(token_hash) = 32),

    CONSTRAINT ck_refresh_tokens_expiry
        CHECK (expires_at > created_at)
);

CREATE INDEX idx_refresh_tokens_user_id
    ON refresh_tokens(user_id);

CREATE INDEX idx_refresh_tokens_family_id
    ON refresh_tokens(family_id);

CREATE INDEX idx_refresh_tokens_expires_at
    ON refresh_tokens(expires_at);

CREATE INDEX idx_refresh_tokens_active_user
    ON refresh_tokens(user_id, expires_at)
    WHERE revoked_at IS NULL;


-- =========================================================
-- 3. EMAIL VERIFICATIONS
-- =========================================================
-- Supports email verification and token expiration.
-- Tokens are single-use.

CREATE TABLE email_verifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    token_hash BYTEA NOT NULL UNIQUE,

    expires_at TIMESTAMPTZ NOT NULL,

    used_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT ck_email_verifications_hash_length
        CHECK (OCTET_LENGTH(token_hash) = 32),

    CONSTRAINT ck_email_verifications_expiry
        CHECK (expires_at > created_at)
);

CREATE INDEX idx_email_verifications_user_id
    ON email_verifications(user_id);

CREATE INDEX idx_email_verifications_expires_at
    ON email_verifications(expires_at);

CREATE INDEX idx_email_verifications_active_user
    ON email_verifications(user_id, expires_at)
    WHERE used_at IS NULL AND revoked_at IS NULL;


-- =========================================================
-- 4. PASSWORD RESETS
-- =========================================================
-- Password reset tokens are single-use and expire.
-- A successful reset should mark the token as used
-- and revoke existing refresh tokens for the user.

CREATE TABLE password_resets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL
        REFERENCES users(id) ON DELETE CASCADE,

    token_hash BYTEA NOT NULL UNIQUE,

    expires_at TIMESTAMPTZ NOT NULL,

    used_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,

    ip_address INET,
    user_agent TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT ck_password_resets_hash_length
        CHECK (OCTET_LENGTH(token_hash) = 32),

    CONSTRAINT ck_password_resets_expiry
        CHECK (expires_at > created_at)
);

CREATE INDEX idx_password_resets_user_id
    ON password_resets(user_id);

CREATE INDEX idx_password_resets_expires_at
    ON password_resets(expires_at);

CREATE INDEX idx_password_resets_active_user
    ON password_resets(user_id, expires_at)
    WHERE used_at IS NULL AND revoked_at IS NULL;


-- =========================================================
-- 5. AUDIT LOGS
-- =========================================================
-- Records security-sensitive activity.
-- Audit records are retained even if a user is deleted.

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID
        REFERENCES users(id) ON DELETE SET NULL,

    event_type VARCHAR(100) NOT NULL,

    ip_address INET,
    user_agent TEXT,

    metadata JSONB NOT NULL DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT ck_audit_logs_event_type_not_empty
        CHECK (LENGTH(TRIM(event_type)) > 0),

    CONSTRAINT ck_audit_logs_metadata_object
        CHECK (JSONB_TYPEOF(metadata) = 'object')
);

CREATE INDEX idx_audit_logs_user_id
    ON audit_logs(user_id);

CREATE INDEX idx_audit_logs_event_type
    ON audit_logs(event_type);

CREATE INDEX idx_audit_logs_created_at
    ON audit_logs(created_at DESC);

CREATE INDEX idx_audit_logs_metadata
    ON audit_logs USING GIN(metadata);


-- +goose Down

DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS password_resets;
DROP TABLE IF EXISTS email_verifications;
DROP TABLE IF EXISTS refresh_tokens;
DROP TABLE IF EXISTS users;
