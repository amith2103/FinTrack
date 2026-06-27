SQL_FILE = 'sql/analytics_queries.sql'

with open(SQL_FILE, 'r', encoding='utf-8') as f:
    sql_content = f.read()

raw_statements = sql_content.split(';')

print(f"Total chunks found: {len(raw_statements)}\n")

for i, stmt in enumerate(raw_statements):
    lines = [line for line in stmt.split('\n') if not line.strip().startswith('--')]
    clean_sql = '\n'.join(lines).strip()
    preview = clean_sql[:60].replace('\n', ' ') if clean_sql else "(EMPTY)"
    print(f"[{i}] → {preview}")