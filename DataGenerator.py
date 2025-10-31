
from faker import Faker
import pandas as pd
import numpy as np
import random
import hashlib

fake = Faker()
Faker.seed(42)
np.random.seed(42)

# -----------------------------
# Parameters
# -----------------------------
num_customers = 100
accounts_per_customer = (1, 2)  # min, max accounts per customer
num_transactions = 1000
num_alerts = 80

regions = ['East', 'West', 'North', 'South']
account_types = ['Checking', 'Savings']
transaction_types = ['Deposit', 'Withdrawal', 'Transfer']
alert_types = ['High Value Withdrawal', 'Large Deposit', 'Multiple Rapid Withdrawals', 'Suspicious Transfer', 'Unusual Deposit Pattern']
severity_levels = ['Low', 'Medium', 'High']

# -----------------------------
# Generate Customers
# -----------------------------
customers = []
for cid in range(1, num_customers+1):
    name = fake.name()
    dob = fake.date_of_birth(minimum_age=18, maximum_age=75)
    ssn_raw = fake.ssn()
    ssn_hash = hashlib.sha256(ssn_raw.encode()).hexdigest()
    signup_date = fake.date_between(start_date='-5y', end_date='today')
    region = random.choice(regions)
    customers.append([cid, name, dob, ssn_hash, signup_date, region])

customers_df = pd.DataFrame(customers, columns=['customer_id', 'name', 'dob', 'ssn_hash', 'signup_date', 'region'])

# -----------------------------
# Generate Accounts
# -----------------------------
accounts = []
account_id = 1
for cid in range(1, num_customers+1):
    num_acc = random.randint(*accounts_per_customer)
    for _ in range(num_acc):
        account_type = random.choice(account_types)
        balance = round(np.random.normal(5000, 3000), 2)  # normal distribution
        balance = max(balance, 0)  # no negative balances
        open_date = fake.date_between(start_date='-5y', end_date='today')
        close_date = None  # mostly active accounts
        accounts.append([account_id, cid, account_type, balance, open_date, close_date])
        account_id += 1

accounts_df = pd.DataFrame(accounts, columns=['account_id', 'customer_id', 'account_type', 'balance', 'open_date', 'close_date'])

# -----------------------------
# Generate Transactions
# -----------------------------
transactions = []
transaction_id = 1
for _ in range(num_transactions):
    customer_id = random.randint(1, num_customers)
    amount = round(np.random.normal(1000, 2000), 2)
    # Introduce some anomalies
    if random.random() < 0.05:  # 5% anomalous
        amount *= random.randint(5, 20)
    amount = max(amount, 1)  # minimum 1
    transaction_date = fake.date_between(start_date='-2y', end_date='today')
    transaction_type = random.choice(transaction_types)
    status = 'Completed' if random.random() > 0.02 else 'Failed'
    transactions.append([transaction_id, customer_id, amount, transaction_date, transaction_type, status])
    transaction_id += 1

transactions_df = pd.DataFrame(transactions, columns=['transaction_id', 'customer_id', 'amount', 'transaction_date', 'transaction_type', 'status'])

# -----------------------------
# Generate Alerts
# -----------------------------
alerts = []
alert_id = 1
transaction_ids = transactions_df['transaction_id'].sample(num_alerts, random_state=42).tolist()
for tid in transaction_ids:
    alert_type = random.choice(alert_types)
    severity = random.choice(severity_levels)
    resolved_status = random.choice([0, 1])
    alerts.append([alert_id, tid, alert_type, severity, resolved_status])
    alert_id += 1

alerts_df = pd.DataFrame(alerts, columns=['alert_id', 'transaction_id', 'alert_type', 'severity', 'resolved_status'])

# -----------------------------
# Export to CSV (for MySQL import)
# -----------------------------
customers_df.to_csv('customers.csv', index=False)
accounts_df.to_csv('accounts.csv', index=False)
transactions_df.to_csv('transactions.csv', index=False)
alerts_df.to_csv('alerts.csv', index=False)

print("CSV files generated: customers.csv, accounts.csv, transactions.csv, alerts.csv")
