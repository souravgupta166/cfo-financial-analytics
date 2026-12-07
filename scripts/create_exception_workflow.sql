-- Persistent CFO exception management
-- All records are synthetic portfolio data.

CREATE TABLE IF NOT EXISTS audit.exception_issues (
    issue_id BIGINT PRIMARY KEY,
    period_start DATE NOT NULL,
    business_segment VARCHAR(150) NOT NULL,

    exception_type VARCHAR(50) NOT NULL,
    exception_severity VARCHAR(20) NOT NULL,

    financial_impact_usd NUMERIC(20, 2) NOT NULL DEFAULT 0,

    issue_owner VARCHAR(150) NOT NULL DEFAULT 'UNASSIGNED',

    resolution_status VARCHAR(30) NOT NULL DEFAULT 'OPEN',

    resolution_comment TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ,

    data_classification VARCHAR(30) NOT NULL DEFAULT 'SYNTHETIC',

    CONSTRAINT valid_issue_severity
        CHECK (exception_severity IN ('HIGH', 'MEDIUM')),

    CONSTRAINT valid_issue_status
        CHECK (
            resolution_status IN (
                'OPEN',
                'INVESTIGATING',
                'RESOLVED',
                'CLOSED'
            )
        ),

    CONSTRAINT valid_data_classification
        CHECK (data_classification = 'SYNTHETIC')
);

CREATE TABLE IF NOT EXISTS audit.exception_status_history (
    history_id BIGSERIAL PRIMARY KEY,
    issue_id BIGINT NOT NULL
        REFERENCES audit.exception_issues(issue_id),

    action_type VARCHAR(30) NOT NULL,
    changed_by VARCHAR(150) NOT NULL DEFAULT CURRENT_USER,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    old_values JSONB,
    new_values JSONB,

    change_comment TEXT
);

CREATE INDEX IF NOT EXISTS idx_exception_issues_status
    ON audit.exception_issues(resolution_status);

CREATE INDEX IF NOT EXISTS idx_exception_issues_owner
    ON audit.exception_issues(issue_owner);

CREATE INDEX IF NOT EXISTS idx_exception_history_issue
    ON audit.exception_status_history(issue_id, changed_at);

-- Automatically capture inserts and updates in the history table.
CREATE OR REPLACE FUNCTION audit.log_exception_issue_changes()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN

        INSERT INTO audit.exception_status_history (
            issue_id,
            action_type,
            new_values,
            change_comment
        )
        VALUES (
            NEW.issue_id,
            'CREATED',
            to_jsonb(NEW),
            'Exception imported into workflow'
        );

        RETURN NEW;

    ELSIF TG_OP = 'UPDATE' THEN

        NEW.updated_at = NOW();

        INSERT INTO audit.exception_status_history (
            issue_id,
            action_type,
            old_values,
            new_values,
            change_comment
        )
        VALUES (
            NEW.issue_id,
            'UPDATED',
            to_jsonb(OLD),
            to_jsonb(NEW),
            'Exception workflow record updated'
        );

        RETURN NEW;

    END IF;

    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_exception_issue_audit
    ON audit.exception_issues;

CREATE TRIGGER trg_exception_issue_audit
BEFORE INSERT OR UPDATE
ON audit.exception_issues
FOR EACH ROW
EXECUTE FUNCTION audit.log_exception_issue_changes();

