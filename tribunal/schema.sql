CREATE TABLE IF NOT EXISTS runs (
    id text PRIMARY KEY,
    sheet text NOT NULL,
    edited boolean NOT NULL,
    case_version text NOT NULL,
    version text NOT NULL,
    models json NOT NULL, -- the model of each role
    cost_limit double precision NOT NULL,
    status text NOT NULL,
    retrying text, -- the judge being asked again, if any
    is_example boolean NOT NULL DEFAULT false,
    imported boolean NOT NULL DEFAULT false, -- came from a saved file, so it used up no run of the day
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS outcomes (
    run_id text NOT NULL REFERENCES runs (id),
    role_id text NOT NULL,
    output json, -- empty when the role failed; json, not jsonb, keeps it exactly as the model wrote it
    reason text NOT NULL,
    PRIMARY KEY (run_id, role_id)
);

CREATE TABLE IF NOT EXISTS calls (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id text NOT NULL REFERENCES runs (id),
    role_id text NOT NULL,
    attempt integer NOT NULL,
    model text NOT NULL,
    prompt_tokens integer,
    completion_tokens integer,
    cost double precision NOT NULL,
    latency double precision NOT NULL,
    outcome text NOT NULL,
    time timestamptz NOT NULL
);

-- The verdict a visitor recorded before reading a run. `reader` is the random cookie of one browser.
CREATE TABLE IF NOT EXISTS readings (
    run_id text NOT NULL REFERENCES runs (id),
    reader text NOT NULL,
    verdict text NOT NULL,
    reason text NOT NULL,
    PRIMARY KEY (run_id, reader)
);
