# Placement Portal Application

## Overview

The Placement Portal Application is a web-based platform designed to streamline campus recruitment activities by connecting students, companies, and administrators through a centralized system.

The application provides role-based access control, allowing different users to perform actions relevant to their roles. Students can view opportunities and apply for jobs, companies can post job openings and manage applications, and administrators can oversee the entire placement process.

---

## Features

### Student Module

* Student registration and login
* Profile management
* Browse available job opportunities
* Apply for job postings
* Track application status

### Company Module

* Company registration and login
* Create and manage job postings
* View student applications
* Manage recruitment activities

### Administrator Module

* Administrator login
* Manage students and companies
* Monitor job postings
* Oversee placement activities
* Maintain platform integrity

---

## Technology Stack

### Backend

* Flask
* SQLAlchemy
* SQLite

### Frontend

* HTML
* CSS
* Bootstrap
* Jinja2 Templates

### Database

* SQLite

---

## Project Structure

```text
Placement-Portal-Application/
│
├── app.py
├── models.py
├── requirements.txt
├── templates/
├── static/
├── instance/
└── README.md
```

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/Anudeep-Reddy07/placement-portal-application.git
cd placement-portal-application
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### macOS/Linux

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

### Option 1

```bash
python app.py
```

### Option 2

```bash
flask run
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

---

## Admin Credentials

Replace the following with your actual credentials before publishing:

```text
Admin User ID: admin@gmail.com
Admin Password: admin123
```

If publishing this repository publicly, consider changing the password to a demo account before sharing.

---

## Learning Outcomes

* Flask web application development
* Database design using SQLite and SQLAlchemy
* Authentication and authorization
* Role-based access control
* Template rendering using Jinja2
* Frontend development with Bootstrap
* CRUD operations and database management

---

## Future Enhancements

* Resume upload functionality
* Email notifications
* Interview scheduling
* Company analytics dashboard
* Student placement statistics
* Role-based permissions enhancement

---

## Author

Anudeep Reddy

GitHub: https://github.com/Anudeep-Reddy07
LinkedIn: https://www.linkedin.com/in/anudeep-reddy-67b245351
