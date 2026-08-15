-- Chapter 15 drift monitoring queries
-- Adapt table names to your warehouse schema.

-- 1) Intent distribution drift over the last 14 days.
SELECT
  intent_label,
  COUNT(*) AS events
FROM agent_inference_logs
WHERE event_time >= DATEADD(day, -14, CURRENT_TIMESTAMP)
GROUP BY intent_label
ORDER BY events DESC;

-- 2) Output similarity trend vs. reference policy snippets.
SELECT
  DATE_TRUNC('day', event_time) AS day,
  AVG(similarity_score) AS avg_similarity
FROM model_eval_events
WHERE model_id = 'chapter15-domain-adapter'
GROUP BY DATE_TRUNC('day', event_time)
ORDER BY day DESC;

-- 3) Safety incident rate by model version.
SELECT
  model_version,
  COUNT(*) AS total_events,
  SUM(CASE WHEN safety_flag = 1 THEN 1 ELSE 0 END) AS flagged_events,
  (SUM(CASE WHEN safety_flag = 1 THEN 1 ELSE 0 END) * 1.0) / NULLIF(COUNT(*), 0) AS flagged_rate
FROM model_eval_events
WHERE event_time >= DATEADD(day, -30, CURRENT_TIMESTAMP)
GROUP BY model_version
ORDER BY flagged_rate DESC;
