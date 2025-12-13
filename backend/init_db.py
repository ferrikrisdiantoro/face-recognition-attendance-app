from app import create_app, db

app = create_app()

with app.app_context():
    print("Creating database tables...")
    db.create_all()
    print("Database tables created successfully at " + app.config['SQLALCHEMY_DATABASE_URI'])
