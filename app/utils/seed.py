from app.extensions import db
from app.models import User


def seed_admin() -> None:
    existing_admin = User.query.filter_by(role="admin").first()
    if existing_admin:
        return

    admin = User(
        username="admin",
        email="admin@placementportal.local",
        role="admin",
        is_active_user=True,
        is_blacklisted=False,
    )
    admin.set_password("admin123")

    db.session.add(admin)
    db.session.commit()