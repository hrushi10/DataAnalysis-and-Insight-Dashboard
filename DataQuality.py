import pandas as pd
import numpy as np
import random
from faker import Faker

fake = Faker()
np.random.seed(42)
random.seed(42)

# -----------------------------
# Parameters
# -----------------------------
num_customers = 10
num_transactions = 50

# -----------------------------
# Generate Base Transactions
# -----------------------------
transactions = []
for tid in range(1, num_transactions+1):
    customer_id = random.randint(1, num_customers)
    amount = round(np.random.normal(1000, 200), 2)
    transaction_type = random.choice(['Deposit', 'Withdrawal', 'Transfer'])
    transaction_date = fake.date_between(start_date='-1y', end_date='today')
    status = 'Completed'
    transactions.append([tid, customer_id, amount, transaction_type, transaction_date, status])

df = pd.DataFrame(transactions, columns=['transaction_id', 'customer_id', 'amount', 'transaction_type', 'transaction_date', 'status'])

# -----------------------------
# 1. Missing Values
# -----------------------------
df.loc[df.sample(frac=0.1).index, 'amount'] = None       # 10% missing amount
df.loc[df.sample(frac=0.1).index, 'transaction_type'] = None  # 10% missing type

# -----------------------------
# 2. Duplicate Transactions
# -----------------------------
duplicates = df.sample(frac=0.1)  # duplicate 10% of rows
df = pd.concat([df, duplicates], ignore_index=True)

# -----------------------------
# 3. Invalid Customer References
# -----------------------------
invalid_rows = pd.DataFrame({
    'transaction_id': range(df['transaction_id'].max()+1, df['transaction_id'].max()+4),
    'customer_id': [999, 998, 997],  # non-existent customers
    'amount': [500, 750, 1200],
    'transaction_type': ['Deposit', 'Withdrawal', 'Transfer'],
    'transaction_date': [fake.date_between(start_date='-1y', end_date='today')]*3,
    'status': ['Completed']*3
})
df = pd.concat([df, invalid_rows], ignore_index=True)

# -----------------------------
# 4. Outliers
# -----------------------------
outlier_idx = df.sample(frac=0.05).index
df.loc[outlier_idx, 'amount'] = df.loc[outlier_idx, 'amount'] * random.randint(5, 20)

# -----------------------------
# Shuffle and Reset Index
# -----------------------------
df = df.sample(frac=1).reset_index(drop=True)

# -----------------------------
# Save to CSV
# -----------------------------
df.to_csv('transactions_quality_test.csv', index=False)
print("Sample transactions CSV generated: transactions_quality_test.csv")
