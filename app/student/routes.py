from datetime import date

from sqlalchemy.orm import joinedload
from flask import render_template, redirect, url_for, flash, abort
from flask_login import current_user

from app.student import student_bp
from app.student.forms import StudentProfileForm
from app.extensions import db
from app.models import StudentProfile, Drive, Application, CompanyProfile
from app.utils.decorators import role_required
from app.utils.helpers import save_resume_file


def get_current_student():
    student = (
        StudentProfile.query
        .options(joinedload(StudentProfile.user))
        .filter_by(user_id=current_user.id)
        .first()
    )
    return student


def ensure_student_access(student: StudentProfile):
    if not student:
        abort(404)

    if not student.user or not student.user.is_active:
        abort(403)

    return None


@student_bp.route("/dashboard")
@role_required("student")
def dashboard():
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    approved_drives = (
        Drive.query
        .options(joinedload(Drive.company))
        .join(CompanyProfile, Drive.company_id == CompanyProfile.id)
        .filter(
            Drive.status == "approved",
            Drive.is_active.is_(True),
            Drive.application_deadline >= date.today(),
            CompanyProfile.approval_status == "approved",
        )
        .order_by(Drive.application_deadline.asc())
        .all()
    )

    applications = (
        Application.query
        .options(joinedload(Application.drive).joinedload(Drive.company))
        .filter_by(student_id=student.id)
        .order_by(Application.application_date.desc())
        .all()
    )

    applied_drive_ids = {application.drive_id for application in applications}

    return render_template(
        "student/dashboard.html",
        student=student,
        approved_drives=approved_drives,
        applications=applications,
        applied_drive_ids=applied_drive_ids,
    )


@student_bp.route("/profile", methods=["GET", "POST"])
@role_required("student")
def profile():
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    form = StudentProfileForm(obj=student)

    if form.validate_on_submit():
        existing_student = (
            StudentProfile.query
            .filter(
                StudentProfile.college_id == form.college_id.data.strip(),
                StudentProfile.id != student.id,
            )
            .first()
        )

        if existing_student:
            flash("College ID already exists.", "danger")
            return render_template("student/profile.html", form=form, student=student)

        student.full_name = form.full_name.data.strip()
        student.college_id = form.college_id.data.strip()
        student.department = form.department.data.strip()
        student.phone = form.phone.data.strip()
        student.cgpa = form.cgpa.data
        student.skills = form.skills.data.strip() if form.skills.data else None
        student.graduation_year = form.graduation_year.data

        if form.resume.data:
            saved_filename = save_resume_file(form.resume.data)
            if not saved_filename:
                flash("Invalid resume file. Upload PDF, DOC, or DOCX only.", "danger")
                return render_template("student/profile.html", form=form, student=student)
            student.resume_filename = saved_filename

        db.session.commit()
        flash("Student profile updated successfully.", "success")
        return redirect(url_for("student.profile"))

    return render_template("student/profile.html", form=form, student=student)


@student_bp.route("/drives")
@role_required("student")
def drives():
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    approved_drives = (
        Drive.query
        .options(joinedload(Drive.company))
        .join(CompanyProfile, Drive.company_id == CompanyProfile.id)
        .filter(
            Drive.status == "approved",
            Drive.is_active.is_(True),
            Drive.application_deadline >= date.today(),
            CompanyProfile.approval_status == "approved",
        )
        .order_by(Drive.application_deadline.asc())
        .all()
    )

    applied_drive_ids = {
        drive_id for (drive_id,) in db.session.query(Application.drive_id).filter_by(student_id=student.id).all()
    }

    return render_template(
        "student/drives.html",
        drives=approved_drives,
        applied_drive_ids=applied_drive_ids,
    )


@student_bp.route("/drive/<int:drive_id>")
@role_required("student")
def drive_detail(drive_id):
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    drive = (
        Drive.query
        .options(joinedload(Drive.company))
        .join(CompanyProfile, Drive.company_id == CompanyProfile.id)
        .filter(
            Drive.id == drive_id,
            Drive.status == "approved",
            Drive.is_active.is_(True),
            CompanyProfile.approval_status == "approved",
        )
        .first_or_404()
    )

    existing_application = Application.query.filter_by(
        student_id=student.id,
        drive_id=drive.id,
    ).first()

    return render_template(
        "student/drive_detail.html",
        drive=drive,
        existing_application=existing_application,
    )


@student_bp.route("/drive/<int:drive_id>/apply", methods=["POST"])
@role_required("student")
def apply_to_drive(drive_id):
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    drive = (
        Drive.query
        .join(CompanyProfile, Drive.company_id == CompanyProfile.id)
        .filter(
            Drive.id == drive_id,
            Drive.status == "approved",
            Drive.is_active.is_(True),
            Drive.application_deadline >= date.today(),
            CompanyProfile.approval_status == "approved",
        )
        .first_or_404()
    )

    existing_application = Application.query.filter_by(
        student_id=student.id,
        drive_id=drive.id,
    ).first()

    if existing_application:
        flash("You have already applied for this drive.", "warning")
        return redirect(url_for("student.drive_detail", drive_id=drive.id))

    application = Application(
        student_id=student.id,
        drive_id=drive.id,
        status="applied",
    )

    db.session.add(application)
    db.session.commit()

    flash("Application submitted successfully.", "success")
    return redirect(url_for("student.applications"))


@student_bp.route("/applications")
@role_required("student")
def applications():
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    applications_list = (
        Application.query
        .options(joinedload(Application.drive).joinedload(Drive.company))
        .filter_by(student_id=student.id)
        .order_by(Application.application_date.desc())
        .all()
    )

    return render_template(
        "student/applications.html",
        applications=applications_list,
    )


@student_bp.route("/history")
@role_required("student")
def history():
    student = get_current_student()
    access_check = ensure_student_access(student)
    if access_check:
        return access_check

    history_records = (
        Application.query
        .options(joinedload(Application.drive).joinedload(Drive.company))
        .filter(
            Application.student_id == student.id,
            Application.status.in_(["shortlisted", "selected", "rejected"]),
        )
        .order_by(Application.updated_at.desc())
        .all()
    )

    return render_template(
        "student/history.html",
        history_records=history_records,
    )