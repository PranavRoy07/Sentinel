SELECT
    s.pr_id,
    s.repo_name,
    s.pr_number,
    s.risk_score,
    s.risk_tier,
    s.total_churn,
    COALESCE(gt.mutation_score, 0) AS mutation_score,
    COALESCE(f.finding_count, 0) AS finding_count
FROM stg_pull_requests s
LEFT JOIN generated_tests gt ON gt.pr_id = s.pr_id
LEFT JOIN (
    SELECT pr_id, COUNT(*) AS finding_count FROM findings GROUP BY pr_id
) f ON f.pr_id = s.pr_id
