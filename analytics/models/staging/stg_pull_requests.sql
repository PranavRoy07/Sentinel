SELECT
    p.id AS pr_id,
    p.repo_id,
    r.full_name AS repo_name,
    p.pr_number,
    p.title,
    p.author,
    p.status,
    p.lines_added,
    p.lines_deleted,
    (p.lines_added + p.lines_deleted) AS total_churn,
    p.files_changed,
    p.risk_score,
    p.risk_tier,
    p.created_at,
    p.merged_at
FROM pull_requests p
JOIN repos r ON r.id = p.repo_id
