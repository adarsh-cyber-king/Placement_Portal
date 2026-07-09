from datetime import datetime
from app.extensions import db


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)

    full_name = db.Column(db.String(120), nullable=False, index=True)
    college_id = db.Column(db.String(50), unique=True, nullable=False, index=True)
    department = db.Column(db.String(100), nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False, index=True)
    cgpa = db.Column(db.Float, nullable=True)
    skills = db.Column(db.Text, nullable=True)
    graduation_year = db.Column(db.Integer, nullable=True, index=True)
    resume_filename = db.Column(db.String(255), nullable=True)
    placement_status = db.Column(db.String(30), default="unplaced", nullable=False, index=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", back_populates="student_profile")
    applications = db.relationship(
        "Application",
        back_populates="student",
        cascade="all, delete-orphan",
        lazy=True
    )

    def __repr__(self) -> str:
        return f"<StudentProfile {self.id} {self.full_name}>"