from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from flask import render_template, redirect, url_for, flash, abort
from flask_login import current_user

from app.company import company_bp
from app.company.forms import CompanyProfileForm, DriveForm
from app.extensions import db
from app.models import CompanyProfile, Drive, Application
from app.utils.decorators import role_required


def get_current_company():
    company = (
        CompanyProfile.query
        .options(joinedload(CompanyProfile.user))
        .filter_by(user_id=current_user.id)
        .first()
    )
    return company


def ensure_company_access(company: CompanyProfile):
    if not company:
        abort(404)

    if company.approval_status != "approved":
        flash("Your company account is not approved yet.", "warning")
        return redirect(url_for("auth.login"))

    if not company.user or not company.user.is_active:
        abort(403)

    return None


@company_bp.route("/dashboard")
@role_required("company")
def dashboard():
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    drives = (
        Drive.query
        .filter_by(company_id=company.id)
        .order_by(Drive.created_at.desc())
        .all()
    )

    total_drives = len(drives)
    active_drives = sum(1 for drive in drives if drive.status == "approved" and drive.is_active)
    pending_drives = sum(1 for drive in drives if drive.status == "pending")

    applicant_counts = dict(
        db.session.query(Application.drive_id, func.count(Application.id))
        .join(Drive, Application.drive_id == Drive.id)
        .filter(Drive.company_id == company.id)
        .group_by(Application.drive_id)
        .all()
    )

    return render_template(
        "company/dashboard.html",
        company=company,
        drives=drives,
        total_drives=total_drives,
        active_drives=active_drives,
        pending_drives=pending_drives,
        applicant_counts=applicant_counts,
    )


@company_bp.route("/profile", methods=["GET", "POST"])
@role_required("company")
def profile():
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    form = CompanyProfileForm(obj=company)

    if form.validate_on_submit():
        company.company_name = form.company_name.data.strip()
        company.hr_name = form.hr_name.data.strip()
        company.hr_email = form.hr_email.data.strip().lower()
        company.contact_number = form.contact_number.data.strip()
        company.website = form.website.data.strip() if form.website.data else None
        company.description = form.description.data.strip() if form.description.data else None

        db.session.commit()
        flash("Company profile updated successfully.", "success")
        return redirect(url_for("company.profile"))

    return render_template("company/profile.html", form=form, company=company)


@company_bp.route("/drives")
@role_required("company")
def drives():
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    drives_list = (
        Drive.query
        .filter_by(company_id=company.id)
        .order_by(Drive.created_at.desc())
        .all()
    )

    applicant_counts = dict(
        db.session.query(Application.drive_id, func.count(Application.id))
        .join(Drive, Application.drive_id == Drive.id)
        .filter(Drive.company_id == company.id)
        .group_by(Application.drive_id)
        .all()
    )

    return render_template(
        "company/drives.html",
        drives=drives_list,
        applicant_counts=applicant_counts,
    )


@company_bp.route("/drive/create", methods=["GET", "POST"])
@role_required("company")
def create_drive():
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    form = DriveForm()

    if form.validate_on_submit():
        if form.application_deadline.data < date.today():
            flash("Application deadline cannot be in the past.", "danger")
            return render_template("company/drive_form.html", form=form, mode="Create")

        drive = Drive(
            company_id=company.id,
            drive_name=form.drive_name.data.strip(),
            job_title=form.job_title.data.strip(),
            job_description=form.job_description.data.strip(),
            eligibility_criteria=form.eligibility_criteria.data.strip() if form.eligibility_criteria.data else None,
            salary_package=form.salary_package.data.strip() if form.salary_package.data else None,
            location=form.location.data.strip() if form.location.data else None,
            application_deadline=form.application_deadline.data,
            status="pending",
            is_active=True,
        )

        db.session.add(drive)
        db.session.commit()

        flash("Placement drive created and sent for admin approval.", "success")
        return redirect(url_for("company.drives"))

    return render_template("company/drive_form.html", form=form, mode="Create")


@company_bp.route("/drive/<int:drive_id>/edit", methods=["GET", "POST"])
@role_required("company")
def edit_drive(drive_id):
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    drive = Drive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()

    form = DriveForm(obj=drive)

    if form.validate_on_submit():
        if form.application_deadline.data < date.today():
            flash("Application deadline cannot be in the past.", "danger")
            return render_template("company/drive_form.html", form=form, mode="Edit")

        drive.drive_name = form.drive_name.data.strip()
        drive.job_title = form.job_title.data.strip()
        drive.job_description = form.job_description.data.strip()
        drive.eligibility_criteria = form.eligibility_criteria.data.strip() if form.eligibility_criteria.data else None
        drive.salary_package = form.salary_package.data.strip() if form.salary_package.data else None
        drive.location = form.location.data.strip() if form.location.data else None
        drive.application_deadline = form.application_deadline.data

        if drive.status == "approved":
            drive.status = "pending"

        db.session.commit()

        flash("Placement drive updated successfully. Re-approval may be required.", "success")
        return redirect(url_for("company.drives"))

    return render_template("company/drive_form.html", form=form, mode="Edit")


@company_bp.route("/drive/<int:drive_id>/delete", methods=["POST"])
@role_required("company")
def delete_drive(drive_id):
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    drive = Drive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()

    db.session.delete(drive)
    db.session.commit()

    flash("Placement drive deleted successfully.", "info")
    return redirect(url_for("company.drives"))


@company_bp.route("/drive/<int:drive_id>/close", methods=["POST"])
@role_required("company")
def close_drive(drive_id):
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    drive = Drive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    drive.status = "closed"
    drive.is_active = False
    db.session.commit()

    flash("Placement drive closed successfully.", "warning")
    return redirect(url_for("company.drives"))


@company_bp.route("/drive/<int:drive_id>/applications")
@role_required("company")
def view_applications(drive_id):
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    drive = (
        Drive.query
        .options(joinedload(Drive.company))
        .filter_by(id=drive_id, company_id=company.id)
        .first_or_404()
    )

    applications = (
        Application.query
        .options(joinedload(Application.student))
        .filter_by(drive_id=drive.id)
        .order_by(Application.application_date.desc())
        .all()
    )

    return render_template(
        "company/applications.html",
        drive=drive,
        applications=applications,
    )


@company_bp.route("/application/<int:application_id>/update/<string:new_status>", methods=["POST"])
@role_required("company")
def update_application_status(application_id, new_status):
    company = get_current_company()
    access_check = ensure_company_access(company)
    if access_check:
        return access_check

    allowed_statuses = {"shortlisted", "selected", "rejected"}
    if new_status not in allowed_statuses:
        abort(400)

    application = (
        Application.query
        .join(Drive, Application.drive_id == Drive.id)
        .filter(
            Application.id == application_id,
            Drive.company_id == company.id,
        )
        .first_or_404()
    )

    application.status = new_status

    if new_status == "selected" and application.student:
        application.student.placement_status = "placed"

    db.session.commit()

    flash(f"Application status updated to '{new_status}'.", "success")
    return redirect(url_for("company.view_applications", drive_id=application.drive_id))