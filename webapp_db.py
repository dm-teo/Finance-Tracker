import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash

DATABASE = 'tracker.db'


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# In webapp_db.py

def add_user(username, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    password_hash = generate_password_hash(password)
    try:
        cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, password_hash))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def get_user(username):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    return user


def add_expense(user_id, description, amount, category):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    current_date = datetime.now().strftime('%Y-%m-%d')
    cursor.execute(
        'INSERT INTO transactions (user_id, type, description, amount, category, date) VALUES (?, ?, ?, ?, ?, ?)',
        (user_id, 'expense', description, amount, category, current_date)
    )
    conn.commit()
    conn.close()
    print(f"Added expense: '{description}'")


def add_income(user_id, description, amount):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    current_date = datetime.now().strftime('%Y-%m-%d')
    category = "Income"

    cursor.execute("INSERT INTO transactions (user_id, type, description, amount, category, date) VALUES (?, ?, ?, ?, ?, ?)",
                   (user_id, "income", description, amount, category, current_date))

    conn.commit()
    conn.close()



def view_transactions(user_id):
    """Retrieves all transactions from the database and returns them."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC, id DESC', (user_id,))
    rows = cursor.fetchall()
    conn.close()
    # Instead of printing, we return the list of rows.
    return rows


def view_summary(user_id, year, month):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    date = f"{year}-{month:02d}%"

    income_query = "SELECT SUM(amount) FROM transactions WHERE user_id = ? AND type = ? AND date LIKE ?"

    cursor.execute(income_query, (user_id, "income", date))
    # fetchone() gets the first (and in this case, only) row of results.
    income_result = cursor.fetchone()
    # The result will be a tuple like (5000.0,) or (None,) if there's no income.
    # This line safely gets the number or defaults to 0.
    total_income = income_result[0] if income_result[0] is not None else 0

    query = """
        SELECT category, SUM(amount)
        FROM transactions
        WHERE user_id = ? AND type = ? AND date LIKE ?
        GROUP BY category
    """

    # We provide a tuple with two values to match the two placeholders.
    cursor.execute(query, (user_id, 'expense', date))
    rows = cursor.fetchall()
    conn.close()

    total_expenses = 0
    for row in rows:
        total_expenses += row[1]  #row[1] is the SUM() amount

    net_balance = total_income - total_expenses
    return total_income, total_expenses, net_balance


def delete_transaction(transaction_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
    conn.commit()
    conn.close()


if __name__ == '__main__':
    init_db()

