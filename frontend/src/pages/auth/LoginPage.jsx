import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import useAuthStore from '../../store/authStore';
import api from "../../api";
import { Lock, Mail, Loader2, User, Shield, CheckCircle2 } from 'lucide-react';

const LoginPage = () => {
  const [credentials, setCredentials] = useState({
    email: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const navigate = useNavigate();
  const login = useAuthStore((state) => state.login);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setCredentials(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await api.post('/auth/login', credentials);
      const { token, user } = response.data;

      login(token, user);

      setTimeout(() => {
        if (user.role === 'admin') {
          navigate('/admin-dashboard', { replace: true });
        } else if (user.role === 'dosen') {
          navigate('/lecturer-dashboard', { replace: true });
        } else {
          navigate('/', { replace: true });
        }
      }, 100);

    } catch (err) {
      console.error('Login error:', err);
      if (err.response?.data?.message) {
        setError(err.response.data.message);
      } else if (err.message === 'Network Error') {
        setError('Tidak dapat terhubung ke server. Pastikan server berjalan.');
      } else {
        setError('Terjadi kesalahan saat login');
      }
    } finally {
      setLoading(false);
    }
  };

  const fillCredentials = (role) => {
    if (role === 'admin') {
      setCredentials({ email: 'admin@gmail.com', password: 'admin123' });
    } else {
      setCredentials({ email: 'ahmad@gmail.com', password: 'password123' });
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-surface-50 to-surface-200 p-4 relative overflow-hidden">
      {/* Background Decoration */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden z-0">
        <div className="absolute top-[-10%] left-[-10%] w-96 h-96 bg-primary-200/30 rounded-full blur-3xl"></div>
        <div className="absolute bottom-[-10%] right-[-10%] w-96 h-96 bg-primary-300/20 rounded-full blur-3xl"></div>
      </div>

      <div className="card max-w-md w-full relative z-10 animate-fade-in border-t-4 border-t-primary-500">
        <div className="text-center mb-8">
          <div className="mx-auto h-16 w-16 bg-primary-50 rounded-2xl flex items-center justify-center mb-4 shadow-inner ring-1 ring-primary-100">
            <Shield className="h-8 w-8 text-primary-600" />
          </div>
          <h2 className="text-2xl font-bold text-surface-900 tracking-tight">
            Smart Attendance AI
          </h2>
          <p className="mt-2 text-sm text-surface-500">
            Absensi Wajah Cerdas & Anti-Spoofing
          </p>
        </div>

        <form className="space-y-6" onSubmit={handleSubmit}>
          <div className="space-y-4">
            <div>
              <label htmlFor="email" className="block text-sm font-medium text-surface-700 mb-1">
                Email Address
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Mail className="h-5 w-5 text-surface-400" />
                </div>
                <input
                  id="email"
                  name="email"
                  type="email"
                  required
                  value={credentials.email}
                  onChange={handleChange}
                  className="input-field pl-10"
                  placeholder="nama@email.com"
                />
              </div>
            </div>

            <div>
              <label htmlFor="password" className="block text-sm font-medium text-surface-700 mb-1">
                Password
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Lock className="h-5 w-5 text-surface-400" />
                </div>
                <input
                  id="password"
                  name="password"
                  type="password"
                  required
                  value={credentials.password}
                  onChange={handleChange}
                  className="input-field pl-10"
                  placeholder="••••••••"
                />
              </div>
            </div>
          </div>

          {error && (
            <div className="p-3 rounded-lg bg-red-50 border border-red-100 flex items-start space-x-2 animate-slide-up">
              <div className="flex-shrink-0 mt-0.5">
                <svg className="h-4 w-4 text-red-500" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                </svg>
              </div>
              <p className="text-sm text-red-600 font-medium">{error}</p>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full flex justify-center items-center py-2.5"
          >
            {loading ? (
              <>
                <Loader2 className="animate-spin -ml-1 mr-2 h-5 w-5" />
                Memproses...
              </>
            ) : (
              'Sign In'
            )}
          </button>

          {/* Demo Credentials */}
          <div className="mt-6 pt-6 border-t border-surface-100">
            <p className="text-xs text-center text-surface-400 mb-3 uppercase tracking-wider font-semibold">
              Demo Access
            </p>
            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => fillCredentials('admin')}
                className="btn-secondary text-xs flex items-center justify-center py-2"
              >
                <Shield className="h-3 w-3 mr-1.5" />
                Admin
              </button>
              <button
                type="button"
                onClick={() => fillCredentials('dosen')}
                className="btn-secondary text-xs flex items-center justify-center py-2"
              >
                <User className="h-3 w-3 mr-1.5" />
                Lecturer
              </button>
            </div>
          </div>
        </form>
      </div>

      <div className="absolute bottom-6 text-center w-full z-10">
        <p className="text-xs text-surface-400">
          Powered by YOLOv11 & InsightFace
        </p>
      </div>
    </div>
  );
};

export default LoginPage;