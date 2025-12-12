import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import { Menu, Search, Bell } from 'lucide-react';
import useAuthStore from '../store/authStore';

const DashboardLayout = () => {
    const [isSidebarOpen, setSidebarOpen] = useState(false);
    const user = useAuthStore((state) => state.user);

    const toggleSidebar = () => {
        setSidebarOpen(!isSidebarOpen);
    };

    return (
        <div className="min-h-screen bg-surface-50 flex">
            {/* Sidebar */}
            <Sidebar isOpen={isSidebarOpen} toggleSidebar={toggleSidebar} />

            {/* Main Content */}
            <div className="flex-1 flex flex-col min-h-screen transition-all duration-300">

                {/* Top Navbar */}
                <header className="h-16 bg-white border-b border-surface-200 sticky top-0 z-30 px-4 sm:px-6 lg:px-8">
                    <div className="h-full flex items-center justify-between">
                        <div className="flex items-center">
                            <button
                                onClick={toggleSidebar}
                                className="p-2 rounded-lg text-surface-500 hover:bg-surface-100 lg:hidden focus:outline-none focus:ring-2 focus:ring-primary-500"
                            >
                                <Menu className="w-6 h-6" />
                            </button>

                            <div className="hidden md:flex ml-4 text-surface-400 items-center text-sm font-medium">
                                {/* Breadcrumbs or Page Title could go here */}
                                Welcome back, <span className="text-surface-900 ml-1">{user?.nama}</span>
                            </div>
                        </div>

                        <div className="flex items-center space-x-4">
                            {/* Search (Optional) */}
                            <div className="hidden sm:block relative">
                                <input
                                    type="text"
                                    placeholder="Search..."
                                    className="w-64 pl-10 pr-4 py-1.5 text-sm bg-surface-50 border border-surface-200 rounded-lg focus:outline-none focus:ring-1 focus:ring-primary-500 focus:border-primary-500 transition-shadow"
                                />
                                <Search className="w-4 h-4 text-surface-400 absolute left-3 top-2" />
                            </div>

                            {/* Notifications */}
                            <button className="p-2 relative rounded-lg text-surface-500 hover:bg-surface-100 transition-colors">
                                <Bell className="w-5 h-5" />
                                <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full border-2 border-white"></span>
                            </button>

                            {/* Profile Dropdown Trigger (Simplified for now) */}
                            <div className="h-8 w-8 rounded-full bg-primary-100 border border-primary-200 flex items-center justify-center text-primary-700 font-bold text-sm">
                                {user?.nama ? user.nama.charAt(0).toUpperCase() : 'U'}
                            </div>
                        </div>
                    </div>
                </header>

                {/* Page Content */}
                <main className="flex-1 overflow-x-hidden overflow-y-auto bg-surface-50 p-4 sm:p-6 lg:p-8">
                    <div className="max-w-7xl mx-auto animate-fade-in">
                        <Outlet />
                    </div>
                </main>
            </div>
        </div>
    );
};

export default DashboardLayout;
