from flask import render_template, redirect, request, flash, session
from flask import current_app as app
from .models import *
from applications.database import db


#opening the login page
@app.route('/')
def login_page():
    print("LOGIN PAGE HIT")
    return render_template('login.html')


#Handling the login page along with the sessions for student, admin and the company
@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    admin = Admin.query.filter_by(username=email, password=password).first()
    if admin:
        session['user_id'] = admin.id
        session['role'] = 'admin'
        return redirect('/admin/dashboard')

    student = Student.query.filter_by(email=email, password=password).first()
    if student:
        if student.status == "blacklisted":
            flash("You are blacklisted")
            return redirect('/')
        session['user_id'] = student.id
        session['role'] = 'student'
        return redirect('/student/dashboard')

    company = Company.query.filter_by(email=email, password=password).first()
    if company:
        if company.approval_status != "approved":
            flash("Company not approved yet")
            return redirect('/')
        if company.status == "blacklisted":
            flash("Company is blacklisted")
            return redirect('/')
        session['user_id'] = company.id
        session['role'] = 'company'
        return redirect('/company/dashboard')

    flash("Invalid credentials")
    return redirect('/')


#Handling the student registration page
@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'GET':
        return render_template('student_register.html')

    email = request.form.get('email')

    existing = Student.query.filter_by(email=email).first()
    if existing:
        flash("Email already registered")
        return redirect('/student/register')

    student = Student(
        first_name=request.form.get('first_name'),
        last_name=request.form.get('last_name'),
        email=email,
        password=request.form.get('password')
    )

    db.session.add(student)
    db.session.commit()

    flash("Registration successful")
    return redirect('/')


#Handling the company registration page
@app.route('/company/register', methods=['GET', 'POST'])
def company_register():
    if request.method == 'GET':
        return render_template('company_register.html')

    email = request.form.get('email')

    existing = Company.query.filter_by(email=email).first()
    if existing:
        flash("Company already registered")
        return redirect('/company/register')

    company = Company(
        company_name=request.form.get('company_name'),
        email=email,
        password=request.form.get('password'),
        hr_contact=request.form.get('hr_contact'),
        website=request.form.get('website')
    )

    db.session.add(company)
    db.session.commit()

    flash("Registration submitted. Wait for admin approval.")
    return redirect('/')


#Handling the admin dashboard page where he can see and approve the companies that are registered
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    companies = Company.query.all()
    students = Student.query.all()
    pending_companies = Company.query.filter_by(approval_status="pending").all()

    ongoing_drives = Drive.query.filter(Drive.status == "approved").all()
    pending_drives = Drive.query.filter_by(status="pending").all()

    applications = Application.query.all()

    return render_template(
    'admin_dashboard.html',
    companies=companies,
    students=students,
    pending_companies=pending_companies,
    pending_drives=pending_drives,
    ongoing_drives=ongoing_drives,
    applications=applications,

    total_students=len(students),
    total_companies=len(companies),
    total_drives=len(pending_drives) + len(ongoing_drives),
    total_applications=len(applications)
)


# Handling the studnet dashboard page along with display studnet name,and the approved drives
@app.route('/student/dashboard')
def student_dashboard():
    if 'role' not in session or session['role'] != 'student':
        return redirect('/')

    student_id = session['user_id']

    student = Student.query.get(student_id)

    drives = Drive.query.filter_by(status="approved").all()

    applications = Application.query.filter_by(student_id=student_id).all()

    applied_drive_ids = [app.drive_id for app in applications]

    return render_template(
        'student_dashboard.html',
        student=student, 
        drives=drives,
        applications=applications,
        applied_drive_ids=applied_drive_ids
    )


#Handling the student profile page where he can edit his details and upload his resume
import os
from werkzeug.utils import secure_filename

@app.route('/student/profile', methods=['GET', 'POST'])
def student_profile():
    if 'role' not in session or session['role'] != 'student':
        return redirect('/')

    student = Student.query.get(session['user_id'])

    if request.method == 'POST':
        student.first_name = request.form.get('first_name')
        student.last_name = request.form.get('last_name')

        file = request.files.get('resume')

        if file and file.filename != "":
            filename = secure_filename(file.filename)

            upload_path = os.path.join('static', 'resumes')
            os.makedirs(upload_path, exist_ok=True)

            file.save(os.path.join(upload_path, filename))

            student.resume = filename

        db.session.commit()
        flash("Profile updated successfully")
        return redirect('/student/dashboard')

    return render_template('student_profile.html', student=student)


