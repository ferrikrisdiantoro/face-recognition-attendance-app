from app import create_app, db
from app.models.user_models import Admin, Dosen
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("Reseeding database with hashed passwords...")

    # Define users
    users = [
        {
            "role": "admin",
            "model": Admin,
            "data": {
                "username": "admin",
                "email": "admin@gmail.com",
                "password": "adminpassword123"
            }
        },
        {
            "role": "dosen",
            "model": Dosen,
            "data": {
                "nidn": "1234567890",
                "nama": "Dr. Lecturer",
                "email": "dosen@gmail.com",
                "password": "dosenpassword123",
                "no_hp": "08123456789"
            }
        }
    ]

    for user in users:
        model = user["model"]
        data = user["data"]
        plain_password = data["password"]
        email = data["email"]

        # Check if user exists
        existing_user = model.query.filter_by(email=email).first()
        
        if existing_user:
            print(f"Deleting existing {user['role']}: {email}")
            db.session.delete(existing_user)
            db.session.commit() # Commit delete first
        
        # Create new user with hashed password
        hashed_pw = generate_password_hash(plain_password, method='pbkdf2:sha256')
        data["password"] = hashed_pw
        
        new_user = model(**data)
        db.session.add(new_user)
        print(f"Created new {user['role']}: {email} with HASHED password.")

    db.session.commit()
    print("Reseeding completed successfuly.")
