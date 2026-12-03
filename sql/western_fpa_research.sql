-- Claude Code が Postgres MCP 経由で実行したクエリ
SELECT source_name, finding_summary, url, publication_date
FROM western_fpa_research
ORDER BY publication_date DESC;
