import pandas as pd
import random
from faker import Faker 
from datetime import datetime, timedelta

fake = Faker()
random.seed(42)

NUM_CUSTOMERS = 500
NUM_TRANSACTIONS = 50000
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024,12,31)

TRANSACTION_TYPES = ['credit', 'debit']
CATEGORIES = ['salary', 'rent', 'groceries', 'utilities',
               'loan_payment', 'transfer', 'atm_withdrawal',
               'online_purchase', 'insurance', 'investment']
CHANNELS = ['mobile', 'web', 'branch', 'atm', 'pos']
STATUSES = ['completed', 'completed', 'completed','pending', 'failed']


# Generate customers

customers = []
for i in range(NUM_CUSTOMERS):
    customers.append({
        'customer_id': f'CUST{str(i+1).zfill(5)}',
         'name': fake.name(),
        'age': random.randint(22, 65),
        'city': fake.city(),
        'state': fake.state(),
        'account_type': random.choice(['savings', 'checking', 'premium']),
        'join_date': fake.date_between(
            start_date='-5y', end_date='-1y'
        )

    })


customers_df = pd.DataFrame(customers)
customers_df.to_csv('raw_data/customers.csv', index=False)
print(f"✅ Generated {len(customers_df)} customers")

# Generate transactions

transactions = []
for i in range(NUM_TRANSACTIONS):
    txn_date = START_DATE + timedelta(
        seconds=random.randint(0, int((END_DATE - START_DATE).total_seconds()))
    )
    amount = round(random.uniform(5, 15000), 2)

    # Inject ~2% dirty data for validation demo
    if random.random() < 0.02:
        amount = random.choice([-amount, None, 0])
    if random.random() < 0.01:
        txn_date = None

    transactions.append({
        'transaction_id': f'TXN{str(i+1).zfill(8)}',
        'customer_id': random.choice(customers_df['customer_id'].tolist()),
        'transaction_date': txn_date,
        'amount': amount,
        'transaction_type': random.choice(TRANSACTION_TYPES),
        'category': random.choice(CATEGORIES),
        'channel': random.choice(CHANNELS),
        'status': random.choice(STATUSES),
        'merchant': fake.company() if random.random() > 0.3 else None
    })

transactions_df = pd.DataFrame(transactions)
transactions_df.to_csv('raw_data/transactions.csv', index=False)
print(f"✅ Generated {len(transactions_df)} transactions")
print(f"   Dirty records injected for validation demo")
print("\n🎉 Raw data ready in /raw_data folder!")