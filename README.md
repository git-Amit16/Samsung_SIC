# SecureBank — Flask Banking Web Application

A modern web-based banking management system built with Flask, reusing the original `Stack` and `BankingSystem` logic.

## Features

- Create bank accounts with optional initial balance
- Deposit, withdraw, and fund transfer
- Transaction history (per account or all accounts)
- Undo last transaction (Stack-based)
- JSON and CSV persistent storage (auto-save)
- Analytics dashboard with Chart.js
  - Account balance trends
  - Monthly transaction analysis
  - Top customers
  - Transaction type breakdown

## Project Structure

```
├── app.py                 # Flask routes and web layer
├── banking_system.py      # Core banking logic (Stack + BankingSystem)
├── data/                  # Auto-generated JSON/CSV storage
├── static/css/style.css   # Custom styling
├── static/js/charts.js    # Chart.js analytics
└── templates/             # HTML templates (Bootstrap 5)
```

## Setup & Run

```bash
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Usage

1. **Dashboard** — Overview stats, quick actions, top customers, recent transactions
2. **Accounts** — Create and manage multiple accounts
3. **Transactions** — Deposit, withdraw, transfer with validation
4. **History** — Filter transactions by account
5. **Analytics** — Interactive charts and monthly summaries
6. **Undo** — Revert the last deposit, withdrawal, or transfer via the navbar button

Data is automatically saved to `data/accounts.json`, `data/accounts.csv`, and `data/transaction_stack.json` after every operation.
