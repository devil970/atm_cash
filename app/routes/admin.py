from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app import mysql
from functools import wraps

bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@bp.route('/')
@admin_required
def panel():
    search = request.args.get('search', '').strip()
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) as total FROM users WHERE is_admin=0")
    total_users = cur.fetchone()['total']
    cur.execute("SELECT SUM(balance) as total FROM users WHERE is_admin=0")
    total_balance = cur.fetchone()['total'] or 0
    cur.execute("SELECT COUNT(*) as total FROM transactions")
    total_tx = cur.fetchone()['total']
    if search:
        cur.execute("SELECT * FROM users WHERE is_admin=0 AND card_number LIKE %s ORDER BY created_at DESC", [f'%{search}%'])
    else:
        cur.execute("SELECT * FROM users WHERE is_admin=0 ORDER BY created_at DESC")
    users = cur.fetchall()
    cur.close()
    return render_template('admin.html', users=users,
                           total_users=total_users,
                           total_balance=total_balance,
                           total_tx=total_tx,
                           search=search)

@bp.route('/block/<int:uid>')
@admin_required
def block_user(uid):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET is_blocked = NOT is_blocked WHERE id=%s", [uid])
    mysql.connection.commit()
    cur.close()
    flash('User status updated', 'info')
    return redirect(url_for('admin.panel'))

@bp.route('/delete/<int:uid>')
@admin_required
def delete_user(uid):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM transactions WHERE user_id=%s", [uid])
    cur.execute("DELETE FROM users WHERE id=%s", [uid])
    mysql.connection.commit()
    cur.close()
    flash('User deleted', 'success')
    return redirect(url_for('admin.panel'))

@bp.route('/transactions')
@admin_required
def all_transactions():
    search = request.args.get('search', '').strip()
    cur = mysql.connection.cursor()
    if search:
        cur.execute("""
            SELECT t.*, u.full_name, u.card_number
            FROM transactions t
            JOIN users u ON t.user_id = u.id
            WHERE u.card_number LIKE %s
            ORDER BY t.created_at DESC
        """, [f'%{search}%'])
    else:
        cur.execute("""
            SELECT t.*, u.full_name, u.card_number
            FROM transactions t
            JOIN users u ON t.user_id = u.id
            ORDER BY t.created_at DESC
        """)
    transactions = cur.fetchall()
    cur.close()
    return render_template('admin_transactions.html', transactions=transactions, search=search)
