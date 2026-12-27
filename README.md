# Typing Centre Management System

A web-based prototype designed to simplify customer management, service requests, application submissions, and follow-up tracking for a typing centre.

## About the Project

Typing centres handle different customer services and applications, which can involve multiple documents, customer records, and follow-ups.

This project explores how a simple digital management system can organize these processes and make information easier for staff to manage.

The system was developed using Python, Flask, SQLite, HTML, and CSS.

## Features

### 1. Dashboard
- Displays total customers and requests.
- Shows pending and completed requests.
- Provides an overview of recent requests.

### 2. Customer Management
- Add new customer records.
- View and search customer information.

### 3. Service Request Management
- Create and view service requests.
- Track request progress.
- Update request statuses.

### 4. Follow-up Management
- View customer follow-ups.
- Identify overdue follow-ups.

### 5. Customer Application Portal
- Allows customers to select a service.
- Displays illustrative document requirements based on the selected service.
- Provides a demonstration of application submission and file uploads.
- Generates a unique application reference number.

### 6. Staff Application Management
- View submitted applications.
- See the number of uploaded files.
- Update application statuses.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML | Webpage structure |
| CSS | Website styling |
| JavaScript | Dynamic document checklist |

## Project Structure

```text
typing-centre-manager/
│
├── app.py
├── database.py
├── instance/
│   └── (local database and demo uploads)
│
├── templates/
│   ├── base.html
│   ├── add_customer.html
│   ├── view_customers.html
│   ├── add_request.html
│   ├── view_requests.html
│   ├── follow_ups.html
│   ├── customer_portal.html
│   └── applications.html
│
├── static/
│   └── css/
│       └── style.css
│
├── README.md
└── .gitignore
```

## How to Run the Project

1. Clone the repository:

```bash
git clone https://github.com/svfj6z4tnt-del/typing-centre-management-system.git
```

2. Open the project folder:

```bash
cd typing-centre-management-system
```

3. Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

4. Install Flask:

```bash
pip install Flask
```

5. Run the application:

```bash
python app.py
```

6. Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## Screenshots

Screenshots of the completed prototype will be added here.

- Dashboard
- Customer Management
- Customer Application Portal
- Staff Application Management
- Follow-up Management

## Future Improvements