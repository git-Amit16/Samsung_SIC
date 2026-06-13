import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from banking_system import BankingSystem

app = Flask(__name__)
app.secret_key = "banking-system-secret-key-change-in-production"

bank = BankingSystem()


@app.context_processor
def inject_globals():
    return {"stats": bank.get_dashboard_stats()}


def get_account_choices():
    return [(acc, f"{acc} — {data['name']}") for acc, data in bank.get_accounts().items()]


@app.route("/")
def dashboard():
    stats = bank.get_dashboard_stats()
    top_customers = bank.top_customers(5)
    recent_transactions = bank.get_all_transactions()[:10]
    return render_template(
        "dashboard.html",
        stats=stats,
        top_customers=top_customers,
        recent_transactions=recent_transactions,
        accounts=bank.display_accounts()
    )


@app.route("/accounts")
def accounts_list():
    return render_template("accounts/list.html", accounts=bank.display_accounts())


@app.route("/accounts/create", methods=["GET", "POST"])
def create_account():
    if request.method == "POST":
        acc_no = request.form.get("account_no", "")
        name = request.form.get("name", "")
        initial_balance = request.form.get("initial_balance", "0")

        success, message = bank.create_account(acc_no, name, initial_balance)
        if success:
            flash(message, "success")
            return redirect(url_for("account_detail", acc_no=acc_no))
        flash(message, "danger")

    return render_template("accounts/create.html")


@app.route("/accounts/<acc_no>")
def account_detail(acc_no):
    account = bank.get_account(acc_no)
    if not account:
        flash("Account not found.", "danger")
        return redirect(url_for("accounts_list"))

    history = bank.transaction_history(acc_no)
    return render_template(
        "accounts/detail.html",
        account_no=acc_no,
        account=account,
        history=history
    )


@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if request.method == "POST":
        acc_no = request.form.get("account_no", "")
        amount = request.form.get("amount", "")

        success, message = bank.deposit(acc_no, amount)
        flash(message, "success" if success else "danger")
        if success:
            return redirect(url_for("account_detail", acc_no=acc_no))

    return render_template(
        "transactions/deposit.html",
        accounts=get_account_choices(),
        selected_account=request.args.get("account", "")
    )


@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "POST":
        acc_no = request.form.get("account_no", "")
        amount = request.form.get("amount", "")

        success, message = bank.withdraw(acc_no, amount)
        flash(message, "success" if success else "danger")
        if success:
            return redirect(url_for("account_detail", acc_no=acc_no))

    return render_template(
        "transactions/withdraw.html",
        accounts=get_account_choices(),
        selected_account=request.args.get("account", "")
    )


@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if request.method == "POST":
        sender = request.form.get("sender", "")
        receiver = request.form.get("receiver", "")
        amount = request.form.get("amount", "")

        success, message = bank.transfer(sender, receiver, amount)
        flash(message, "success" if success else "danger")
        if success:
            return redirect(url_for("account_detail", acc_no=sender))

    return render_template(
        "transactions/transfer.html",
        accounts=get_account_choices(),
        selected_sender=request.args.get("from", ""),
        selected_receiver=request.args.get("to", "")
    )


@app.route("/history")
def transaction_history():
    acc_no = request.args.get("account", "")
    history = None
    account = None

    if acc_no:
        account = bank.get_account(acc_no)
        if account:
            history = bank.transaction_history(acc_no)
        else:
            flash("Account not found.", "danger")

    return render_template(
        "transactions/history.html",
        accounts=get_account_choices(),
        selected_account=acc_no,
        account=account,
        history=history,
        all_transactions=bank.get_all_transactions() if not acc_no else None
    )


@app.route("/all-transactions")
def all_transactions():
    transactions = bank.get_all_transactions()
    breakdown = {"deposit": 0, "withdraw": 0, "transfer": 0}
    total_amount = 0.0
    for txn in transactions:
        ttype = txn.get("type")
        if ttype in breakdown:
            breakdown[ttype] += 1
        total_amount += float(txn.get("amount", 0))

    return render_template(
        "transactions/all.html",
        transactions=transactions,
        breakdown=breakdown,
        total_count=len(transactions),
        total_amount=total_amount
    )


@app.route("/undo", methods=["POST"])
def undo_transaction():
    success, message = bank.undo_transaction()
    flash(message, "success" if success else "warning")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/analytics")
def analytics():
    balance_trends = bank.get_balance_trends()
    monthly_analysis = bank.get_monthly_transaction_analysis()
    type_breakdown = bank.get_transaction_type_breakdown()
    top_customers = bank.top_customers(10)

    return render_template(
        "analytics.html",
        balance_trends=json.dumps(balance_trends),
        monthly_analysis=json.dumps(monthly_analysis),
        type_breakdown=json.dumps(type_breakdown),
        top_customers=top_customers,
        monthly_details=monthly_analysis.get("details", [])
    )


@app.route("/api/analytics")
def api_analytics():
    return jsonify({
        "balance_trends": bank.get_balance_trends(),
        "monthly_analysis": bank.get_monthly_transaction_analysis(),
        "type_breakdown": bank.get_transaction_type_breakdown(),
        "top_customers": bank.top_customers(10),
        "stats": bank.get_dashboard_stats()
    })


@app.route("/export")
def export_data():
    bank.exit_system()
    flash("Account data exported to JSON and CSV successfully.", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
