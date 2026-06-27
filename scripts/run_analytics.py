import duckdb
import os

DB_PATH = 'data/fintrack.duckdb'
SQL_FILE = 'sql/analytics_queries.sql'
OUTPUT_DIR = 'output'

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Read the SQL file
with open(SQL_FILE, 'r', encoding='utf-8') as f:
    sql_content = f.read()

# Split into individual statements using semicolon as the real separator
raw_statements = sql_content.split(';')

# Clean each statement: strip comment lines, strip whitespace
queries = []
for stmt in raw_statements:
    lines = [line for line in stmt.split('\n') if not line.strip().startswith('--')]
    clean_sql = '\n'.join(lines).strip()
    if clean_sql:
        queries.append(clean_sql)

query_names = [
    "monthly_trend", "revenue_by_category", "channel_performance",
    "customer_segmentation", "top_20_customers", "status_breakdown",
    "day_of_week_pattern", "amount_bucket_distribution",
    "state_concentration", "credit_debit_summary"
]

con = duckdb.connect(DB_PATH)

print("Running FinTrack Analytics Queries...\n")

for i, clean_sql in enumerate(queries):
    name = query_names[i] if i < len(query_names) else f"query_{i+1}"
    result = con.execute(clean_sql).fetchdf()

    output_path = f"{OUTPUT_DIR}/{name}.csv"
    result.to_csv(output_path, index=False)

    print(f"✅ Query {i+1} ({name}): {len(result)} rows → saved to {output_path}")

con.close()
print("\n🎉 All analytics queries complete! Check the /output folder.")