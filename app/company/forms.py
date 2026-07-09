from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, DateField
from wtforms.validators import DataRequired, Length, Optional, URL


class CompanyProfileForm(FlaskForm):
    company_name = StringField("Company Name", validators=[DataRequired(), Length(max=150)])
    hr_name = StringField("HR Contact Name", validators=[DataRequired(), Length(max=120)])
    hr_email = StringField("HR Email", validators=[DataRequired(), Length(max=120)])
    contact_number = StringField("Contact Number", validators=[DataRequired(), Length(max=20)])
    website = StringField("Website", validators=[Optional(), Length(max=255), URL(require_tld=False)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=3000)])
    submit = SubmitField("Update Profile")


class DriveForm(FlaskForm):
    drive_name = StringField("Drive Name", validators=[DataRequired(), Length(max=150)])
    job_title = StringField("Job Title", validators=[DataRequired(), Length(max=150)])
    job_description = TextAreaField("Job Description", validators=[DataRequired(), Length(max=5000)])
    eligibility_criteria = TextAreaField("Eligibility Criteria", validators=[Optional(), Length(max=3000)])
    salary_package = StringField("Salary Package", validators=[Optional(), Length(max=100)])
    location = StringField("Location", validators=[Optional(), Length(max=100)])
    application_deadline = DateField("Application Deadline", validators=[DataRequired()], format="%Y-%m-%d")
    submit = SubmitField("Save Drive")