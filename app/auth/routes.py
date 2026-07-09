from flask import render_template, redirect, url_for, flash, request, current_app
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from sqlalchemy import or_
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user

from app.auth import auth_bp
from app.auth.forms import LoginForm, StudentRegistrationForm, CompanyRegistrationForm
from app.extensions import db
from app.models import User, StudentProfile, CompanyProfile
from app.auth.forms import (
    LoginForm,
    StudentRegistrationForm,
    CompanyRegistrationForm,
    ForgotPasswordForm,
    ResetPasswordForm,
)

def _redirect_by_role(user):
    if user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    if user.role == "company":
        return redirect(url_for("company.dashboard"))
    if user.role == "student":
        return redirect(url_for("student.dashboard"))
    return redirect(url_for("home"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user)

    form = LoginForm()

    if form.validate_on_submit():
        identifier = form.username_or_email.data.strip()
        password = form.password.data

        user = User.query.filter(
            or_(User.username == identifier, User.email == identifier.lower())
        ).first()

        if not user or not user.check_password(password):
            flash("Invalid credentials.", "danger")
            return render_template("auth/login.html", form=form)

        if not user.is_active_user:
            flash("Your account is deactivated. Please contact admin.", "danger")
            return render_template("auth/login.html", form=form)

        if user.is_blacklisted:
            flash("Your account is blacklisted. Please contact admin.", "danger")
            return render_template("auth/login.html", form=form)

        if user.role == "company":
            company_profile = user.company_profile
            if not company_profile:
                flash("Company profile is missing. Contact admin.", "danger")
                return render_template("auth/login.html", form=form)

            if company_profile.approval_status != "approved":
                flash("Company account is pending admin approval.", "warning")
                return render_template("auth/login.html", form=form)

        login_user(user)
        flash("Login successful.", "success")

        next_page = request.args.get("next")
        if next_page:
            return redirect(next_page)

        return _redirect_by_role(user)

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
def logout():
    if current_user.is_authenticated:
        logout_user()
        flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/register/student", methods=["GET", "POST"])
def register_student():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user)

    form = StudentRegistrationForm()

    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            role="student",
            is_active_user=True,
            is_blacklisted=False,
        )
        user.set_password(form.password.data)

        student_profile = StudentProfile(
            user=user,
            full_name=form.full_name.data.strip(),
            college_id=form.college_id.data.strip(),
            department=form.department.data.strip(),
            phone=form.phone.data.strip(),
            cgpa=form.cgpa.data,
            skills=form.skills.data.strip() if form.skills.data else None,
            graduation_year=form.graduation_year.data,
            placement_status="unplaced",
        )

        db.session.add(user)
        db.session.add(student_profile)
        db.session.commit()

        flash("Student registration successful. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register_student.html", form=form)


@auth_bp.route("/register/company", methods=["GET", "POST"])
def register_company():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user)

    form = CompanyRegistrationForm()

    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            role="company",
            is_active_user=True,
            is_blacklisted=False,
        )
        user.set_password(form.password.data)

        company_profile = CompanyProfile(
            user=user,
            company_name=form.company_name.data.strip(),
            hr_name=form.hr_name.data.strip(),
            hr_email=form.hr_email.data.strip().lower(),
            contact_number=form.contact_number.data.strip(),
            website=form.website.data.strip() if form.website.data else None,
            description=form.description.data.strip() if form.description.data else None,
            approval_status="pending",
        )

        db.session.add(user)
        db.session.add(company_profile)
        db.session.commit()

        flash("Company registration submitted. Wait for admin approval before login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register_company.html", form=form)
@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user)

    form = ForgotPasswordForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()

        if user and user.is_active_user and not user.is_blacklisted:
            token = user.generate_reset_token()
            reset_link = url_for("auth.reset_password", token=token, _external=True)

            # Local demo mode: display the link as a flash message.
            # Later this can be replaced with SMTP/email delivery.
            flash(f"Password reset link generated: {reset_link}", "info")
        else:
            # Neutral response prevents account enumeration
            flash("If the account exists and is eligible, a reset link has been generated.", "info")
            return render_template("auth/forgot_password.html", form=form)

        flash("If the account exists and is eligible, a reset link has been generated.", "info")
        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    if current_user.is_authenticated:
        return _redirect_by_role(current_user)

    user = User.verify_reset_token(
        token,
        current_app.config["PASSWORD_RESET_TOKEN_MAX_AGE"]
    )

    if not user:
        flash("The password reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    if not user.is_active_user or user.is_blacklisted:
        flash("This account is not eligible for password reset.", "danger")
        return redirect(url_for("auth.login"))

    form = ResetPasswordForm()

    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()

        flash("Password reset successful. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", form=form)