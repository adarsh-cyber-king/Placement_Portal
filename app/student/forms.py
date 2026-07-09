from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileSize
from wtforms import StringField, TextAreaField, SubmitField, FloatField, IntegerField
from wtforms.validators import DataRequired, Length, Optional, NumberRange


class StudentProfileForm(FlaskForm):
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
    resume = FileField(
        "Resume",
        validators=[
            Optional(),
            FileAllowed(["pdf", "doc", "docx"], "Only PDF, DOC, and DOCX files are allowed."),
            FileSize(max_size=4 * 1024 * 1024, message="Resume size must be under 4 MB."),
        ],
    )
    submit = SubmitField("Update Profile")