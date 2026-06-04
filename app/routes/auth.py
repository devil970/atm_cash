from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from app import mysql
import random
import string
from datetime import datetime

bp = Blueprint('auth', __name__)

def generate_card_number():
    return ''.join([str(random.randint(0, 9)) for _ in range(16)])

def generate_account_number():
    return ''.join([str(random.randint(0, 9)) for _ in range(12)])

def generate_cvv():
    return ''.join([str(random.randint(0, 9)) for _ in range(3)])

def generate_expiry():
    now = datetime.now()
    exp_year = (now.year + 5) % 100
    return f"{now.month:02d}/{exp_year:02d}"

def generate_ifsc():
    letters = ''.join(random.choices(string.ascii_uppercase, k=4))
    digits = ''.join([str(random.randint(0, 9)) for _ in range(7)])
    return f"{letters}0{digits}"

@bp.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('atm.dashboard'))
    return redirect(url_for('auth.login'))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        account = request.form['account_number']
        pin     = request.form['pin']

        cur = mysql.connection.cursor()
        cur.execute(
            "SELECT * FROM users WHERE account_number=%s OR card_number=%s",
            [account, account]
        )
        user = cur.fetchone()
        cur.close()

        if user and pin == user['pin']:
            if user['is_blocked']:
                flash('Account blocked. Contact admin.', 'danger')
                return redirect(url_for('auth.login'))

            session['user_id']   = user['id']
            session['full_name'] = user['full_name']
            session['is_admin']  = user['is_admin']

            if user['is_admin']:
                return redirect(url_for('admin.panel'))
            return redirect(url_for('atm.dashboard'))

        flash('Invalid account number or PIN', 'danger')
    return render_template('login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name  = request.form['full_name']
        email = request.form['email']
        phone = request.form['phone']
        pin   = request.form['pin']

        # Auto-generate card details
        card_number    = generate_card_number()
        account_number = generate_account_number()
        cvv            = generate_cvv()
        expiry_date    = generate_expiry()
        ifsc_code      = generate_ifsc()

        cur = mysql.connection.cursor()
        try:
            cur.execute("""
                INSERT INTO users (full_name, email, phone, card_number, account_number, cvv, expiry_date, ifsc_code, pin)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (name, email, phone, card_number, account_number, cvv, expiry_date, ifsc_code, pin))
            mysql.connection.commit()

            user_data = {
                'full_name':      name,
                'account_number': account_number,
                'card_number':    card_number,
                'cvv':            cvv,
                'expiry_date':    expiry_date,
                'ifsc_code':      ifsc_code
            }

            # Pass details to template for success popup
            return render_template('register.html',
                                   success=True,
                                   user_data=user_data)
        except Exception as e:
            mysql.connection.rollback()
            flash('Email already registered or error occurred.', 'danger')
        finally:
            cur.close()

    return render_template('register.html', success=False)

@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))


# ── AJAX: Forgot Account Number ──
@bp.route('/api/forgot-account', methods=['POST'])
def api_forgot_account():
    data  = request.get_json(force=True)
    name  = data.get('full_name', '').strip()
    email = data.get('email', '').strip().lower()

    if not name or not email:
        return jsonify({'success': False, 'message': 'All fields are required.'})

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT account_number FROM users WHERE LOWER(full_name)=LOWER(%s) AND LOWER(email)=%s AND is_admin=0",
        [name, email]
    )
    user = cur.fetchone()
    cur.close()

    if user and user['account_number']:
        return jsonify({'success': True, 'account_number': user['account_number']})
    return jsonify({'success': False, 'message': 'Account number not set. Please re-register or contact admin.'})


# ── AJAX: Forgot PIN ──
@bp.route('/api/forgot-pin', methods=['POST'])
def api_forgot_pin():
    data       = request.get_json(force=True)
    identifier = data.get('identifier', '').strip()

    if not identifier:
        return jsonify({'success': False, 'message': 'Please enter your account number or email.'})

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT pin FROM users WHERE (account_number=%s OR LOWER(email)=LOWER(%s)) AND is_admin=0",
        [identifier, identifier]
    )
    user = cur.fetchone()
    cur.close()

    if user:
        return jsonify({'success': True, 'pin': user['pin']})
    return jsonify({'success': False, 'message': 'No account found. Check your details.'})
