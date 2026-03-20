import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { LayoutDashboard, Users, BarChart3, Settings } from 'lucide-react';
import Dashboard from './components/Dashboard';
import CandidateList from './components/CandidateList';
import Analytics from './components/Analytics';

function App() {
    const location = useLocation();

    const navigation = [
        { name: 'Dashboard', href: '/', icon: LayoutDashboard },
        { name: 'Candidates', href: '/candidates', icon: Users },
        { name: 'Analytics', href: '/analytics', icon: BarChart3 },
        { name: 'Settings', href: '/settings', icon: Settings },
    ];

    return (
        <div className="min-h-screen bg-gray-50 flex">
            {/* Sidebar */}
            <div className="w-64 bg-white border-r border-gray-200 flex flex-col hidden md:flex">
                <div className="h-16 flex items-center px-6 border-b border-gray-200">
                    <h1 className="text-xl font-bold text-primary-600 tracking-tight">RecruitAI</h1>
                </div>

                <nav className="flex-1 px-4 py-6 space-y-1">
                    {navigation.map((item) => {
                        const isActive = location.pathname === item.href;
                        return (
                            <Link
                                key={item.name}
                                to={item.href}
                                className={`flex items-center px-4 py-3 text-sm font-medium rounded-xl transition-colors ${isActive
                                        ? 'bg-primary-50 text-primary-700'
                                        : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                                    }`}
                            >
                                <item.icon className={`mr-3 h-5 w-5 ${isActive ? 'text-primary-600' : 'text-gray-400'}`} />
                                {item.name}
                            </Link>
                        );
                    })}
                </nav>
            </div>

            {/* Main Content */}
            <div className="flex-1 flex flex-col">
                {/* Mobile Header */}
                <div className="md:hidden h-16 bg-white border-b border-gray-200 flex items-center px-4">
                    <h1 className="text-xl font-bold text-primary-600">RecruitAI</h1>
                </div>

                <main className="flex-1 overflow-y-auto p-4 md:p-8">
                    <Routes>
                        <Route path="/" element={<Dashboard />} />
                        <Route path="/candidates/*" element={<CandidateList />} />
                        <Route path="/analytics" element={<Analytics />} />
                        <Route path="/settings" element={<div className="p-4 bg-white rounded-xl shadow-sm border border-gray-200 text-center text-gray-500">Settings coming soon</div>} />
                    </Routes>
                </main>
            </div>
        </div>
    );
}

export default App;
