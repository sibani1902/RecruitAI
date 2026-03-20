import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Users, PhoneCall, CheckCircle2, Clock } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function Dashboard() {
    const [stats, setStats] = useState({
        total_candidates: 0,
        pass_rate: 0,
        screening_results: { passed: 0, failed: 0, pending: 0 },
        call_status: { completed: 0, pending: 0 }
    });

    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // Fetch analytics data
        axios.get('http://localhost:8000/api/analytics')
            .then(res => {
                setStats(res.data);
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to load analytics", err);
                setLoading(false);
            });
    }, []);

    const chartData = [
        { name: 'Passed', count: stats.screening_results.passed, fill: '#10b981' },
        { name: 'Failed', count: stats.screening_results.failed, fill: '#ef4444' },
        { name: 'Pending', count: stats.screening_results.pending, fill: '#f59e0b' },
    ];

    if (loading) {
        return <div className="flex h-full items-center justify-center text-gray-400">Loading Dashboard...</div>;
    }

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Overview</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard title="Total Candidates" value={stats.total_candidates} icon={<Users className="text-blue-500" />} />
                <StatCard title="Calls Completed" value={stats.call_status.completed} icon={<PhoneCall className="text-indigo-500" />} />
                <StatCard title="Pending Calls" value={stats.call_status.pending} icon={<Clock className="text-orange-500" />} />
                <StatCard title="Pass Rate" value={`${stats.pass_rate}%`} icon={<CheckCircle2 className="text-green-500" />} />
            </div>

            <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                <h3 className="text-lg font-semibold text-gray-800 mb-6">Screening Results</h3>
                <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                            <XAxis dataKey="name" axisLine={false} tickLine={false} />
                            <YAxis axisLine={false} tickLine={false} />
                            <Tooltip cursor={{ fill: 'transparent' }} contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                            <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={60} />
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            </div>
        </div>
    );
}

function StatCard({ title, value, icon }) {
    return (
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex items-center space-x-4">
            <div className="p-3 bg-gray-50 rounded-xl">
                {icon}
            </div>
            <div>
                <p className="text-sm font-medium text-gray-500">{title}</p>
                <p className="text-2xl font-bold text-gray-900">{value}</p>
            </div>
        </div>
    );
}
