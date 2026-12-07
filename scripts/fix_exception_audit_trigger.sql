
-- 1. Remove the incorrectly timed trigger
DROP TRIGGER IF EXISTS trg_exception_issue_audit
ON audit.exception_issues;

-- 2. Update timestamp before an issue is modified
CREATE OR REPLACE FUNCTION audit.set_exception_issue_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$;

-- 3. Record audit history after the issue exists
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

-- 4. Timestamp trigger: BEFORE UPDATE
DROP TRIGGER IF EXISTS trg_exception_issue_updated_at
ON audit.exception_issues;

CREATE TRIGGER trg_exception_issue_updated_at
BEFORE UPDATE ON audit.exception_issues
FOR EACH ROW
EXECUTE FUNCTION audit.set_exception_issue_updated_at();

-- 5. Audit trigger: AFTER INSERT OR UPDATE
CREATE TRIGGER trg_exception_issue_audit
AFTER INSERT OR UPDATE ON audit.exception_issues
FOR EACH ROW
EXECUTE FUNCTION audit.log_exception_issue_changes();

