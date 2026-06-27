import pandas as pd
import duckdb
import os
from datetime import datetime

#-------Config------------
RAW_CUSTOMERS = 'raw_data/customers.csv'
RAW_TRANSACTIONS = 'raw_data/transactions.csv'
DB_PATH = 'data/finetrack.duckdb'
LOG_PATH = 'output/etl_log.txt'

os.makedirs('data',   exist_ok=True)
os.makedirs('output', exist_ok=True)


#---LOGGER----------
def log(msg):
    timestamp = datetime.now().strftime('%y-%m-%d %H:%M:%S')
    line = f"[{timestamp}]{msg}"
    print(line)
    with open(LOG_PATH, 'a', encoding='utf-8') as f: 
        f.write(line + '\n')

#========================
#EXTRACT
#========================

def extract():
    log("EXTRACT - Loading raw CSV files...")

    customers = pd. read_csv(RAW_CUSTOMERS)
    transactions = pd.read_csv(RAW_TRANSACTIONS)

    log(f" Customers loaded  : {len(customers):,}rows")
    log(f" Transactions loaded : {len(transactions):,}rows")

    return customers, transactions


#========================
#VALIDATE
#========================
def validate(transactions):
    log ("VALIDATE - Running data quality checks...")

    original_count = len(transactions)
    issues = []

    # check 1 - NULL Transaction dates
    null_dates = transactions['transaction_date'].isna().sum()
    if null_dates >0:
        issues.append(f"❌ Null Dates found :{null_dates} rows")
        transactions = transactions.dropna(subset=['transaction_date'])
    
    # check2 - Null or zero amounts
    null_amounts = transactions['amount'].isna().sum()
    if null_amounts > 0:
        issues.append(f"❌ Null amounts found :{null_amounts}rows")
        transactions = transactions.dropna(subset= ['amount'])

    # check 3 - Negative amounts
    neg_amounts = (transactions['amount'] <0).sum()
    if neg_amounts > 0:
        issues.append(f" ❌ Negative amounts found :{neg_amounts} rows")
        transactions = transactions[transactions['amount']>=0]

    # check 4 - Zero amounts
    zero_amounts =  (transactions['amount']==0).sum().sum()
    if zero_amounts > 0:
        issues.append(f" ❌ Zero amounts found :{zero_amounts} rows")
        transactions = transactions[transactions['amount'] > 0]

    # check 5 - Duplicate transaction IDs
    dupes = transactions.duplicated (subset=['transaction_id']).sum()
    if dupes > 0:
        issues.append(f"❌ Duplicate TXN IDs found :{dupes} rows")
        transactions = transactions.drop_duplicates(subset=['transaction_id'])

    # Check 6 — Invalid transaction types
    valid_types = ['credit', 'debit']
    invalid_types = (~transactions['transaction_type'].isin(valid_types)).sum()
    if invalid_types > 0:
        issues.append(f"  ❌ Invalid txn types       : {invalid_types} rows")
        transactions = transactions[transactions['transaction_type'].isin(valid_types)]


    # summary   
    cleaned_count = len(transactions)
    removed       = original_count - cleaned_count
    accuracy      = round((cleaned_count / original_count) * 100, 2)

    if issues :
        for issue in issues :
            log(issue)
    log(f" Original rows : {original_count:,}")
    log(f" Rows removed  :{removed:,}")
    log(f" clean rows remaining : {cleaned_count:,}")
    log(f" Data accuracy : {accuracy}%")

    return transactions


#========================
#Transform
#========================
def transform(customers, transactions):
    ("TRANSFORM - Enriching and transforming data...")

    # Fix date type
    transactions['transaction_date'] = pd.to_datetime(transactions['transaction_date'])

    # Add derived columns
    transactions['year']  = transactions['transaction_date'].dt.year
    transactions['month'] = transactions['transaction_date'].dt.month
    transactions['month_name'] = transactions['transaction_date'].dt.strftime('%B')
    transactions['day_of_week'] = transactions['transaction_date'].dt.day_name()
    transactions['quarter'] = transactions['transaction_date'].dt.quarter

    # Amount buckets
    def bucket(amount):
        if amount < 100:    return 'micro'
        elif amount < 500:  return 'small'
        elif amount < 2000: return 'medium'
        elif amount < 5000: return 'large'
        else:               return 'high_value'

    transactions['amount_bucket'] = transactions['amount'].apply(bucket)

    # Merge customer info onto transactions
    enriched = transactions.merge(
        customers[['customer_id', 'account_type', 'city', 'state', 'age']],
        on='customer_id',
        how='left'
    )

    log(f"  Derived columns added : year, month, quarter, day_of_week, amount_bucket")
    log(f"  Enriched with customer data : {len(enriched):,} rows")

    return customers, enriched

# ════════════════════════════════════════════════════════
# LOAD
# ════════════════════════════════════════════════════════
def load(customers, transactions):
    log("LOAD — Writing to DuckDB warehouse...")

    con = duckdb.connect(DB_PATH)

    # Load tables
    con.execute("DROP TABLE IF EXISTS customers")
    con.execute("DROP TABLE IF EXISTS transactions")

    con.execute("CREATE TABLE customers    AS SELECT * FROM customers")
    con.execute("CREATE TABLE transactions AS SELECT * FROM transactions")

    # Verify row counts
    cust_count = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    txn_count  = con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]

    log(f"  ✅ customers table    : {cust_count:,} rows loaded")
    log(f"  ✅ transactions table : {txn_count:,} rows loaded")

    con.close()
    log(f"  Database saved to: {DB_PATH}")

# ════════════════════════════════════════════════════════
# MAIN — Run the pipeline
# ════════════════════════════════════════════════════════
if __name__ == "__main__":
    log("=" * 55)
    log("  FinTrack ETL Pipeline — Starting")
    log("=" * 55)

    customers, transactions     = extract()
    transactions                = validate(transactions)
    customers, transactions     = transform(customers, transactions)
    load(customers, transactions)

    log("=" * 55)
    log("  ✅ ETL Pipeline Complete!")
    log("=" * 55)