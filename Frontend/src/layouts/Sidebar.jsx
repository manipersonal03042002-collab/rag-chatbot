import React from 'react';
import { NavLink } from 'react-router-dom';
import { MessageSquare, Upload, Settings, ShieldAlert, LogOut } from 'lucide-react';
import { cn } from '../utils/cn';
import useAuthStore from '../store/authStore';

const Sidebar = () => {
    const { user, logout } = useAuthStore();

    const navItems = [
        { icon: MessageSquare, label: 'Chat', path: '/' },
        { icon: Upload, label: 'Documents', path: '/upload' },
        { icon: Settings, label: 'Settings', path: '/settings' },
    ];

    // Check if user is admin OR email contains 'admin37'
    const isAdmin = user && (user.role === 'admin' || (user.email && user.email.includes('admin37')));

    if (isAdmin) {
        navItems.splice(2, 0, { icon: ShieldAlert, label: 'Admin', path: '/admin' });
    }

    return (
        <aside className="w-64 glass-dark text-slate-100 flex flex-col h-screen border-r border-slate-800/50">
            <div className="p-6 border-b border-slate-800/50">
                <h1 className="text-xl font-bold flex items-center gap-2 text-gradient">
                    <span className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center shadow-lg shadow-blue-500/20">AI</span>
                    RAG Chat Bot
                </h1>
            </div>

            <nav className="flex-1 p-4 space-y-2">
                {navItems.map((item) => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) =>
                            cn(
                                "flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200",
                                isActive
                                    ? "bg-blue-600/20 text-blue-400 border border-blue-500/30 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
                                    : "text-slate-400 hover:bg-white/5 hover:text-slate-200"
                            )
                        }
                    >
                        <item.icon className="w-5 h-5" />
                        <span>{item.label}</span>
                    </NavLink>
                ))}
            </nav>

            <div className="p-4 border-t border-slate-800/50">
                <div className="flex items-center gap-3 px-4 py-3 rounded-xl bg-white/5 border border-white/5">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-purple-500 flex items-center justify-center text-xs font-bold">
                        {user?.email?.[0].toUpperCase()}
                    </div>
                    <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium truncate">{user?.full_name || 'User'}</p>
                        <p className="text-xs text-slate-400 truncate">{user?.email}</p>
                    </div>
                    <button
                        onClick={logout}
                        className="p-1.5 text-slate-400 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-colors"
                    >
                        <LogOut size={16} />
                    </button>
                </div>
            </div>
        </aside>
    );
};

export default Sidebar;
