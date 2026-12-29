SELECT
    id AS trace_id,
    pr_id,
    model_name,
    prompt_version,
    cache_hit,
    prompt_tokens,
    completion_tokens,
    (prompt_tokens + completion_tokens) AS total_tokens,
    cost_usd,
    latency_ms,
    created_at
FROM llm_traces
