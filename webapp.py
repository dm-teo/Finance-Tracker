from flask import Flask, render_template, request, redirect, url_for, session, flash
import webapp_db as db
from datetime import datetime
from werkzeug.security import check_password_hash


app = Flask(__name__)
app.secret_key = 'secret_key_for_my_web_app_006'

@app.route('/')
def home():
    # If the user is already logged in, send them straight to the tracker
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('home.html')



@app.route('/login', methods = ['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.get_user(username)

        if user and check_password_hash(user[2], password):
            #user[2] is the hashed password from the database.
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect(url_for('dashboard'))

        else:
            flash("Invalid credentials.")
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/register', methods=['GET','POST'])
def register():
    # If they submitted the form (POST)
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if db.add_user(username, password):
            flash("Registration Successful! Please Log In.")
            return redirect(url_for('login'))
        else:
            flash("Username already exists. Please try another.")
            return redirect(url_for('register'))
    #if they just  visited the page (GET)
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


# This is our main homepage.
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    # Get the year and month from the form submission.
    # We use .get() and provide a default value in case they are not present.
    # The 'type=int' part automatically converts them to integers.
    year = request.args.get('year', default=datetime.now().year, type=int)
    month = request.args.get('month', default=datetime.now().month, type=int)
    # When the page loads, we get all transactions from the database.
    transactions = db.view_transactions(user_id)
    total_income, total_expenses, net_balance = db.view_summary(user_id, year, month)
    # We pass that list of transactions to our HTML template.
    selected_date = datetime(year, month, 1)
    return render_template('dashboard.html',
                           transactions=transactions,
                           total_income=total_income,
                           total_expenses=total_expenses,
                           net_balance=net_balance,
                           selected_date=selected_date,
                           username=session['username'])

# This route handles the form submission.
@app.route('/add', methods=['POST'])
def add_transaction():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # We get the data from the form using request.form
    user_id = session['user_id']
    trans_type = request.form['type']
    description = request.form['description']
    amount = float(request.form['amount'])
    category = request.form.get('category', 'Income')

    # Based on the user's choice, we call the correct function.
    if trans_type == 'income':
        #we don't need a category for income
        db.add_income(user_id, description, amount)
    else:
        #for expenses we pass all 3
        db.add_expense(user_id, description, amount, category)

    # After adding the data, we redirect the user back to the homepage.
    # This will automatically refresh the page and show the new transaction.
    return redirect(url_for('dashboard'))

@app.route('/delete/<int:transaction_id>', methods=['POST'])
def delete(transaction_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    db.delete_transaction(transaction_id)
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    db.init_db()
    app.run(debug=True)
