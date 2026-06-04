# 🏧 ATM Cash Withdrawal System

A full-stack ATM simulation built with **Python Flask**, **MySQL (XAMPP)**, and **HTML/CSS/JS**.

---

## 📁 Project Structure

```
ATM cash withdrawa/
├── run.py                  ← Flask entry point
├── requirements.txt
├── schema.sql              ← Database setup
└── app/
    ├── __init__.py         ← App factory + MySQL init
    ├── routes/
    │   ├── auth.py         ← Login / Register / Logout
    │   ├── atm.py          ← Withdraw / Deposit / Transfer / History
    │   └── admin.py        ← Admin panel
    ├── templates/
    │   ├── base.html
    │   ├── login.html
    │   ├── register.html
    │   ├── dashboard.html
    │   ├── withdraw.html
    │   ├── deposit.html
    │   ├── transfer.html
    │   ├── history.html
    │   ├── admin.html
    │   └── admin_transactions.html
    └── static/
        ├── css/style.css
        └── js/main.js
```

---

## ⚙️ Setup Instructions

### 1. Start XAMPP
- Start **Apache** and **MySQL** from XAMPP Control Panel.

### 2. Create the Database
- Open **phpMyAdmin** → `http://localhost/phpmyadmin`
- Click **Import** → select `schema.sql` → click **Go**

### 3. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the App
```bash
python run.py
```
Visit: `http://localhost:5000`

---

## 🔐 Default Admin Login
| Field       | Value                |
|-------------|----------------------|
| Card Number | `0000000000000000`   |
| PIN         | *(set via register)* |

> **Note:** The admin PIN hash in `schema.sql` is a placeholder.  
> Register a new admin manually via MySQL or update the hash using:
> ```python
> import bcrypt
> print(bcrypt.hashpw(b'your_pin', bcrypt.gensalt()).decode())
> ```
> Then update the `pin_hash` in the `users` table for the admin row.

---

## ✨ Features

| Feature              | Details                                      |
|----------------------|----------------------------------------------|
| User Registration    | Card number + PIN (bcrypt hashed)            |
| Login / Logout       | Session-based authentication                 |
| Cash Withdrawal      | Limit ₹50,000/tx, quick-amount buttons       |
| Cash Deposit         | Instant balance update                       |
| Fund Transfer        | Card-to-card with dual transaction records   |
| Transaction History  | Full log per user                            |
| Admin Panel          | Stats, block/unblock, delete users           |
| Admin Transactions   | View all system transactions                 |
| Responsive UI        | Mobile-friendly CSS grid layout              |

---

## 🔒 Security Notes
- PINs are hashed with **bcrypt** (never stored in plain text)
- All routes protected with `login_required` / `admin_required` decorators
- Card number input restricted to digits only (JS + HTML pattern)
- Change `app.secret_key` to a strong random value in production
