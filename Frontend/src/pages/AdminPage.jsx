import React, { useEffect, useState } from 'react';
import { Activity, Users, Database, Server } from 'lucide-react';
import api from '../services/api';

const StatCard = ({ icon: Icon, label, value, trend }) => (
    <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <div className="flex items-center justify-between mb-4">
            <div className="p-3 bg-blue-50 text-blue-600 rounded-lg">
                <Icon size={24} />
            </div>
            <span className={`text-xs font-medium px-2 py-1 rounded-full ${trend >= 0 ? 'bg-green-50 text-green-600' : 'bg-red-50 text-red-600'}`}>
                {trend > 0 ? '+' : ''}{trend}%
            </span>
        </div>
        <h3 className="text-2xl font-bold mb-1">{value}</h3>
        <p className="text-slate-500 text-sm">{label}</p>
    </div>
);

const AdminPage = () => {
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchStats = async () => {
            try {
                const response = await api.get('/admin/stats');
                setStats(response.data);
            } catch (error) {
                console.error("Failed to fetch admin stats", error);
            } finally {
                setLoading(false);
            }
        };
        fetchStats();
    }, []);

    if (loading) return <div>Loading...</div>;

    return (
        <div className="p-8 max-w-6xl mx-auto">
            <h1 className="text-2xl font-bold mb-6">System Dashboard</h1>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <StatCard icon={Activity} label="Total Queries" value="12,450" trend={12} />
                <StatCard icon={Users} label="Active Users" value={stats?.users || 0} trend={5} />
                <StatCard icon={Database} label="Vector Index Size" value={`${stats?.documents || 0} Docs`} trend={8} />
                <StatCard icon={Server} label="System Status" value={stats?.status || "Unknown"} trend={0} />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-white p-6 rounded-xl border border-slate-200">
                    <h3 className="font-semibold mb-4">Recent Activity</h3>
                    <div className="space-y-4">
                        {[1, 2, 3, 4, 5].map((i) => (
                            <div key={i} className="flex items-center gap-3 text-sm">
                                <div className="w-2 h-2 rounded-full bg-green-500" />
                                <span className="text-slate-500">10:4{i} AM</span>
                                <span className="font-medium">User query processed</span>
                                <span className="ml-auto text-slate-400">12ms</span>
                            </div>
                        ))}
                    </div>
                </div>

                <div className="bg-white p-6 rounded-xl border border-slate-200">
                    <h3 className="font-semibold mb-4">System Health</h3>
                    <div className="space-y-4">
                        <div className="flex items-center justify-between">
                            <span className="text-sm font-medium">Vector DB Status</span>
                            <span className="text-xs font-bold text-green-600 bg-green-50 px-2 py-1 rounded-full">OPERATIONAL</span>
                        </div>
                        <div className="flex items-center justify-between">
                            <span className="text-sm font-medium">LLM API Gateway</span>
                            <span className="text-xs font-bold text-green-600 bg-green-50 px-2 py-1 rounded-full">OPERATIONAL</span>
                        </div>
                        <div className="flex items-center justify-between">
                            <span className="text-sm font-medium">Embedding Service</span>
                            <span className="text-xs font-bold text-yellow-600 bg-yellow-50 px-2 py-1 rounded-full">DEGRADED</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AdminPage;
