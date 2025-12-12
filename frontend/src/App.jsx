import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import useAuthStore from './store/authStore';

// Layouts
import DashboardLayout from './components/DashboardLayout';

// Auth
import LoginPage from './pages/auth/LoginPage';

// DOSEN
import LecturerDashboard from './pages/dosen/DosenDashboard';
import AddPertemuan from './pages/dosen/AddPertemuan';
import PresensiMataKuliah from './pages/dosen/PresensiMataKuliah';

// ADMIN
import AdminDashboard from './pages/admin/AdminDashboard';
import AddDosen from './pages/admin/AddDosen';
import AllDosen from './pages/admin/AllDosen';
import EditDosen from './pages/admin/EditDosen';
import AddMahasiswa from './pages/admin/AddMahasiswa';
import AllMahasiswa from './pages/admin/AllMahasiswa';
import EditMahasiswa from './pages/admin/EditMahasiswa';
import FaceScan from './pages/admin/FaceScan';
import AllKelas from './pages/admin/AllKelas';
import AddKelas from './pages/admin/AddKelas';
import EditKelas from './pages/admin/EditKelas';
import AddMahasiswaKeKelas from './pages/admin/AddMahasiswaKeKelas';
import AllMahasiswaKelas from './pages/admin/AllMahasiswaKelas';
import AllMatakuliah from './pages/admin/AllMataKuliah';
import AddMatakuliah from './pages/admin/AddMatakuliah';
import EditMatakuliah from './pages/admin/EditMataKuliah';
import AddKelasKeMataKuliah from './pages/admin/AddKelasKeMataKuliah';
import FotoScan from './pages/admin/FotoScan';

// Protected Route Wrapper
const ProtectedRoute = ({ children }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return children;
};

// Guest Route Wrapper
const GuestRoute = ({ children }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  if (isAuthenticated) return <Navigate to="/lecturer-dashboard" replace />; // Simplified redirect
  return children;
};

function App() {
  return (
    <Routes>
      {/* Public / Guest Routes */}
      <Route
        path="/login"
        element={
          <GuestRoute>
            <LoginPage />
          </GuestRoute>
        }
      />

      {/* Protected Routes (Wrapped in DashboardLayout) */}
      <Route element={<ProtectedRoute><DashboardLayout /></ProtectedRoute>}>

        {/* Rute DOSEN */}
        <Route path="/lecturer-dashboard" element={<LecturerDashboard />} />
        <Route path="/dosen/tambah-pertemuan" element={<AddPertemuan />} />
        <Route path="/dosen/presensi/:subjectCode/:pertemuan/:kelasId" element={<PresensiMataKuliah />} />

        {/* Rute ADMIN */}
        <Route path="/admin-dashboard" element={<AdminDashboard />} />

        {/* Rute ADMIN DOSEN */}
        <Route path="/admin/semua-dosen" element={<AllDosen />} />
        <Route path="/admin/edit-dosen/:id" element={<EditDosen />} />
        <Route path="/admin/tambah-dosen" element={<AddDosen />} />

        {/* Rute ADMIN MAHASISWA */}
        <Route path="/admin/semua-mahasiswa" element={<AllMahasiswa />} />
        <Route path="/admin/tambah-mahasiswa" element={<AddMahasiswa />} />
        <Route path="/admin/edit-mahasiswa/:id" element={<EditMahasiswa />} />
        <Route path="/admin/face-scan/:mahasiswaId" element={<FaceScan />} />
        <Route path="/admin/foto-scan/:mahasiswaId" element={<FotoScan />} />
        <Route path="/admin/face-scan" element={<FaceScan />} />

        {/* Rute ADMIN KELAS */}
        <Route path="/admin/semua-kelas" element={<AllKelas />} />
        <Route path="/admin/tambah-kelas" element={<AddKelas />} />
        <Route path="/admin/edit-kelas/:id" element={<EditKelas />} />
        <Route path="/admin/kelas/:classId/mahasiswa" element={<AllMahasiswaKelas />} />
        <Route path="/admin/kelas/:classId/tambah-mahasiswa" element={<AddMahasiswaKeKelas />} />

        {/* Rute ADMIN MATA KULIAH */}
        <Route path="/admin/semua-matakuliah" element={<AllMatakuliah />} />
        <Route path="/admin/tambah-matakuliah" element={<AddMatakuliah />} />
        <Route path="/admin/edit-matakuliah/:id" element={<EditMatakuliah />} />
        <Route path="/admin/matakuliah/:mataKuliahId/tambah-kelas" element={<AddKelasKeMataKuliah />} />

      </Route>

      {/* Redirect root to login */}
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  );
}

export default App;