#Handling student application history details
@app.route('/student/history')
def student_history():
    if 'role' not in session or session['role'] != 'student':
        return redirect('/')

    student_id = session['user_id']

    student = Student.query.get(student_id)
    applications = Application.query.filter_by(student_id=student_id).all()

    return render_template(
        'student_application_history.html',
        student=student,
        applications=applications
    )


#Handling the process of viewing drive detalis by student
@app.route('/student/drive/<int:id>')
def view_drive(id):
    if 'role' not in session or session['role'] != 'student':
        return redirect('/')

    drive = Drive.query.get(id)

    return render_template('drive_details.html', drive=drive)


# Handling the company dashboard bage, along with the create drive functionality and dinamically view all the created drives
@app.route('/company/dashboard')
def company_dashboard():

    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    company_id = session['user_id']

    company = Company.query.get(company_id)

    active_drives = Drive.query.filter_by(company_id=company_id).filter(Drive.status != "closed").all()
    previous_drives = Drive.query.filter_by(company_id=company_id, status="closed").all()

    return render_template(
        'company_dashboard.html',
        company=company,
        active_drives=active_drives,
        previous_drives=previous_drives
    )



# Handling the process of displaying all the approved drives to the student
@app.route('/student/apply/<int:drive_id>')
def apply_drive(drive_id):

    if 'role' not in session or session['role'] != 'student':
        return redirect('/')

    student_id = session['user_id']

    existing = Application.query.filter_by(
        student_id=student_id,
        drive_id=drive_id
    ).first()

    if existing:
        flash("Already applied")
        return redirect('/student/dashboard')

    application = Application(
        student_id=student_id,
        drive_id=drive_id
    )

    db.session.add(application)
    db.session.commit()

    flash("Applied successfully")
    return redirect('/student/dashboard')



#Handling the display of all application history to the admin
@app.route('/admin/applications')
def admin_applications():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    applications = Application.query.all()

    return render_template(
        'admin_applications.html',
        applications=applications
    )

