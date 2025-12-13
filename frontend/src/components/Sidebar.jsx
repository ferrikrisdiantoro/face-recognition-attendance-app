import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
    LayoutDashboard,
    Users,
    GraduationCap,
    BookOpen,
    School,
    Camera,
    UserPlus,
    LogOut,
    X,
    Menu
} from 'lucide-react';
import useAuthStore from '../store/authStore';

const Sidebar = ({ isOpen, toggleSidebar }) => {
    const user = useAuthStore((state) => state.user);
    const logout = useAuthStore((state) => state.logout);
    const location = useLocation();

    const handleLogout = () => {
        if (window.confirm('Apakah anda yakin ingin logout?')) {
            logout();
        }
    };

    const NavItem = ({ to, icon: Icon, label }) => {
        const isActive = location.pathname.startsWith(to); // Simple check, might need exact match for dashboard
        return (
            <NavLink
                to={to}
                className={({ isActive }) =>
                    `flex items-center px-4 py-3 mb-1 rounded-lg transition-colors duration-200 ${isActive
                        ? 'bg-primary-50 text-primary-700 font-medium'
                        : 'text-surface-600 hover:bg-surface-50 hover:text-surface-900'
                    }`
                }
            >
                <Icon className={`w-5 h-5 mr-3 ${isActive ? 'text-primary-600' : 'text-surface-400'}`} />
                <span className="text-sm">{label}</span>
            </NavLink>
        );
    };

    const AdminLinks = () => (
        <>
            <div className="px-4 mb-2 mt-4 text-xs font-semibold text-surface-400 uppercase tracking-wider">
                Main
            </div>
            <NavItem to="/admin-dashboard" icon={LayoutDashboard} label="Dashboard" />

            <div className="px-4 mb-2 mt-4 text-xs font-semibold text-surface-400 uppercase tracking-wider">
                Manajemen
            </div>
            <NavItem to="/admin/semua-dosen" icon={Users} label="Data Dosen" />
            <NavItem to="/admin/semua-mahasiswa" icon={GraduationCap} label="Data Mahasiswa" />
            <NavItem to="/admin/semua-kelas" icon={School} label="Data Kelas" />
            <NavItem to="/admin/semua-matakuliah" icon={BookOpen} label="Mata Kuliah" />

            <div className="px-4 mb-2 mt-4 text-xs font-semibold text-surface-400 uppercase tracking-wider">
                System
            </div>
            <NavItem to="/admin/face-scan" icon={Camera} label="Face Registration" />
        </>
    );

    const LecturerLinks = () => (
        <>
            <div className="px-4 mb-2 mt-4 text-xs font-semibold text-surface-400 uppercase tracking-wider">
                Main
            </div>
            <NavItem to="/lecturer-dashboard" icon={LayoutDashboard} label="Dashboard" />

            <div className="px-4 mb-2 mt-4 text-xs font-semibold text-surface-400 uppercase tracking-wider">
                Akademik
            </div>
            {/* Add more lecturer links here if available */}
        </>
    );

    return (
        <>
            {/* Mobile Overlay */}
            {isOpen && (
                <div
                    className="fixed inset-0 bg-black/50 z-40 lg:hidden"
                    onClick={toggleSidebar}
                />
            )}

            {/* Sidebar Container */}
            <aside
                className={`fixed inset-y-0 left-0 z-50 w-64 bg-white border-r border-surface-200 transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:static lg:inset-0 ${isOpen ? 'translate-x-0' : '-translate-x-full'
                    } flex flex-col h-screen lg:h-auto`}
            >
                {/* Header */}
                <div className="h-16 flex-none flex items-center justify-between px-6 border-b border-surface-100">
                    <div className="flex items-center space-x-2">
                        <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                            <Camera className="w-5 h-5 text-white" />
                        </div>
                        <span className="text-lg font-bold text-surface-900">Presensi AI</span>
                    </div>
                    <button
                        onClick={toggleSidebar}
                        className="lg:hidden p-1 rounded-md hover:bg-surface-100 text-surface-500"
                    >
                        <X className="w-5 h-5" />
                    </button>
                </div>

                {/* User Profile Summary */}
                <div className="p-4 mx-4 mt-4 bg-surface-50 rounded-xl border border-surface-100 flex-none">
                    <div className="flex items-center space-x-3">
                        <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 font-bold">
                            {user?.nama ? user.nama.charAt(0).toUpperCase() : 'U'}
                        </div>
                        <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium text-surface-900 truncate">
                                {user?.nama || 'User'}
                            </p>
                            <p className="text-xs text-surface-500 capitalize">
                                {user?.role || 'Guest'}
                            </p>
                        </div>
                    </div>
                </div>

                {/* Navigation */}
                <div className="px-2 py-4 overflow-y-auto flex-1">
                    {user?.role === 'admin' && <AdminLinks />}
                    {user?.role === 'dosen' && <LecturerLinks />}
                </div>

                {/* Footer / Logout */}
                <div className="w-full p-4 border-t border-surface-100 bg-white flex-none">
                    <button
                        onClick={handleLogout}
                        className="flex items-center w-full px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                    >
                        <LogOut className="w-5 h-5 mr-3" />
                        Sign Out
                    </button>
                </div>
            </aside>
        </>
    );
};

export default Sidebar;
