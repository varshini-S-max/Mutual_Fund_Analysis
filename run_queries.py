import sqlite3
import pandas as pd

# Connect to SQLite database
conn = sqlite3.connect("bluestock_mf.db")

# Read SQL queries file
with open("queries.sql", "r") as file:
    sql_text = file.read()

query = ""
query_number = 0

# Execute each SQL query
for line in sql_text.splitlines():

    query += line + "\n"

    if sqlite3.complete_statement(query):

        if query.strip():
            query_number += 1

            try:
                result = pd.read_sql_query(query, conn)

                print("\n" + "=" * 50)
                print(f"QUERY {query_number}")
                print("=" * 50)

                print(result.to_string(index=False))

            except Exception as e:
                print(f"Query {query_number} Error: {e}")

        query = ""

conn.close()

print("\nALL SQL QUERIES EXECUTED!")