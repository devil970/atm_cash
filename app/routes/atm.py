from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app import mysql
from functools import wraps
from decimal import Decimal

bp = Blueprint('atm', __name__)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

def get_user():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE id=%s", [session['user_id']])
    user = cur.fetchone()
    cur.close()
    return user

def record_transaction(user_id, t_type, amount, balance_after, note=''):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO transactions (user_id, type, amount, balance_after, note) VALUES (%s,%s,%s,%s,%s)",
        (user_id, t_type, amount, balance_after, note)
    )
    mysql.connection.commit()
    cur.close()

@bp.route('/dashboard')
@login_required
def dashboard():
    user = get_user()
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM transactions WHERE user_id=%s ORDER BY created_at DESC LIMIT 5", [session['user_id']])
    recent = cur.fetchall()
    cur.close()
    return render_template('dashboard.html', user=user, recent=recent)

@bp.route('/withdraw', methods=['GET', 'POST'])
@login_required
def withdraw():
    user = get_user()
    if request.method == 'POST':
        entered_pin = request.form.get('pin', '')
        if entered_pin != user['pin']:
            flash('Incorrect PIN. Please try again.', 'danger')
            return render_template('withdraw.html', user=user)
        amount = Decimal(request.form['amount'])
        if amount <= 0:
            flash('Enter a valid amount', 'danger')
        elif amount > user['balance']:
            flash('Insufficient balance', 'danger')
        elif amount > Decimal('50000'):
            flash('Withdrawal limit is ₹50,000 per transaction', 'warning')
        else:
            new_balance = user['balance'] - amount
            cur = mysql.connection.cursor()
            cur.execute("UPDATE users SET balance=%s WHERE id=%s", (new_balance, session['user_id']))
            mysql.connection.commit()
            cur.close()
            record_transaction(session['user_id'], 'withdraw', amount, new_balance)
            flash(f'₹{amount:,.2f} withdrawn successfully!', 'success')
            return redirect(url_for('atm.dashboard'))
    return render_template('withdraw.html', user=user)

@bp.route('/deposit', methods=['GET', 'POST'])
@login_required
def deposit():
    user = get_user()
    if request.method == 'POST':
        entered_pin = request.form.get('pin', '')
        if entered_pin != user['pin']:
            flash('Incorrect PIN. Please try again.', 'danger')
            return render_template('deposit.html', user=user)
        amount = Decimal(request.form['amount'])
        if amount <= 0:
            flash('Enter a valid amount', 'danger')
        else:
            new_balance = user['balance'] + amount
            cur = mysql.connection.cursor()
            cur.execute("UPDATE users SET balance=%s WHERE id=%s", (new_balance, session['user_id']))
            mysql.connection.commit()
            cur.close()
            record_transaction(session['user_id'], 'deposit', amount, new_balance)
            flash(f'₹{amount:,.2f} deposited successfully!', 'success')
            return redirect(url_for('atm.dashboard'))
    return render_template('deposit.html', user=user)

@bp.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer():
    user = get_user()
    if request.method == 'POST':
        entered_pin = request.form.get('pin', '')
        if entered_pin != user['pin']:
            flash('Incorrect PIN. Please try again.', 'danger')
            return render_template('transfer.html', user=user)
        to_account = request.form['to_account']
        amount     = Decimal(request.form['amount'])

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE account_number=%s AND is_blocked=0", [to_account])
        recipient = cur.fetchone()

        if not recipient:
            flash('Recipient account not found or blocked', 'danger')
        elif recipient['id'] == session['user_id']:
            flash('Cannot transfer to yourself', 'danger')
        elif amount <= 0 or amount > user['balance']:
            flash('Invalid amount or insufficient balance', 'danger')
        else:
            new_sender_bal = user['balance'] - amount
            new_recv_bal   = recipient['balance'] + amount
            cur.execute("UPDATE users SET balance=%s WHERE id=%s", (new_sender_bal, session['user_id']))
            cur.execute("UPDATE users SET balance=%s WHERE id=%s", (new_recv_bal, recipient['id']))
            mysql.connection.commit()
            record_transaction(session['user_id'], 'transfer', amount, new_sender_bal, f"To {recipient['account_number']}")
            record_transaction(recipient['id'],    'transfer', amount, new_recv_bal,   f"From {user['account_number']}")
            flash(f'₹{amount:,.2f} transferred to {recipient["full_name"]}!', 'success')
            return redirect(url_for('atm.dashboard'))
        cur.close()
    return render_template('transfer.html', user=user)

@bp.route('/history')
@login_required
def history():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM transactions WHERE user_id=%s ORDER BY created_at DESC", [session['user_id']])
    transactions = cur.fetchall()
    cur.close()
    return render_template('history.html', transactions=transactions)


@bp.route('/passbook')
@login_required
def passbook():
    from datetime import datetime
    user = get_user()
    cur  = mysql.connection.cursor()
    cur.execute("SELECT * FROM transactions WHERE user_id=%s ORDER BY created_at DESC", [session['user_id']])
    transactions = cur.fetchall()
    cur.close()
    return render_template('passbook.html', user=user, transactions=transactions,
                           now=datetime.now().strftime('%d %b %Y %H:%M'))
