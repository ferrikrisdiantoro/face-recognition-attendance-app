from app import create_app, db
from app.models.user_models import Admin, Dosen, Mahasiswa
from app.models.class_models import Kelas, MahasiswaKelas, KelasMataKuliah
from app.models.subject_models import MataKuliah
from app.models.attendance_models import Presensi
from werkzeug.security import generate_password_hash
from datetime import date, datetime, timedelta
import random

app = create_app()

def truncate_tables():
    meta = db.metadata
    for table in reversed(meta.sorted_tables):
        print(f"Clearing table {table.name}...")
        db.session.execute(table.delete())
    db.session.commit()

with app.app_context():
    print("Starting Portfolio Seeding...")
    truncate_tables() # Start fresh

    # 1. Admin & Lecturers
    print("Creating Admin & Lecturers...")
    admin = Admin(
        username="admin", 
        email="admin@gmail.com", 
        password=generate_password_hash("adminpassword123", method='pbkdf2:sha256')
    )
    db.session.add(admin)

    lecturers = [
        {"nidn": "1234567890", "nama": "Dr. Budi Santoso", "email": "dosen@gmail.com", "hp": "081234567890"},
        {"nidn": "9876543210", "nama": "Dr. Siti Aminah", "email": "siti@gmail.com", "hp": "081987654321"},
        {"nidn": "1122334455", "nama": "Prof. John Doe", "email": "john@gmail.com", "hp": "081122334455"},
    ]
    
    db_lecturers = []
    for l in lecturers:
        dosen = Dosen(
            nidn=l["nidn"],
            nama=l["nama"],
            email=l["email"],
            password=generate_password_hash("dosenpassword123", method='pbkdf2:sha256'),
            no_hp=l["hp"]
        )
        db.session.add(dosen)
        db_lecturers.append(dosen)
    db.session.commit()

    # 2. Classes
    print("Creating Classes...")
    classes_data = [
        {"name": "TI-4A", "sem": 4, "year": "2024/2025"},
        {"name": "TI-4B", "sem": 4, "year": "2024/2025"},
        {"name": "SI-2A", "sem": 2, "year": "2024/2025"},
    ]
    db_classes = []
    for c in classes_data:
        new_class = Kelas(nama_kelas=c["name"], semester=c["sem"], tahun_ajaran=c["year"])
        db.session.add(new_class)
        db_classes.append(new_class)
    db.session.commit()

    # 3. Students
    print("Creating Students...")
    students_data = [
        {"npm": "2024001", "nama": "Ahmad Rizki", "email": "ahmad@student.com", "hp": "081001", "sem": 4, "year": "2024/2025"},
        {"npm": "2024002", "nama": "Dewi Sartika", "email": "dewi@student.com", "hp": "081002", "sem": 4, "year": "2024/2025"},
        {"npm": "2024003", "nama": "Budi Hartono", "email": "budi@student.com", "hp": "081003", "sem": 4, "year": "2024/2025"},
        {"npm": "2024004", "nama": "Citra Kirana", "email": "citra@student.com", "hp": "081004", "sem": 4, "year": "2024/2025"},
        {"npm": "2024005", "nama": "Eko Prasetyo", "email": "eko@student.com", "hp": "081005", "sem": 2, "year": "2024/2025"},
        {"npm": "2024006", "nama": "Fajar Nugraha", "email": "fajar@student.com", "hp": "081006", "sem": 2, "year": "2024/2025"},
    ]
    db_students = []
    for s in students_data:
        student = Mahasiswa(
            npm=s["npm"], nama=s["nama"], email=s["email"], no_hp=s["hp"],
            semester=s["sem"], tahun_ajaran=s["year"]
        )
        db.session.add(student)
        db_students.append(student)
    db.session.commit()

    # 4. Subjects
    print("Creating Subjects...")
    # Link subjects to lecturers
    subjects_data = [
        {"code": "IF001", "name": "Computer Vision", "sks": 3, "dosen": db_lecturers[0], "sem": 4},
        {"code": "IF002", "name": "Web Programming", "sks": 4, "dosen": db_lecturers[1], "sem": 4},
        {"code": "SI001", "name": "Database Systems", "sks": 3, "dosen": db_lecturers[2], "sem": 2},
    ]
    db_subjects = []
    for sub in subjects_data:
        subject = MataKuliah(
            kode=sub["code"], nama=sub["name"], sks=sub["sks"], 
            dosen_id=sub["dosen"].id, semester=sub["sem"], tahun_ajaran="2024/2025"
        )
        db.session.add(subject)
        db_subjects.append(subject)
    db.session.commit()

    # 5. Enrollments & Class-Subject Mapping
    print("Mapping Classes & Enrollments...")
    
    # TI-4A gets Computer Vision & Web Prog
    # Students 0, 1, 2 go to TI-4A
    for s in db_students[:3]:
        enrollment = MahasiswaKelas(mahasiswa_id=s.id, kelas_id=db_classes[0].id)
        db.session.add(enrollment)
    
    # TI-4B gets Computer Vision
    # Students 3 goes to TI-4B
    db.session.add(MahasiswaKelas(mahasiswa_id=db_students[3].id, kelas_id=db_classes[1].id))
    
    # SI-2A gets Database Systems
    # Students 4, 5 go to SI-2A
    for s in db_students[4:]:
        db.session.add(MahasiswaKelas(mahasiswa_id=s.id, kelas_id=db_classes[2].id))
        
    # Class-Subject Mappings
    # TI-4A <-> CV
    db.session.add(KelasMataKuliah(mata_kuliah_id=db_subjects[0].id, kelas_id=db_classes[0].id))
    # TI-4A <-> Web
    db.session.add(KelasMataKuliah(mata_kuliah_id=db_subjects[1].id, kelas_id=db_classes[0].id))
    
    # TI-4B <-> CV
    db.session.add(KelasMataKuliah(mata_kuliah_id=db_subjects[0].id, kelas_id=db_classes[1].id))
    
    # SI-2A <-> DB
    db.session.add(KelasMataKuliah(mata_kuliah_id=db_subjects[2].id, kelas_id=db_classes[2].id))
    
    db.session.commit()

    # 6. Attendance Records
    print("Generating Attendance Records...")
    # Generate some records for TI-4A / Computer Vision
    # Meeting 1
    class_target = db_classes[0] # TI-4A
    subject_target = db_subjects[0] # CV
    students_target = db_students[:3] # Ahmad, Dewi, Budi
    
    today = date.today()
    
    for i, week_offset in enumerate([14, 7]): # 2 weeks ago, 1 week ago
        meeting_date = today - timedelta(days=week_offset)
        meeting_num = str(i + 1)
        
        for student in students_target:
            status = "Hadir"
            present = "Present"
            
            # Randomize a bit
            rand = random.random()
            if rand > 0.9:
                status = "Sakit"
                present = "Not Present"
            elif rand > 0.8:
                status = "Alpha"
                present = "Not Present"
                
            record = Presensi(
                mahasiswa_id=student.id,
                kelas_id=class_target.id,
                mata_kuliah_id=subject_target.id,
                tanggal=meeting_date,
                hari="Senin", # Assuming fixed day
                jadwal="08:00 - 10:00",
                pertemuan=meeting_num,
                waktu_presensi=datetime.combine(meeting_date, datetime.min.time()) + timedelta(hours=8, minutes=random.randint(0, 30)) if present == 'Present' else None,
                status_presensi=present,
                status_kehadiran=status
            )
            db.session.add(record)
            
    db.session.commit()
    print("Portfolio Seeding Completed Successfully!")
