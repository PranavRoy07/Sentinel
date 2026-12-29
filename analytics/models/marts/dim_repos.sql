SELECT
    r.id AS repo_id,
    r.full_name,
    r.language,
    COUNT(p.id) AS total_prs,
    ROUND(AVG(p.risk_score), 3) AS avg_risk_score
FROM repos r
LEFT JOIN pull_requests p ON p.repo_id = r.id
GROUP BY r.id, r.full_name, r.language
