
from datetime import date
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
import uuid
from werkzeug.utils import secure_filename
from database import create_tables

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

UPLOAD_FOLDER = os.path.join(app.instance_path, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}

DATABASE = os.path.join(app.instance_path, "typing_centre.db")

ALLOWED_SERVICES = [
    "New Visa Application",
    "Family Visa",
    "Family Visa Renewal",
    "Visit Visa",
    "Visa Renewal",
    "Abu Dhabi Visa Services",
    "Emirates ID",
    "Emirates ID Renewal",
    "Medical Fitness",
    "Passport Renewal",
    "Medical Insurance"
]

# These are illustrative demo checklists, not official requirements.
SERVICE_DOCUMENTS = {
    "New Visa Application": [
        "Dummy passport sample",
        "Dummy photograph"
    ],
    "Family Visa": [
        "Dummy sponsor document",
        "Dummy passport sample",
        "Dummy photograph"
    ],
    "Family Visa Renewal": [
        "Dummy passport sample",
        "Dummy visa sample"
    ],
    "Visit Visa": [
        "Dummy passport sample",
        "Dummy photograph"
    ],
    "Visa Renewal": [
        "Dummy passport sample",
        "Dummy visa sample"
    ],
    "Abu Dhabi Visa Services": [
        "Dummy application document"
    ],
    "Emirates ID": [
        "Dummy identity document"
    ],
    "Emirates ID Renewal": [
        "Dummy identity document"
    ],
    "Medical Fitness": [
        "Dummy application document"
    ],
    "Passport Renewal": [
        "Dummy passport sample"
    ],
    "Medical Insurance": [
        "Dummy insurance application"
    ]
}


def get_connection():
    return sqlite3.connect(DATABASE)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


create_tables()


# HOME / DASHBOARD
@app.route("/")
def home():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM requests")
    total_requests = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status = 'Pending'"
    )
    pending_requests = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM requests WHERE status = 'Completed'"
    )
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

        name = request.form["name"].strip()
        phone = request.form["phone"].strip()
        email = request.form.get("email", "").strip()

        if not name or not phone:
            return "Name and phone are required.", 400

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO customers (name, phone, email)
            VALUES (?, ?, ?)
            """,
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

    connection = get_connection()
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

    if request.method == "POST":

        customer_id = request.form["customer_id"]
        service = request.form["service"]
        description = request.form.get("description", "")
        follow_up_date = request.form.get("follow_up_date") or None

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO requests
            (customer_id, service, description, follow_up_date)
            VALUES (?, ?, ?, ?)
            """,
            (customer_id, service, description, follow_up_date)
        )

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()

    connection.close()

    return render_template(
        "add_request.html",
        customers=customers
    )


# VIEW REQUESTS
@app.route("/requests")
def view_requests():

    connection = get_connection()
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

    status = request.form.get("status")

    allowed_statuses = [
        "New",
        "Pending",
        "In Progress",
        "Completed"
    ]

    if status not in allowed_statuses:
        return "Invalid status.", 400

    connection = get_connection()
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

    connection = get_connection()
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


# CUSTOMER PORTAL
@app.route("/customer_portal")
def customer_portal():

    return render_template(
        "customer_portal.html",
        services=ALLOWED_SERVICES
    )


# CUSTOMER APPLICATION SUBMISSION + DOCUMENT UPLOADS
@app.route("/customer_application", methods=["POST"])
def customer_application():

    customer_name = request.form.get(
        "customer_name", ""
    ).strip()

    phone = request.form.get("phone", "").strip()
    service = request.form.get("service", "").strip()

    if not customer_name or not phone or service not in ALLOWED_SERVICES:
        return "Please enter valid application details.", 400

    required_documents = SERVICE_DOCUMENTS[service]

    uploaded_files = []

    try:
        for i, expected_label in enumerate(required_documents):

            file = request.files.get(f"document_{i}")
            submitted_label = request.form.get(
                f"document_label_{i}", ""
            ).strip()

            if submitted_label != expected_label:
                raise ValueError("Document information is invalid.")

            if file is None or not file.filename:
                raise ValueError("Please select all required demo files.")

            safe_name = secure_filename(file.filename)

            if not safe_name or not allowed_file(safe_name):
                raise ValueError(
                    "Only PDF, JPG, JPEG and PNG files are accepted."
                )

            stored_filename = f"{uuid.uuid4().hex}.{safe_name.rsplit('.', 1)[1].lower()}"

            file_path = os.path.join(
                UPLOAD_FOLDER,
                stored_filename
            )

            file.save(file_path)

            uploaded_files.append({
                "path": file_path,
                "label": expected_label,
                "filename": stored_filename
            })

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO applications
            (customer_name, phone, service)
            VALUES (?, ?, ?)
        """, (customer_name, phone, service))

        application_id = cursor.lastrowid

        for uploaded in uploaded_files:

            cursor.execute("""
                INSERT INTO application_documents
                (application_id, document_name, stored_filename)
                VALUES (?, ?, ?)
            """, (
                application_id,
                uploaded["label"],
                uploaded["filename"]
            ))

        connection.commit()
        connection.close()

    except Exception as error:

        for uploaded in uploaded_files:
            if os.path.exists(uploaded["path"]):
                os.remove(uploaded["path"])

        if "connection" in locals():
            connection.rollback()
            connection.close()

        return f"Application could not be submitted: {error}", 400

    return f"""
        <h1>Application submitted!</h1>
        <p>Your reference number is: TCM-{application_id:05d}</p>
        <p>Your demo application has been received.</p>
        <a href="/customer_portal">Return to Customer Portal</a>
    """


# STAFF APPLICATIONS DASHBOARD
@app.route("/applications")
def view_applications():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT applications.application_id,
               applications.customer_name,
               applications.phone,
               applications.service,
               applications.status,
               applications.created_at,
               COUNT(application_documents.document_id)
        FROM applications
        LEFT JOIN application_documents
        ON applications.application_id =
           application_documents.application_id
        GROUP BY applications.application_id
        ORDER BY applications.application_id DESC
    """)

    applications = cursor.fetchall()
    connection.close()

    return render_template(
        "applications.html",
        applications=applications
    )


# UPDATE APPLICATION STATUS
@app.route(
    "/update_application_status/<int:application_id>",
    methods=["POST"]
)
def update_application_status(application_id):

    status = request.form.get("status")

    allowed_statuses = [
        "New",
        "Pending",
        "In Progress",
        "Completed"
    ]

    if status not in allowed_statuses:
        return "Invalid status.", 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE applications
        SET status = ?
        WHERE application_id = ?
        """,
        (status, application_id)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("view_applications"))


if __name__ == "__main__":
    app.run(debug=True)
