from datetime import date
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from database import create_tables

app = Flask(__name__)

create_tables()


# HOME / DASHBOARD
@app.route("/")
def home():

    connection = sqlite3.connect("instance/typing_centre.db")
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM requests")
    total_requests = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM requests WHERE status = 'Pending'")
    pending_requests = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM requests WHERE status = 'Completed'")
    completed_requests = cursor.fetchone()[0]

    cursor.execute("""
        SELECT requests.request_id,
               customers.name,
               requests.service,
               requests.status,
               requests.created_at
        FROM requests
        JOIN customers
        ON requests.customer_id = customers.customer_id
        ORDER BY requests.request_id DESC
        LIMIT 5
    """)

    recent_requests = cursor.fetchall()

    connection.close()

    return render_template(
        "base.html",
        total_customers=total_customers,
        total_requests=total_requests,
        pending_requests=pending_requests,
        completed_requests=completed_requests,
        recent_requests=recent_requests
    )


# ADD CUSTOMER
@app.route("/add_customer", methods=["GET", "POST"])
def add_customer():

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]

        connection = sqlite3.connect("instance/typing_centre.db")
        cursor = connection.cursor()

        cursor.execute(
            "INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)",
            (name, phone, email)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    return render_template("add_customer.html")


# VIEW AND SEARCH CUSTOMERS
@app.route("/customers")
def view_customers():

    search = request.args.get("search", "")

    connection = sqlite3.connect("instance/typing_centre.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM customers
        WHERE name LIKE ? OR phone LIKE ?
    """, ("%" + search + "%", "%" + search + "%"))

    customers = cursor.fetchall()

    connection.close()

    return render_template(
        "view_customers.html",
        customers=customers
    )


# ADD NEW REQUEST
@app.route("/add_request", methods=["GET", "POST"])
def add_request():

    connection = sqlite3.connect("instance/typing_centre.db")
    cursor = connection.cursor()

    if request.method == "POST":

        customer_id = request.form["customer_id"]
        service = request.form["service"]
        description = request.form["description"]
        follow_up_date = request.form["follow_up_date"]

        cursor.execute(
            """INSERT INTO requests
            (customer_id, service, description, follow_up_date)
            VALUES (?, ?, ?, ?)""",
            (customer_id, service, description, follow_up_date)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()

    connection.close()

    return render_template("add_request.html", customers=customers)


# VIEW REQUESTS
@app.route("/requests")
def view_requests():

    connection = sqlite3.connect("instance/typing_centre.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT requests.*, customers.name
        FROM requests
        JOIN customers
        ON requests.customer_id = customers.customer_id
    """)

    all_requests = cursor.fetchall()

    connection.close()

    return render_template(
        "view_requests.html",
        requests=all_requests
    )


# UPDATE REQUEST STATUS
@app.route("/update_status/<int:request_id>", methods=["POST"])
def update_status(request_id):

    status = request.form["status"]

    connection = sqlite3.connect("instance/typing_centre.db")
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE requests SET status = ? WHERE request_id = ?",
        (status, request_id)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("view_requests"))


# VIEW FOLLOW-UPS
@app.route("/follow_ups")
def view_follow_ups():

    connection = sqlite3.connect("instance/typing_centre.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT requests.request_id,
               customers.name,
               requests.service,
               requests.follow_up_date,
               requests.status
        FROM requests
        JOIN customers
        ON requests.customer_id = customers.customer_id
        WHERE requests.follow_up_date IS NOT NULL
        ORDER BY requests.follow_up_date
    """)

    follow_ups = cursor.fetchall()

    connection.close()
    return render_template(
        "follow_ups.html",
        follow_ups=follow_ups,
        today=date.today().isoformat()
    )


if __name__ == "__main__":
    app.run(debug=True)