@app.route('/admin/application/<int:id>')
def admin_view_application(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    application = Application.query.get(id)

    return render_template(
        'admin_application_detail.html',
        application=application
    )




#Handling the request to approve a company registration by the admin
@app.route('/admin/company/approve/<int:id>')
def approve_company(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    company = Company.query.get(id)
    company.approval_status = "approved"

    db.session.commit()

    flash("Company approved")
    return redirect('/admin/dashboard')


#Handling a request to reject a company registration by the admin
@app.route('/admin/company/reject/<int:id>')
def reject_company(id):

    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    company = Company.query.get(id)
    company.approval_status = "rejected"

    db.session.commit()

    flash("Company rejected")
    return redirect('/admin/dashboard')



#Handling the view of the admin to the ongoing drives
@app.route('/admin/drive/<int:id>/applications')
def admin_view_drive_applications(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    drive = Drive.query.get(id)

    applications = Application.query.filter_by(drive_id=id).all()

    return render_template(
        'company_application_list.html',  
        applications=applications,
        drive=drive
    )


#Handling the creation of the drive by the company
from datetime import datetime
@app.route('/company/create_drive', methods=['GET', 'POST'])
def create_drive():
    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    company = Company.query.get(session['user_id'])

    if company.approval_status != "approved":
        flash("Your company is not approved yet")
        return redirect('/company/dashboard')

    if request.method == 'GET':
        return render_template('create_drive.html')

    from datetime import datetime
    deadline_str = request.form.get('deadline')
    deadline = datetime.strptime(deadline_str, "%Y-%m-%dT%H:%M")

    drive = Drive(
        company_id=session['user_id'],
        job_title=request.form.get('job_title'),
        job_description=request.form.get('job_description'),
        eligibility=request.form.get('eligibility'),
        deadline=deadline,
        salary=request.form.get('salary'),
        location=request.form.get('location'),
        status="pending"
    )

    db.session.add(drive)
    db.session.commit()

    flash("Drive created, waiting for admin approval")
    return redirect('/company/dashboard')


#Handling editing of drive by the company
@app.route('/company/drive/edit/<int:id>', methods=['GET', 'POST'])
def edit_drive(id):
    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    drive = Drive.query.get(id)

    if drive.company_id != session['user_id']:
        return redirect('/')

    if request.method == 'POST':
        drive.job_title = request.form.get('job_title')
        drive.job_description = request.form.get('job_description')
        drive.eligibility = request.form.get('eligibility')
        drive.salary = request.form.get('salary')
        drive.location = request.form.get('location')

        db.session.commit()
        flash("Drive updated successfully")

        return redirect('/company/dashboard')

    return render_template('create_drive.html', drive=drive)


#Handling the deletion of drive by the company
@app.route('/company/drive/delete/<int:id>')
def delete_drive(id):

    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    drive = Drive.query.get(id)

    if drive.company_id != session['user_id']:
        return redirect('/')

    applications = Application.query.filter_by(drive_id=id).all()

    for app in applications:
        db.session.delete(app)

    db.session.delete(drive)
    db.session.commit()

    flash("Drive deleted successfully")

    return redirect('/company/dashboard')


#checking if the drive is complete or not
@app.route('/company/drive/complete/<int:id>')
def complete_drive(id):
    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    drive = Drive.query.get(id)
    drive.status = "closed"

    db.session.commit()

    flash("Drive marked as completed")
    return redirect('/company/dashboard')


#Handling the approval of a drive registered by the company
@app.route('/admin/drive/approve/<int:id>')
def approve_drive(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    drive = Drive.query.get(id)
    drive.status = "approved"

    db.session.commit()

    flash("Drive approved")
    return redirect('/admin/dashboard')


#Handling the rejection of a drive registered by the company
@app.route('/admin/drive/reject/<int:id>')
def reject_drive(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    drive = Drive.query.get(id)
    drive.status = "rejected"

    db.session.commit()

    flash("Drive rejected")
    return redirect('/admin/dashboard')


#Handling the process where the company is able to view the applications of students
@app.route('/company/drive/<int:drive_id>/applications')
def view_applications(drive_id):
    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    drive = Drive.query.get(drive_id)

    applications = Application.query.filter_by(drive_id=drive_id).all()

    return render_template(
        'company_application_list.html',   # your file name
        applications=applications,
        drive=drive
    )


#Handling the process of viewing application of student by company
@app.route('/application/<int:id>')
def view_application(id):

    if 'role' not in session:
        return redirect('/')

    # allow BOTH admin and company
    if session['role'] not in ['admin', 'company']:
        return redirect('/')

    application = Application.query.get(id)

    return render_template(
        'student_application_company.html',
        application=application
    )


#HAndling the process of updating the status of a drive
@app.route('/company/application/update/<int:id>/<status>')
def update_application_status(id, status):
    if 'role' not in session or session['role'] != 'company':
        return redirect('/')

    application = Application.query.get(id)

    status = status.capitalize()

    if application.status == "Applied" and status in ["Shortlisted", "Rejected"]:
        application.status = status

    elif application.status == "Shortlisted" and status in ["Selected", "Rejected"]:
        application.status = status

    db.session.commit()

    return redirect(request.referrer)


#Handling the search bar of the admin page
@app.route('/admin/search')
def admin_search():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    query = request.args.get('q')

    if not query:
        return redirect('/admin/dashboard')

    students = Student.query.filter(
        (Student.first_name.contains(query)) |
        (Student.last_name.contains(query)) |
        (Student.email.contains(query)) |
        (Student.id.like(f"%{query}%"))
    ).all()

    companies = Company.query.filter(
        Company.company_name.contains(query)
    ).all()

    pending_companies = Company.query.filter_by(approval_status="pending").all()
    pending_drives = Drive.query.filter_by(status="pending").all()
    ongoing_drives = Drive.query.filter(Drive.status == "approved").all()
    applications = Application.query.all()

    return render_template(
        'admin_dashboard.html',
        students=students,
        companies=companies,
        pending_companies=pending_companies,
        pending_drives=pending_drives,
        ongoing_drives=ongoing_drives,
        applications=applications
    )


#Handling the blacklist button for admin on students
@app.route('/admin/student/blacklist/<int:id>')
def blacklist_student(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    student = Student.query.get(id)
    student.status = "blacklisted"

    db.session.commit()
    flash("Student blacklisted")

    return redirect('/admin/dashboard')


#Handling the blacklist button for admin on company
@app.route('/admin/company/blacklist/<int:id>')
def blacklist_company(id):
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/')

    company = Company.query.get(id)
    company.status = "blacklisted"

    db.session.commit()
    flash("Company blacklisted")

    return redirect('/admin/dashboard')



#Handling the logout button of the admin, student and companay dashboard pages
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')