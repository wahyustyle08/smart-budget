from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config["SECRET_KEY"] = "ganti-secret-key-anda"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///budget.db"

db = SQLAlchemy(app)

def rupiah(value):
    return "Rp {:,.0f}".format(value).replace(",", ".")

app.jinja_env.filters["rupiah"] = rupiah


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255))


@app.route("/")
def dashboard():

    transactions = Transaction.query.all()

    income = sum(
        t.amount for t in transactions
        if t.type == "income"
    )

    expense = sum(
        t.amount for t in transactions
        if t.type == "expense"
    )

    balance = income - expense

    recent_transactions = Transaction.query.order_by(
        Transaction.date.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        income=income,
        expense=expense,
        balance=balance,
        recent_transactions=recent_transactions
    )


@app.route("/transactions")
def transactions():

    data = Transaction.query.order_by(
        Transaction.date.desc()
    ).all()

    return render_template(
        "transactions.html",
        transactions=data
    )


@app.route("/add", methods=["GET", "POST"])
def add_transaction():

    if request.method == "POST":

        transaction = Transaction(
            date=datetime.strptime(
                request.form["date"],
                "%Y-%m-%d"
            ),
            type=request.form["type"],
            category=request.form["category"],
            amount=float(request.form["amount"]),
            description=request.form["description"]
        )

        db.session.add(transaction)
        db.session.commit()

        return redirect(url_for("transactions"))

    return render_template(
        "transaction_form.html"
    )


@app.route("/delete/<int:id>")
def delete_transaction(id):

    transaction = Transaction.query.get_or_404(id)

    db.session.delete(transaction)
    db.session.commit()

    return redirect(url_for("transactions"))


if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)