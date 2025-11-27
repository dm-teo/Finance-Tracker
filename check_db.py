import sqlite3

# MAKE SURE THIS MATCHES THE FILE NAME IN YOUR webapp_db.py
DATABASE = 'tracker.db'


def check_contents():
    print(f"--- INSPECTING DATABASE: {DATABASE} ---")
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        # 1. Check Users
        print("\n[USERS TABLE]")
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        if users:
            for u in users:
                print(f"ID: {u[0]} | Username: '{u[1]}' | Hash starts with: {u[2][:10]}...")
        else:
            print(">> The Users table is EMPTY.")

        conn.close()
    except Exception as e:
        print(f"ERROR: Could not read database. {e}")


if __name__ == "__main__":
    check_contents()