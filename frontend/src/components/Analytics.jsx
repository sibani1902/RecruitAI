import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';

export default function Analytics() {
    const [stats, setStats] = useState(null);

    useEffect(() => {
        axios.get('http://localhost:8000/api/analytics')
            .then(res => setStats(res.data))
            .catch(err => console.error(err));
    }, []);

    if (!stats) return <div className="text-center py-10 text-gray-500">Loading Analytics...</div>;

    const resultsData = [
        { name: 'Passed', value: stats.screening_results.passed },
        { name: 'Failed', value: stats.screening_results.failed },
        { name: 'Pending', value: stats.screening_results.pending },
    ];
    const COLORS = ['#10b981', '#ef4444', '#f59e0b'];

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Analytics Report</h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                    <h3 className="text-lg font-semibold text-gray-800 mb-6">Screening Outcomes</h3>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                                <Pie
                                    data={resultsData}
                                    cx="50%"
                                    cy="50%"
                                    innerRadius={60}
                                    outerRadius={80}
                                    paddingAngle={5}
                                    dataKey="value"
                                >
                                    {resultsData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                    ))}
                                </Pie>
                                <Tooltip />
                                <Legend verticalAlign="bottom" height={36} />
                            </PieChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 flex flex-col justify-center items-center text-center">
                    <h3 className="text-lg font-semibold text-gray-800 mb-2">Overall Pass Rate</h3>
                    <div className="text-6xl font-bold text-primary-600 my-4">{stats.pass_rate}%</div>
                    <p className="text-sm text-gray-500 max-w-xs">
                        Percentage of completed calls that resulted in a candidate passing the AI screening phase.
                    </p>
                </div>
            </div>
        </div>
    );
}
