from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    FloatField,
    IntegerField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    NumberRange,
)

from app.models import User, StudentProfile, CompanyProfile


class LoginForm(FlaskForm):
    username_or_email = StringField(
        "Username or Email",
        validators=[DataRequired(), Length(min=3, max=120)]
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6, max=128)]
    )
    submit = SubmitField("Login")


class StudentRegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password")]
    )

    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    college_id = StringField("College ID", validators=[DataRequired(), Length(max=50)])
    department = StringField("Department", validators=[DataRequired(), Length(max=100)])
    phone = StringField("Phone", validators=[DataRequired(), Length(max=20)])
    cgpa = FloatField("CGPA", validators=[Optional(), NumberRange(min=0.0, max=10.0)])
    skills = TextAreaField("Skills", validators=[Optional(), Length(max=2000)])
    graduation_year = IntegerField(
        "Graduation Year",
        validators=[Optional(), NumberRange(min=2000, max=2100)]
    )

    submit = SubmitField("Register as Student")

    def validate(self, extra_validators=None):
        initial_validation = super().validate(extra_validators=extra_validators)
        if not initial_validation:
            return False

        has_error = False

        if User.query.filter_by(username=self.username.data.strip()).first():
            self.username.errors.append("Username already exists.")
            has_error = True

        if User.query.filter_by(email=self.email.data.strip().lower()).first():
            self.email.errors.append("Email already exists.")
            has_error = True

        if StudentProfile.query.filter_by(college_id=self.college_id.data.strip()).first():
            self.college_id.errors.append("College ID already exists.")
            has_error = True

        return not has_error


class CompanyRegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Login Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password")]
    )

    company_name = StringField("Company Name", validators=[DataRequired(), Length(max=150)])
    hr_name = StringField("HR Contact Name", validators=[DataRequired(), Length(max=120)])
    hr_email = StringField("HR Email", validators=[DataRequired(), Email(), Length(max=120)])
    contact_number = StringField("Contact Number", validators=[DataRequired(), Length(max=20)])
    website = StringField("Website", validators=[Optional(), Length(max=255)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=3000)])

    submit = SubmitField("Register as Company")

    def validate(self, extra_validators=None):
        initial_validation = super().validate(extra_validators=extra_validators)
        if not initial_validation:
            return False

        has_error = False

        if User.query.filter_by(username=self.username.data.strip()).first():
            self.username.errors.append("Username already exists.")
            has_error = True

        if User.query.filter_by(email=self.email.data.strip().lower()).first():
            self.email.errors.append("Email already exists.")
            has_error = True

        if CompanyProfile.query.filter_by(company_name=self.company_name.data.strip()).first():
            self.company_name.errors.append("Company name already exists.")
            has_error = True

        return not has_error
    
class ForgotPasswordForm(FlaskForm):
    email = StringField("Registered Email", validators=[DataRequired(), Email(), Length(max=120)])
    submit = SubmitField("Send Reset Link")


class ResetPasswordForm(FlaskForm):
    password = PasswordField("New Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Reset Password")