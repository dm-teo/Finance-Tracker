from flask import Flask, render_template, request, redirect, url_for
import webapp_db as db
from datetime import datetime

app = Flask(__name__)

# This is our main homepage.
@app.route('/')
def home():
    # Get the year and month from the form submission.
    # We use .get() and provide a default value in case they are not present.
    # The 'type=int' part automatically converts them to integers.
    year = request.args.get('year', default=datetime.now().year, type=int)
    month = request.args.get('month', default=datetime.now().month, type=int)
    # When the page loads, we get all transactions from the database.
    transactions = db.view_transactions()
    total_income, total_expenses, net_balance = db.view_summary(year, month)
    # We pass that list of transactions to our HTML template.
    selected_date = datetime(year, month, 1)
    return render_template('home.html', transactions=transactions, total_income=total_income, total_expenses=total_expenses, net_balance=net_balance, selected_date=selected_date)

# This route handles the form submission.
@app.route('/add', methods=['POST'])
def add_transaction():
    # We get the data from the form using request.form
    trans_type = request.form['type']
    description = request.form['description']
    amount = float(request.form['amount'])
    category = request.form['category']

    # Based on the user's choice, we call the correct function.
    if trans_type == 'income':
        #we don't need a category for income
        db.add_income(description, amount)
    else:
        #for expenses we pass all 3
        db.add_expense(description, amount, category)

    # After adding the data, we redirect the user back to the homepage.
    # This will automatically refresh the page and show the new transaction.
    return redirect(url_for('home'))

@app.route('/delete/<int:transaction_id>', methods=['POST'])
def delete(transaction_id):
    db.delete_transaction(transaction_id)
    return redirect(url_for('home'))

if __name__ == '__main__':
    db.init_db()
    app.run(debug=True)
