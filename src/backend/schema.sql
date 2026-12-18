CREATE TABLE IF NOT EXISTS mas_accounts (
    id text PRIMARY KEY,
    username text UNIQUE NOT NULL,
    role text NOT NULL CHECK (role IN ('student', 'supervisor', 'coordinator')),
    name text NOT NULL,
    password_hash text NOT NULL
);

CREATE TABLE IF NOT EXISTS mas_sessions (
    token_hash text PRIMARY KEY,
    account_id text NOT NULL REFERENCES mas_accounts(id),
    expires_at timestamptz NOT NULL
);

CREATE TABLE IF NOT EXISTS mas_cycles (
    id text PRIMARY KEY,
    name text NOT NULL,
    status text NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'frozen', 'published')),
    preference_deadline timestamptz NOT NULL,
    time_zone text NOT NULL,
    inputs_frozen_at timestamptz
);

CREATE UNIQUE INDEX IF NOT EXISTS mas_one_active_cycle
    ON mas_cycles ((1)) WHERE status IN ('open', 'frozen');

CREATE TABLE IF NOT EXISTS mas_enrollments (
    cycle_id text NOT NULL REFERENCES mas_cycles(id),
    account_id text NOT NULL REFERENCES mas_accounts(id),
    PRIMARY KEY (cycle_id, account_id)
);

CREATE TABLE IF NOT EXISTS mas_proposals (
    cycle_id text NOT NULL,
    student_id text NOT NULL,
    title text NOT NULL,
    abstract text NOT NULL,
    keywords text[] NOT NULL,
    status text NOT NULL CHECK (status IN ('draft', 'submitted')),
    updated_at timestamptz NOT NULL,
    submitted_at timestamptz,
    PRIMARY KEY (cycle_id, student_id),
    FOREIGN KEY (cycle_id, student_id) REFERENCES mas_enrollments(cycle_id, account_id)
);

CREATE TABLE IF NOT EXISTS mas_supervisor_profiles (
    cycle_id text NOT NULL,
    supervisor_id text NOT NULL,
    research_areas text[] NOT NULL,
    publications_text text NOT NULL,
    proposed_capacity integer CHECK (proposed_capacity >= 0),
    approved_capacity integer CHECK (approved_capacity >= 0),
    PRIMARY KEY (cycle_id, supervisor_id),
    FOREIGN KEY (cycle_id, supervisor_id) REFERENCES mas_enrollments(cycle_id, account_id)
);

CREATE TABLE IF NOT EXISTS mas_preferences (
    cycle_id text NOT NULL,
    student_id text NOT NULL,
    supervisor_ids text[] NOT NULL CHECK (cardinality(supervisor_ids) BETWEEN 1 AND 5),
    accepted_at timestamptz NOT NULL,
    PRIMARY KEY (cycle_id, student_id),
    FOREIGN KEY (cycle_id, student_id) REFERENCES mas_enrollments(cycle_id, account_id)
);

CREATE TABLE IF NOT EXISTS mas_audit_events (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cycle_id text NOT NULL REFERENCES mas_cycles(id),
    actor_id text NOT NULL REFERENCES mas_accounts(id),
    action text NOT NULL,
    entity_type text NOT NULL,
    entity_id text NOT NULL,
    version text,
    occurred_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE IF NOT EXISTS mas_policies (
    cycle_id text NOT NULL REFERENCES mas_cycles(id),
    version integer NOT NULL CHECK (version > 0),
    policy jsonb NOT NULL,
    PRIMARY KEY (cycle_id, version)
);

CREATE TABLE IF NOT EXISTS mas_snapshots (
    id text PRIMARY KEY,
    cycle_id text NOT NULL REFERENCES mas_cycles(id),
    policy_version integer NOT NULL,
    frozen_at timestamptz NOT NULL,
    inputs jsonb NOT NULL,
    UNIQUE (cycle_id, id),
    FOREIGN KEY (cycle_id, policy_version) REFERENCES mas_policies(cycle_id, version)
);

CREATE TABLE IF NOT EXISTS mas_runs (
    id text PRIMARY KEY,
    cycle_id text NOT NULL,
    snapshot_id text NOT NULL UNIQUE,
    status text NOT NULL CHECK (status IN ('draft', 'failed', 'published')),
    algorithm_version text NOT NULL,
    result jsonb,
    failure_reason text,
    published_at timestamptz,
    published_by text REFERENCES mas_accounts(id),
    FOREIGN KEY (cycle_id, snapshot_id) REFERENCES mas_snapshots(cycle_id, id)
);

CREATE UNIQUE INDEX IF NOT EXISTS mas_one_published_run
    ON mas_runs (cycle_id) WHERE status = 'published';
