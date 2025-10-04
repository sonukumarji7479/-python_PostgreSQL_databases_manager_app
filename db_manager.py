# db_manager.py
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import sql 

# Load .env if present
load_dotenv()

# Read env vars, fallback to provided defaults (your password a1a2a3)
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "a1a2a3")   # fallback to a1a2a3

def get_conn(dbname='postgres'):
    """Return a psycopg2 connection or None (and print error)."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=int(DB_PORT),
            user=DB_USER,
            password=DB_PASSWORD,
            dbname=dbname
        )
        return conn
    except Exception as e:
        print("Connection Error:", e)
        return None

# --- Database functions ---
def create_database(dbname):
    conn = get_conn('postgres')
    if not conn:
        return
    try:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
        print(f"Database '{dbname}' created.")
    except Exception as e:
        print("Error creating database:", e)
    finally:
        conn.close()

def delete_database(dbname):
    conn = get_conn('postgres')
    if not conn:
        return
    try:
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(dbname)))
        print(f"Database '{dbname}' deleted (if existed).")
    except Exception as e:
        print("Error deleting database:", e)
    finally:
        conn.close()

# --- Table functions ---
def create_table(dbname, table_sql):
    conn = get_conn(dbname)
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(table_sql)
        conn.commit()
        print("Table created/altered successfully.")
    except Exception as e:
        print("Error creating table:", e)
    finally:
        conn.close()

def delete_table(dbname, tablename):
    conn = get_conn(dbname)
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(sql.SQL("DROP TABLE IF EXISTS {}").format(sql.Identifier(tablename)))
        conn.commit()
        print(f"Table '{tablename}' deleted (if existed).")
    except Exception as e:
        print("Error deleting table:", e)
    finally:
        conn.close()

def alter_table(dbname, alter_sql):
    conn = get_conn(dbname)
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(alter_sql)
        conn.commit()
        print("Table altered successfully.")
    except Exception as e:
        print("Error altering table:", e)
    finally:
        conn.close()

# --- Data functions ---
def insert_data(dbname, insert_sql, params=None):
    conn = get_conn(dbname)
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(insert_sql, params or ())
        conn.commit()
        print("Data inserted successfully.")
    except Exception as e:
        print("Error inserting data:", e)
    finally:
        conn.close()

def update_data(dbname, update_sql, params=None):
    conn = get_conn(dbname)
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(update_sql, params or ())
        conn.commit()
        print("Data updated successfully.")
    except Exception as e:
        print("Error updating data:", e)
    finally:
        conn.close()

def select_data(dbname, select_sql):
    conn = get_conn(dbname)
    if not conn:
        return
    try:
        with conn.cursor() as cur:
            cur.execute(select_sql)
            rows = cur.fetchall()
            if not rows:
                print("(No rows returned)")
            else:
                for r in rows:
                    print(r)
    except Exception as e:
        print("Error selecting data:", e)
    finally:
        conn.close()

# --- Menu ---
def menu():
    print("Using DB settings:")
    print(f"HOST={DB_HOST} PORT={DB_PORT} USER={DB_USER}")
    print("If these are wrong, edit .env or the script and try again.\n")

    while True:
        print("\n--- DB Manager ---")
        print("1) Create Database")
        print("2) Delete Database")
        print("3) Create Table")
        print("4) Delete Table")
        print("5) Insert Data")
        print("6) Update Data")
        print("7) Select Data")
        print("8) Alter Table")
        print("0) Exit")

        choice = input("Choice: ").strip()

        if choice == '1':
            dbname = input("Database name: ").strip()
            if dbname: create_database(dbname)
        elif choice == '2':
            dbname = input("Database name to delete: ").strip()
            if dbname: delete_database(dbname)
        elif choice == '3':
            dbname = input("Database name: ").strip()
            print("Example: CREATE TABLE student(id SERIAL PRIMARY KEY, name TEXT, marks INT);")
            sql_input = input("Enter full CREATE TABLE SQL:\nSQL> ").strip()
            if dbname and sql_input: create_table(dbname, sql_input)
        elif choice == '4':
            dbname = input("Database name: ").strip()
            tname = input("Table name to delete: ").strip()
            if dbname and tname: delete_table(dbname, tname)
        elif choice == '5':
            dbname = input("Database name: ").strip()
            print("Example: INSERT INTO student(name, marks) VALUES (%s, %s)")
            sql_input = input("INSERT SQL (with %s placeholders):\nSQL> ").strip()
            params = input("Params comma separated (or leave blank): ").strip()
            params_tuple = tuple(p.strip() for p in params.split(",")) if params else None
            if dbname and sql_input: insert_data(dbname, sql_input, params_tuple)
        elif choice == '6':
            dbname = input("Database name: ").strip()
            print("Example: UPDATE student SET marks=%s WHERE id=%s")
            sql_input = input("UPDATE SQL (with %s placeholders):\nSQL> ").strip()
            params = input("Params comma separated (or leave blank): ").strip()
            params_tuple = tuple(p.strip() for p in params.split(",")) if params else None
            if dbname and sql_input: update_data(dbname, sql_input, params_tuple)
        elif choice == '7':
            dbname = input("Database name: ").strip()
            sql_input = input("SELECT SQL (example: SELECT * FROM student):\nSQL> ").strip()
            if dbname and sql_input: select_data(dbname, sql_input)
        elif choice == '8':
            dbname = input("Database name: ").strip()
            sql_input = input("ALTER TABLE SQL (example: ALTER TABLE student ADD COLUMN age INT):\nSQL> ").strip()
            if dbname and sql_input: alter_table(dbname, sql_input)
        elif choice == '0':
            print("Exiting...")
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    menu()
