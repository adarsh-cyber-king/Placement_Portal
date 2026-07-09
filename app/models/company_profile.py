from datetime import datetime
from app.extensions import db


class CompanyProfile(db.Model):
    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)

    company_name = db.Column(db.String(150), nullable=False, unique=True, index=True)
    hr_name = db.Column(db.String(120), nullable=False)
    hr_email = db.Column(db.String(120), nullable=False, index=True)
    contact_number = db.Column(db.String(20), nullable=False, index=True)
    website = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)

    approval_status = db.Column(
        db.String(20),
        default="pending",
        nullable=False,
        index=True
    )  # pending/approved/rejected

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", back_populates="company_profile")
    drives = db.relationship(
        "Drive",
        back_populates="company",
        cascade="all, delete-orphan",
        lazy=True
    )

    def is_approved(self) -> bool:
        return self.approval_status == "approved"

    def __repr__(self) -> str:
        return f"<CompanyProfile {self.id} {self.company_name}>"