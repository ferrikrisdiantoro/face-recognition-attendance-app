from app import create_app, db
from app.models.user_models import Admin, Dosen

app = create_app()

with app.app_context():
    print("Seeding database...")

    # Create Admin
    admin_email = "admin@gmail.com"
    if not Admin.query.filter_by(email=admin_email).first():
        admin = Admin(
            username="admin",
            email=admin_email,
            password="adminpassword123" # In a real app, hash this! 
        )
        db.session.add(admin)
        print(f"Admin created: {admin_email} / adminpassword123")
    else:
        print(f"Admin {admin_email} already exists.")

    # Create Lecturer
    dosen_email = "dosen@gmail.com"
    if not Dosen.query.filter_by(email=dosen_email).first():
        dosen = Dosen(
            nidn="1234567890",
            nama="Dr. Lecturer",
            email=dosen_email,
            password="dosenpassword123", # In a real app, hash this!
            no_hp="08123456789"
        )
        db.session.add(dosen)
        print(f"Lecturer created: {dosen_email} / dosenpassword123")
    else:
        print(f"Lecturer {dosen_email} already exists.")

    db.session.commit()
    print("Seeding completed.")
