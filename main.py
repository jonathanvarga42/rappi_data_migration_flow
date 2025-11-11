import pandas as pd
import sqlite3

# ----------------------------
# 1️⃣ Load CSVs and create SQLite in-memory database
# ----------------------------
def get_connection():
    conn = sqlite3.connect(":memory:")  # creates a temporary database in memory
    journal_entries = pd.read_csv("data/journal_entries.csv")
    accounts = pd.read_csv("data/accounts.csv")

    # Load dataframes as SQL tables
    journal_entries.to_sql("journal_entries", conn, index=False, if_exists="replace")
    accounts.to_sql("accounts", conn, index=False, if_exists="replace")

    return conn

# ----------------------------
# 2️⃣ Function 1: Transform_records
# ----------------------------
def Transform_records(conn):
    query = """
        with master_transaction as (
            select 
                a.transaction_id, 
                a.transaction_date, 
                a.account_number, 
                b.account_name, 
                case when a.amount > 0 then a.amount else 0 end as debit_amount, 
                case when a.amount < 0 then a.amount else 0 end as credit_amount,
                case when (strftime('%Y', a.transaction_date) = '2024' 
                          and b.account_number is not null) 
                     then 1 else 0 end as is_valid_transaction
            from journal_entries a
            left join accounts b
            on b.account_number = a.account_number
            order by a.transaction_id asc
        )
        select * from master_transaction;
    """
    return pd.read_sql_query(query, conn)

# ----------------------------
# 3️⃣ Function 2: validate_balances
# ----------------------------
def validate_balances(conn):
    query = """
        with master_transaction as (
            select 
                a.transaction_id, 
                a.transaction_date, 
                a.account_number, 
                b.account_name, 
                case when a.amount > 0 then a.amount else 0 end as debit_amount, 
                case when a.amount < 0 then a.amount else 0 end as credit_amount,
                case when (strftime('%Y', a.transaction_date) = '2024' 
                          and b.account_number is not null) 
                     then 1 else 0 end as is_valid_transaction
            from journal_entries a
            left join accounts b
            on b.account_number = a.account_number
        ),
        balance as (
            select transaction_id, sum(debit_amount) as debit, sum(credit_amount) as credit
            from master_transaction
            where is_valid_transaction = 1
            group by transaction_id
        ),
        invalid_accounts as (
            select transaction_id, debit, credit, debit + credit as balance
            from balance
        ),
        transaction_rank as (
            select *, rank() over (order by balance desc) as rank
            from invalid_accounts
            where balance <> 0
        ),
        invalid_transaction as (
            select *
            from transaction_rank
            where rank <= 10
        )
        select * from invalid_transaction;
    """
    return pd.read_sql_query(query, conn)

# ----------------------------
# 4️⃣ Function 3: generate_report
# ----------------------------
def generate_report(conn):
    query = """
        with master_transaction as (
            select 
                a.transaction_id, 
                a.transaction_date, 
                a.account_number, 
                b.account_name, 
                case when a.amount > 0 then a.amount else 0 end as debit_amount, 
                case when a.amount < 0 then a.amount else 0 end as credit_amount,
                case when (strftime('%Y', a.transaction_date) = '2024' 
                          and b.account_number is not null) 
                     then 1 else 0 end as is_valid_transaction
            from journal_entries a
            left join accounts b
            on b.account_number = a.account_number
        ),
        prev_account_summary as (
            select 
                account_name, 
                sum(debit_amount) as debit, 
                sum(credit_amount) as credit
            from master_transaction
            where is_valid_transaction = 1
            group by account_name
        )
        select *, debit - credit as final_balance
        from prev_account_summary
        order by final_balance desc;
    """
    return pd.read_sql_query(query, conn)

# ----------------------------
# 5️⃣ Run all transformations
# ----------------------------
if __name__ == "__main__":
    conn = get_connection()

    print("🔹 Running Transform_records...")
    df_master = Transform_records(conn)
    print(df_master.head(), "\n")

    print("🔹 Running Validate_Balances...")
    df_invalid = validate_balances(conn)
    print(df_invalid.head(), "\n")

    print("🔹 Running Generate_report...")
    df_summary = generate_report(conn)
    print(df_summary.head(), "\n")

    conn.close()
    print("✅ All queries executed successfully!")