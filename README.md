# ATM Cash Withdrawal System

A full-stack ATM simulation web application built with **Python Flask**, **MySQL (XAMPP)**, and **HTML/CSS/JavaScript** with a modern fintech UI using Font Awesome icons.

---

## Live Preview

> Run locally at: `http://localhost:5000`

---

## Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python 3, Flask 3.0               |
| Database   | MySQL (via XAMPP / phpMyAdmin)    |
| Frontend   | HTML5, CSS3, Vanilla JavaScript   |
| Icons      | Font Awesome 6                    |
| ORM        | Flask-MySQLdb                     |

---

## Project Structure

```
ATM cash withdrawa/
├── run.py                        # Flask entry point
├── requirements.txt              # Python dependencies
├── schema.sql                    # Database schema + default admin
├── .gitignore
└── app/
    ├── __init__.py               # App factory + MySQL init
    ├── routes/
    │   ├── auth.py               # Login / Register / Logout / Forgot account & PIN
    │   ├── atm.py                # Withdraw / Deposit / Transfer / History / Passbook
    │   └── admin.py              # Admin panel / Block / Delete users
    ├── templates/
    │   ├── base.html             # Base layout with navbar
    │   ├── login.html            # Login + Forgot modals
    │   ├── register.html         # Registration + success popup
    │   ├── dashboard.html        # User dashboard + ATM card canvas
    │   ├── withdraw.html         # Cash withdrawal form
    │   ├── deposit.html          # Cash deposit form
    │   ├── transfer.html         # Fund transfer form
    │   ├── history.html          # Transaction history table
    │   ├── passbook.html         # Passbook view
    │   ├── admin.html            # Admin panel + user management
    │   └── admin_transactions.html  # All system transactions
    └── static/
        ├── css/style.css         # Global design system
        └── js/main.js            # Interactive effects
```

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/devil970/atm_cash.git
cd atm_cash
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start XAMPP

- Open **XAMPP Control Panel**
- Start **Apache** and **MySQL**

### 4. Create the Database

- Go to `http://localhost/phpmyadmin`
- Click **Import** → select `schema.sql` → click **Go**

### 5. Run the App

```bash
python run.py
```

Visit: `http://localhost:5000`

---

## Default Admin Login

| Field          | Value                  |
|----------------|------------------------|
| Account Number | `000000000000`         |
| Card Number    | `0000000000000000`     |
| PIN            | `1234`                 |

> Both account number and card number are accepted on the login page.

---

## Features

| Feature               | Description                                           |
|-----------------------|-------------------------------------------------------|
| User Registration     | Auto-generates card number, account number, CVV, IFSC |
| Login                 | Supports account number or card number + PIN          |
| Cash Withdrawal       | Limit ₹50,000/tx, quick-amount buttons                |
| Cash Deposit          | Instant balance update                                |
| Fund Transfer         | Card-to-card with dual transaction records            |
| Transaction History   | Full log per user                                     |
| Passbook              | Printable passbook view                               |
| ATM Card Viewer       | Canvas-rendered downloadable ATM card                 |
| Forgot Account Number | Retrieve via name + email (AJAX)                      |
| Forgot PIN            | Retrieve via account/email, auto-hides after 2 min    |
| Admin Panel           | Stats, search, block/unblock, delete users            |
| Admin Transactions    | View and search all system transactions               |
| Responsive UI         | Mobile, tablet, desktop support                       |

---

## Security Notes

- PINs are stored as plain text — **use bcrypt hashing in production**
- Change `app.secret_key` in `app/__init__.py` before deploying
- All routes protected with `login_required` / `admin_required` session checks
- Card number input restricted to digits via HTML pattern + JS

---

## Screenshots

> Dashboard, Login, Admin Panel, ATM Card — all with Font Awesome icons and a clean fintech design.

---

## Author

**devil970** — [github.com/devil970](https://github.com/devil970)

---

## License

MIT License — free to use and modify.
