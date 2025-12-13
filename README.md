# Face Recognition Attendance System 🚀

<div align="center">
  <!-- You can replace this with your own logo -->
  <!-- <img src="./public/logo.png" alt="Logo" width="150" /> -->
  <br />
  <img src="https://readme-typing-svg.herokuapp.com?font=Fira+Code&pause=1000&color=2E9EF7&center=true&vCenter=true&width=520&lines=Smart+Attendance+System;Face+Recognition+Technology;Anti-Spoofing+Security;Real-time+Monitoring" alt="Typing SVG" />
</div>

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Tailwind](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)

</div>

---

## 🚀 About The Project

**Face Recognition Attendance System** is an advanced, automated platform designed to modernize classroom and organizational attendance. It leverages state-of-the-art AI to provide secure, contactless, and instant verification.

At its core is a powerful **Anti-Spoofing Engine** powered by sophisticated texture, motion, and depth analysis algorithms. This ensures that the system cannot be tricked by photos or digital screens, maintaining the highest integrity of attendance records.

Designed for **Universities** and **Corporates**, it transforms manual roll calls into a seamless, digital experience.

## 📸 Screenshots

<div align="center">
  <img src="./screenshoots/1.png" width="30%" alt="Screenshot 1" />
  <img src="./screenshoots/2.png" width="30%" alt="Screenshot 2" />
  <img src="./screenshoots/3.png" width="30%" alt="Screenshot 3" />
  <br/>
  <img src="./screenshoots/4.png" width="30%" alt="Screenshot 4" />
  <img src="./screenshoots/5.png" width="30%" alt="Screenshot 5" />
  <img src="./screenshoots/6.png" width="30%" alt="Screenshot 6" />
  <br/>
  <img src="./screenshoots/7.png" width="30%" alt="Screenshot 7" />
  <img src="./screenshoots/8.png" width="30%" alt="Screenshot 8" />
  <img src="./screenshoots/9.png" width="30%" alt="Screenshot 9" />
</div>

---

## 💡 Key Features

**Smart Attendance** provides a complete ecosystem for administrators and educators:

### 🛡️ For Security & Reliability (Core)
*   **Active Liveness Detection**: Advanced algorithms analyze micro-movements (blinking, breathing) to differentiate real faces from static photos.
*   **Texture & Moire Analysis**: Detects pixel patterns and screen refresh artifacts to prevent digital replay attacks.
*   **High-Speed Recognition**: Powered by **YOLOv11** and **InsightFace** for millisecond-level identification.

### 🎓 For Lecturers (Dosen)
*   **Live Attendance Feed**: Real-time visual feedback of students entering the class with instant status updates.
*   **Class Management**: Easily schedule classes, manage enrolled students, and view attendance history.
*   **Automated Reports**: Generate and export attendance data for rigorous academic tracking.

### ⚙️ For Administrators
*   **User Management**: Centralized control over lecturer and student profiles.
*   **System Analytics**: Monitor system performance, recognition accuracy, and daily usage stats.
*   **Face Data Management**: Secure enrollment and management of biometric data embeddings.

---

## 🧠 AI Architecture

The intelligence of the system relies on a dual-stage pipeline:

### 1. **Detection & Liveness (The Guard)** 👁️
*   **Model**: **YOLOv11-Face** + Custom CV Algorithms
*   **Function**: Detects faces and verifies "liveness" before processing.
*   **Process**: Analyzes texture (LBP), motion, and color distribution. If a spoof attempt is detected (e.g., holding up a phone photo), the pipeline halts immediately.

### 2. **Recognition (The identifier)** 🆔
*   **Model**: **InsightFace (ArcFace)**
*   **Function**: Extracts 512-D vector embeddings from verified real faces.
*   **Process**: Compares the live embedding against the vector database (Chroma/FAISS style logic) using Cosine Similarity to find the best match with high confidence.

---

## 🛠️ Tech Stack

### 💻 Frontend
*   **Framework**: **React** (v18)
*   **Styling**: **Tailwind CSS** (Custom Premium Theme)
*   **Build Tool**: **Vite**

### 🔌 Backend & AI
*   **API**: **Flask** (Python)
*   **CV Library**: **OpenCV**, **NumPy**
*   **ML Core**: **PyTorch**, **InsightFace**, **Ultralytics YOLO**
*   **Database**: **SQLAlchemy** (SQLite/PostgreSQL)

---

## ⚙️ Installation & Setup

### Prerequisites
*   Docker & Docker Compose
*   *Or for manual:* Python 3.10+, Node.js 18+

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-repo/face-recognition-app.git
cd face-recognition-app
```

### 2️⃣ Run with Docker (Recommended)
```bash
docker-compose up --build
```
The app will be available at:
- **Frontend**: `http://localhost:3000`
- **Backend**: `http://localhost:5000`

### 3️⃣ Manual Setup (Dev)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python run.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## 📂 Project Structure

A clean, clear structure for scalable development.

```text
root/
├── .github/                # CI/CD Workflows
├── backend/                # Flask API & ML Services
│   ├── app/
│   │   ├── services/       # Core Logic (Face, Anti-spoofing)
│   │   ├── routes/         # API Endpoints
│   │   └── models/         # Database Models
│   ├── ml_models/          # Weighted Models
│   └── run.py              # Entry Point
├── frontend/               # React Client
│   ├── src/
│   │   ├── components/     # Reusable UI (Sidebar, Cards)
│   │   ├── pages/          # Auth, Dashboard, Attendance
│   │   └── styles/         # Tailwind Setup
│   └── vite.config.js
└── docker-compose.yml      # Orchestration
```

---

<div align="center">

⚡ *Empowering Education with Secure, AI-Driven Identity Verification.*

</div>
