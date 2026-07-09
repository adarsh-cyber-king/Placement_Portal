from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload

from flask import render_template, request, redirect, url_for, flash, abort

from app.admin import admin_bp
from app.extensions import db
from app.models import User, StudentProfile, CompanyProfile, Drive, Application
from app.utils.decorators import role_required


@admin_bp.route("/dashboard")
@role_required("admin")
def dashboard():
    total_students = db.session.query(func.count(StudentProfile.id)).scalar() or 0
    total_companies = db.session.query(func.count(CompanyProfile.id)).scalar() or 0
    total_drives = db.session.query(func.count(Drive.id)).scalar() or 0
    total_applications = db.session.query(func.count(Application.id)).scalar() or 0

    pending_companies = (
        db.session.query(func.count(CompanyProfile.id))
        .filter(CompanyProfile.approval_status == "pending")
        .scalar()
        or 0
    )

    pending_drives = (
        db.session.query(func.count(Drive.id))
        .filter(Drive.status == "pending")
        .scalar()
        or 0
    )

    recent_companies = (
        CompanyProfile.query
        .options(joinedload(CompanyProfile.user))
        .order_by(CompanyProfile.created_at.desc())
        .limit(5)
        .all()
    )

    recent_drives = (
        Drive.query
        .options(joinedload(Drive.company))
        .order_by(Drive.created_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        total_applications=total_applications,
        pending_companies=pending_companies,
        pending_drives=pending_drives,
        recent_companies=recent_companies,
        recent_drives=recent_drives,
    )


@admin_bp.route("/companies")
@role_required("admin")
def companies():
    search = request.args.get("search", "").strip()

    query = CompanyProfile.query.options(joinedload(CompanyProfile.user))

    if search:
        query = query.filter(CompanyProfile.company_name.ilike(f"%{search}%"))

    companies_list = query.order_by(CompanyProfile.created_at.desc()).all()

    return render_template(
        "admin/companies.html",
        companies=companies_list,
        search=search,
    )


@admin_bp.route("/company/<int:company_id>/approve", methods=["POST"])
@role_required("admin")
def approve_company(company_id):
    company = CompanyProfile.query.get_or_404(company_id)
    company.approval_status = "approved"
    db.session.commit()

    flash(f"Company '{company.company_name}' approved successfully.", "success")
    return redirect(url_for("admin.companies"))


@admin_bp.route("/company/<int:company_id>/reject", methods=["POST"])
@role_required("admin")
def reject_company(company_id):
    company = CompanyProfile.query.get_or_404(company_id)
    company.approval_status = "rejected"
    db.session.commit()

    flash(f"Company '{company.company_name}' rejected.", "warning")
    return redirect(url_for("admin.companies"))


@admin_bp.route("/company/<int:company_id>/toggle-blacklist", methods=["POST"])
@role_required("admin")
def toggle_company_blacklist(company_id):
    company = CompanyProfile.query.options(joinedload(CompanyProfile.user)).get_or_404(company_id)

    if not company.user:
        abort(404)

    company.user.is_blacklisted = not company.user.is_blacklisted
    db.session.commit()

    state = "blacklisted" if company.user.is_blacklisted else "re-activated"
    flash(f"Company '{company.company_name}' has been {state}.", "info")
    return redirect(url_for("admin.companies"))


@admin_bp.route("/students")
@role_required("admin")
def students():
    search = request.args.get("search", "").strip()

    query = StudentProfile.query.options(joinedload(StudentProfile.user))

    if search:
        query = query.filter(
            or_(
                StudentProfile.full_name.ilike(f"%{search}%"),
                StudentProfile.college_id.ilike(f"%{search}%"),
                StudentProfile.phone.ilike(f"%{search}%"),
            )
        )

    students_list = query.order_by(StudentProfile.created_at.desc()).all()

    return render_template(
        "admin/students.html",
        students=students_list,
        search=search,
    )


@admin_bp.route("/student/<int:student_id>/toggle-blacklist", methods=["POST"])
@role_required("admin")
def toggle_student_blacklist(student_id):
    student = StudentProfile.query.options(joinedload(StudentProfile.user)).get_or_404(student_id)

    if not student.user:
        abort(404)

    student.user.is_blacklisted = not student.user.is_blacklisted
    db.session.commit()

    state = "blacklisted" if student.user.is_blacklisted else "re-activated"
    flash(f"Student '{student.full_name}' has been {state}.", "info")
    return redirect(url_for("admin.students"))


@admin_bp.route("/drives")
@role_required("admin")
def drives():
    status = request.args.get("status", "").strip()

    query = Drive.query.options(joinedload(Drive.company))

    if status:
        query = query.filter(Drive.status == status)

    drives_list = query.order_by(Drive.created_at.desc()).all()

    return render_template(
        "admin/drives.html",
        drives=drives_list,
        selected_status=status,
    )


@admin_bp.route("/drive/<int:drive_id>/approve", methods=["POST"])
@role_required("admin")
def approve_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    drive.status = "approved"
    drive.is_active = True
    db.session.commit()

    flash(f"Drive '{drive.drive_name}' approved successfully.", "success")
    return redirect(url_for("admin.drives"))


@admin_bp.route("/drive/<int:drive_id>/reject", methods=["POST"])
@role_required("admin")
def reject_drive(drive_id):
    drive = Drive.query.get_or_404(drive_id)
    drive.status = "rejected"
    drive.is_active = False
    db.session.commit()

    flash(f"Drive '{drive.drive_name}' rejected.", "warning")
    return redirect(url_for("admin.drives"))


@admin_bp.route("/applications")
@role_required("admin")
def applications():
    applications_list = (
        Application.query
        .options(
            joinedload(Application.student).joinedload(StudentProfile.user),
            joinedload(Application.drive).joinedload(Drive.company),
        )
        .order_by(Application.application_date.desc())
        .all()
    )

    return render_template(
        "admin/applications.html",
        applications=applications_list,
    )