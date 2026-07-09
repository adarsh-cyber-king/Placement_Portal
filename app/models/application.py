from datetime import datetime
from app.extensions import db


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student_profiles.id"),
        nullable=False,
        index=True
    )
    drive_id = db.Column(
        db.Integer,
        db.ForeignKey("drives.id"),
        nullable=False,
        index=True
    )

    application_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    status = db.Column(
        db.String(20),
        default="applied",
        nullable=False,
        index=True
    )  # applied/shortlisted/selected/rejected
    remarks = db.Column(db.String(255), nullable=True)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    student = db.relationship("StudentProfile", back_populates="applications")
    drive = db.relationship("Drive", back_populates="applications")

    __table_args__ = (
        db.UniqueConstraint("student_id", "drive_id", name="uq_student_drive_application"),
    )

    def __repr__(self) -> str:
        return f"<Application {self.id} Student={self.student_id} Drive={self.drive_id}>"