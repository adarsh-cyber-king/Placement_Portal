from datetime import datetime
from app.extensions import db


class Drive(db.Model):
    __tablename__ = "drives"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("company_profiles.id"), nullable=False, index=True)

    drive_name = db.Column(db.String(150), nullable=False, index=True)
    job_title = db.Column(db.String(150), nullable=False, index=True)
    job_description = db.Column(db.Text, nullable=False)
    eligibility_criteria = db.Column(db.Text, nullable=True)
    salary_package = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(100), nullable=True)

    application_deadline = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(
        db.String(20),
        default="pending",
        nullable=False,
        index=True
    )  # pending/approved/rejected/closed

    is_active = db.Column(db.Boolean, default=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    company = db.relationship("CompanyProfile", back_populates="drives")
    applications = db.relationship(
        "Application",
        back_populates="drive",
        cascade="all, delete-orphan",
        lazy=True
    )

    def is_open_for_application(self) -> bool:
        return self.status == "approved" and self.is_active

    def __repr__(self) -> str:
        return f"<Drive {self.id} {self.drive_name}>"