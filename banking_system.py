import json
import csv
import os
from datetime import datetime
from collections import defaultdict


# =========================
# STACK IMPLEMENTATION
# =========================

class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self.items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0

    def to_list(self):
        return list(self.items)

    def load_from_list(self, items):
        self.items = list(items) if items else []


# =========================
# BANKING SYSTEM
# =========================

class BankingSystem:

    DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    JSON_PATH = os.path.join(DATA_DIR, "accounts.json")
    CSV_PATH = os.path.join(DATA_DIR, "accounts.csv")
    STACK_PATH = os.path.join(DATA_DIR, "transaction_stack.json")

    def __init__(self):
        self.accounts = {}
        self.transaction_stack = Stack()
        os.makedirs(self.DATA_DIR, exist_ok=True)
        self.load_json()
        self._load_stack()

    def _now(self):
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _persist(self):
        self.save_json()
        self.save_csv()
        self._save_stack()

    def _save_stack(self):
        with open(self.STACK_PATH, "w", encoding="utf-8") as file:
            json.dump(self.transaction_stack.to_list(), file, indent=4)

    def _load_stack(self):
        if os.path.exists(self.STACK_PATH):
            with open(self.STACK_PATH, "r", encoding="utf-8") as file:
                self.transaction_stack.load_from_list(json.load(file))

    # ACCOUNT CREATION

    def create_account(self, acc_no, name, initial_balance=0.0):
        acc_no = str(acc_no).strip()
        name = str(name).strip()

        if not acc_no:
            return False, "Account number is required."

        if not name:
            return False, "Account holder name is required."

        if acc_no in self.accounts:
            return False, "Account already exists!"

        try:
            initial_balance = float(initial_balance)
        except (TypeError, ValueError):
            return False, "Invalid initial balance."

        if initial_balance < 0:
            return False, "Initial balance cannot be negative."

        self.accounts[acc_no] = {
            "name": name,
            "balance": initial_balance,
            "history": []
        }

        if initial_balance > 0:
            transaction = {
                "type": "deposit",
                "account": acc_no,
                "amount": initial_balance,
                "date": self._now(),
                "note": "Initial deposit"
            }
            self.accounts[acc_no]["history"].append(transaction)
            self.transaction_stack.push(transaction)

        self._persist()
        return True, "Account created successfully."

    # DEPOSIT

    def deposit(self, acc_no, amount):
        acc_no = str(acc_no).strip()

        if acc_no not in self.accounts:
            return False, "Account not found."

        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return False, "Invalid amount."

        if amount <= 0:
            return False, "Amount must be greater than zero."

        self.accounts[acc_no]["balance"] += amount

        transaction = {
            "type": "deposit",
            "account": acc_no,
            "amount": amount,
            "date": self._now()
        }

        self.accounts[acc_no]["history"].append(transaction)
        self.transaction_stack.push(transaction)
        self._persist()

        return True, f"Deposit of ₹{amount:,.2f} successful."

    # WITHDRAW

    def withdraw(self, acc_no, amount):
        acc_no = str(acc_no).strip()

        if acc_no not in self.accounts:
            return False, "Account not found."

        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return False, "Invalid amount."

        if amount <= 0:
            return False, "Amount must be greater than zero."

        if amount > self.accounts[acc_no]["balance"]:
            return False, "Insufficient balance."

        self.accounts[acc_no]["balance"] -= amount

        transaction = {
            "type": "withdraw",
            "account": acc_no,
            "amount": amount,
            "date": self._now()
        }

        self.accounts[acc_no]["history"].append(transaction)
        self.transaction_stack.push(transaction)
        self._persist()

        return True, f"Withdrawal of ₹{amount:,.2f} successful."

    # FUND TRANSFER

    def transfer(self, sender, receiver, amount):
        sender = str(sender).strip()
        receiver = str(receiver).strip()

        if sender not in self.accounts:
            return False, "Sender account not found."

        if receiver not in self.accounts:
            return False, "Receiver account not found."

        if sender == receiver:
            return False, "Cannot transfer to the same account."

        try:
            amount = float(amount)
        except (TypeError, ValueError):
            return False, "Invalid amount."

        if amount <= 0:
            return False, "Amount must be greater than zero."

        if amount > self.accounts[sender]["balance"]:
            return False, "Insufficient balance."

        self.accounts[sender]["balance"] -= amount
        self.accounts[receiver]["balance"] += amount

        transaction = {
            "type": "transfer",
            "from": sender,
            "to": receiver,
            "amount": amount,
            "date": self._now()
        }

        self.accounts[sender]["history"].append(transaction)
        self.accounts[receiver]["history"].append(transaction)
        self.transaction_stack.push(transaction)
        self._persist()

        return True, f"Transfer of ₹{amount:,.2f} from {sender} to {receiver} successful."

    # UNDO LAST TRANSACTION

    def undo_transaction(self):
        transaction = self.transaction_stack.pop()

        if transaction is None:
            return False, "No transaction to undo."

        ttype = transaction["type"]

        if ttype == "deposit":
            acc = transaction["account"]
            amount = transaction["amount"]
            if acc not in self.accounts:
                return False, "Cannot undo: account no longer exists."
            self.accounts[acc]["balance"] -= amount
            self._remove_last_matching_history(acc, transaction)
            message = "Deposit undone successfully."

        elif ttype == "withdraw":
            acc = transaction["account"]
            amount = transaction["amount"]
            if acc not in self.accounts:
                return False, "Cannot undo: account no longer exists."
            self.accounts[acc]["balance"] += amount
            self._remove_last_matching_history(acc, transaction)
            message = "Withdrawal undone successfully."

        elif ttype == "transfer":
            sender = transaction["from"]
            receiver = transaction["to"]
            amount = transaction["amount"]
            if sender not in self.accounts or receiver not in self.accounts:
                return False, "Cannot undo: one or both accounts no longer exist."
            self.accounts[sender]["balance"] += amount
            self.accounts[receiver]["balance"] -= amount
            self._remove_last_matching_history(sender, transaction)
            self._remove_last_matching_history(receiver, transaction)
            message = "Transfer undone successfully."

        else:
            return False, "Unknown transaction type."

        self._persist()
        return True, message

    def _remove_last_matching_history(self, acc_no, transaction):
        history = self.accounts[acc_no]["history"]
        for i in range(len(history) - 1, -1, -1):
            if self._transactions_match(history[i], transaction):
                history.pop(i)
                return

    def _transactions_match(self, a, b):
        keys = set(a.keys()) & set(b.keys())
        return all(a.get(k) == b.get(k) for k in keys if k != "note")

    # VIEW ACCOUNTS

    def get_accounts(self):
        return self.accounts

    def get_account(self, acc_no):
        return self.accounts.get(str(acc_no).strip())

    def display_accounts(self):
        if not self.accounts:
            return []
        return [
            {"account_no": acc, "name": data["name"], "balance": data["balance"]}
            for acc, data in self.accounts.items()
        ]

    # TRANSACTION HISTORY

    def transaction_history(self, acc_no):
        acc_no = str(acc_no).strip()
        if acc_no not in self.accounts:
            return None
        return list(reversed(self.accounts[acc_no]["history"]))

    def get_all_transactions(self):
        all_txns = []
        for acc_no, data in self.accounts.items():
            for txn in data["history"]:
                entry = dict(txn)
                entry["account_no"] = acc_no
                entry["holder_name"] = data["name"]
                all_txns.append(entry)
        all_txns.sort(key=lambda x: x.get("date", ""), reverse=True)
        return all_txns

    # TOP CUSTOMERS

    def top_customers(self, limit=5):
        if not self.accounts:
            return []

        sorted_accounts = sorted(
            self.accounts.items(),
            key=lambda x: x[1]["balance"],
            reverse=True
        )

        return [
            {
                "account_no": acc,
                "name": data["name"],
                "balance": data["balance"]
            }
            for acc, data in sorted_accounts[:limit]
        ]

    # ANALYTICS

    def get_dashboard_stats(self):
        accounts = self.display_accounts()
        total_balance = sum(a["balance"] for a in accounts)
        all_txns = self.get_all_transactions()
        return {
            "total_accounts": len(accounts),
            "total_balance": total_balance,
            "total_transactions": len(all_txns),
            "undo_available": not self.transaction_stack.is_empty(),
            "last_transaction": self.transaction_stack.peek()
        }

    def get_balance_trends(self):
        accounts = []
        balances = []
        for acc, data in sorted(self.accounts.items()):
            accounts.append(acc)
            balances.append(data["balance"])
        return {"labels": accounts, "balances": balances}

    def get_monthly_transaction_analysis(self):
        monthly = defaultdict(lambda: {"deposit": 0, "withdraw": 0, "transfer": 0, "count": 0})

        for txn in self.get_all_transactions():
            date_str = txn.get("date", "")
            try:
                month_key = datetime.strptime(date_str[:10], "%Y-%m-%d").strftime("%Y-%m")
            except ValueError:
                month_key = date_str[:7] if len(date_str) >= 7 else "Unknown"

            ttype = txn.get("type", "unknown")
            amount = float(txn.get("amount", 0))
            if ttype in monthly[month_key]:
                monthly[month_key][ttype] += amount
            monthly[month_key]["count"] += 1

        sorted_months = sorted(monthly.keys())
        return {
            "labels": sorted_months,
            "deposits": [monthly[m]["deposit"] for m in sorted_months],
            "withdrawals": [monthly[m]["withdraw"] for m in sorted_months],
            "transfers": [monthly[m]["transfer"] for m in sorted_months],
            "counts": [monthly[m]["count"] for m in sorted_months],
            "details": [
                {
                    "month": m,
                    "deposits": monthly[m]["deposit"],
                    "withdrawals": monthly[m]["withdraw"],
                    "transfers": monthly[m]["transfer"],
                    "total_count": monthly[m]["count"]
                }
                for m in sorted_months
            ]
        }

    def get_transaction_type_breakdown(self):
        breakdown = {"deposit": 0, "withdraw": 0, "transfer": 0}
        for txn in self.get_all_transactions():
            ttype = txn.get("type")
            if ttype in breakdown:
                breakdown[ttype] += 1
        return breakdown

    # SAVE JSON

    def save_json(self):
        with open(self.JSON_PATH, "w", encoding="utf-8") as file:
            json.dump(self.accounts, file, indent=4)

    # LOAD JSON

    def load_json(self):
        if os.path.exists(self.JSON_PATH):
            with open(self.JSON_PATH, "r", encoding="utf-8") as file:
                self.accounts = json.load(file)

    # SAVE CSV

    def save_csv(self):
        with open(self.CSV_PATH, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["AccountNo", "Name", "Balance", "TransactionCount"])
            for acc, data in self.accounts.items():
                writer.writerow([
                    acc,
                    data["name"],
                    data["balance"],
                    len(data.get("history", []))
                ])

    # EXIT / MANUAL SAVE

    def exit_system(self):
        self._persist()
        return True, "Data saved successfully."
