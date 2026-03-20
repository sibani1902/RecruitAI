import React, { useEffect, useState } from 'react';
import { Routes, Route, Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Phone, FileText, Search, UserPlus, RotateCcw, Download } from 'lucide-react';
import { format } from 'date-fns';
import CallTranscript from './CallTranscript';

export default function CandidateRouter() {
    return (
        <Routes>
            <Route index element={<CandidateList />} />
            <Route path=":id" element={<CallTranscript />} />
        </Routes>
    );
}

function CandidateList() {
    const [candidates, setCandidates] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const navigate = useNavigate();
    const [showAddModal, setShowAddModal] = useState(false);
    const [newCandidate, setNewCandidate] = useState({ name: '', phone: '' });

    useEffect(() => {
        fetchCandidates();
    }, []);

    const fetchCandidates = () => {
        axios.get('http://localhost:8000/api/candidates')
            .then(res => {
                setCandidates(res.data);
                setLoading(false);
            })
            .catch(err => {
                console.error("Failed to fetch candidates", err);
                setLoading(false);
            });
    };
    const handleInitiateCall = (candidateId, phone) => {
        axios.post(`http://localhost:8000/call/initiate/${candidateId}?phone_number=${encodeURIComponent(phone)}`)
            .then((res) => {
                if (res.data.error) {
                    alert(`Twilio Error: ${res.data.error}`);
                } else {
                    fetchCandidates(); // Refresh list to see 'in-progress' status
                }
            })
            .catch(err => {
                console.error(err);
                alert("Failed to connect to backend to initiate call.");
            });
    };

    const handleDownloadReport = (candidateId, format = 'pdf') => {
        window.open(`http://localhost:8000/api/candidates/${candidateId}/report/download?format=${format}`);
    };

    const handleResetStatus = (candidateId) => {
        if (!window.confirm("Are you sure you want to reset this candidate's call status? This will clear their progress.")) return;

        axios.put(`http://localhost:8000/api/candidates/${candidateId}`, {
            call_status: 'pending',
            conversation_state: 'GREETING',
            tech_questions_asked: 0,
            tech_questions_correct: 0,
            screening_result: 'pending'
        })
            .then(() => {
                fetchCandidates();
            })
            .catch(err => {
                console.error(err);
                alert("Failed to reset status.");
            });
    };

    const handleAddCandidate = (e) => {
        e.preventDefault();
        axios.post('http://localhost:8000/api/candidates', newCandidate)
            .then(() => {
                setShowAddModal(false);
                setNewCandidate({ name: '', phone: '' });
                fetchCandidates();
            })
            .catch(err => {
                console.error("Failed to add candidate", err);
                alert("Failed to add candidate. Make sure the backend is running.");
            });
    };

    const filteredCandidates = candidates.filter(c =>
        c.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        c.phone.includes(searchTerm)
    );

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center flex-wrap gap-4">
                <h2 className="text-2xl font-bold text-gray-900">Candidates</h2>

                <div className="flex space-x-3 w-full md:w-auto">
                    <div className="relative flex-1 md:w-64">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-4 w-4" />
                        <input
                            type="text"
                            placeholder="Search candidates..."
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                            className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                        />
                    </div>
                    <button
                        onClick={() => setShowAddModal(true)}
                        className="flex items-center space-x-2 bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-xl text-sm font-medium transition-colors"
                    >
                        <UserPlus className="h-4 w-4" />
                        <span>Add</span>
                    </button>
                </div>
            </div>

            {/* Add Candidate Modal */}
            {showAddModal && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-2xl p-6 w-full max-w-md">
                        <h3 className="text-lg font-bold text-gray-900 mb-4">Add New Candidate</h3>
                        <form onSubmit={handleAddCandidate} className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
                                <input
                                    type="text"
                                    required
                                    value={newCandidate.name}
                                    onChange={(e) => setNewCandidate({ ...newCandidate, name: e.target.value })}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-1">Phone Number</label>
                                <input
                                    type="text"
                                    required
                                    placeholder="+1234567890"
                                    value={newCandidate.phone}
                                    onChange={(e) => setNewCandidate({ ...newCandidate, phone: e.target.value })}
                                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                                />
                                <p className="text-xs text-gray-500 mt-1">Include country code (e.g., +1)</p>
                            </div>
                            <div className="flex justify-end space-x-3 mt-6">
                                <button
                                    type="button"
                                    onClick={() => setShowAddModal(false)}
                                    className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
                                >
                                    Cancel
                                </button>
                                <button
                                    type="submit"
                                    className="px-4 py-2 text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 rounded-lg transition-colors"
                                >
                                    Save Candidate
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}


            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50/50">
                            <tr>
                                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Candidate</th>
                                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Status</th>
                                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Domain</th>
                                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Duration</th>
                                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Recent Call</th>
                                <th className="px-6 py-4 text-right text-xs font-semibold text-gray-500 uppercase tracking-wider">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-100">
                            {loading ? (
                                <tr>
                                    <td colSpan="5" className="px-6 py-8 text-center text-sm text-gray-400">Loading initial candidate data...</td>
                                </tr>
                            ) : filteredCandidates.map((candidate) => (
                                <tr key={candidate._id} className="hover:bg-gray-50/50 transition-colors">
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <div className="text-sm font-medium text-gray-900">{candidate.name}</div>
                                        <div className="text-sm text-gray-500">{candidate.phone}</div>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <StatusBadge status={candidate.call_status} />
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <div className="text-sm text-gray-900 capitalize">{candidate.last_domain || 'N/A'}</div>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                        {candidate.call_duration_seconds ? `${candidate.call_duration_seconds}s` : '--'}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                        {candidate.last_call_timestamp ? format(new Date(candidate.last_call_timestamp), 'dd MMM yyyy') : 'N/A'}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium space-x-3">
                                        <button
                                            onClick={() => handleInitiateCall(candidate._id, candidate.phone)}
                                            className="inline-flex items-center text-primary-600 hover:text-primary-900 bg-primary-50 px-3 py-1.5 rounded-lg transition-colors"
                                            disabled={candidate.call_status === 'in-progress' || candidate.call_status === 'completed'}
                                        >
                                            <Phone className="h-4 w-4 mr-1.5" /> Call
                                        </button>
                                        <button
                                            onClick={() => handleResetStatus(candidate._id)}
                                            className="inline-flex items-center text-yellow-600 hover:text-yellow-900 bg-yellow-50 px-3 py-1.5 rounded-lg transition-colors"
                                            title="Reset status"
                                        >
                                            <RotateCcw className="h-4 w-4" />
                                        </button>
                                        <button
                                            onClick={() => handleDownloadReport(candidate._id)}
                                            className="inline-flex items-center text-green-600 hover:text-green-900 bg-green-50 px-3 py-1.5 rounded-lg transition-colors"
                                            title="Download PDF Report"
                                            disabled={candidate.call_status !== 'completed'}
                                        >
                                            <Download className="h-4 w-4" />
                                        </button>
                                        <button
                                            onClick={() => navigate(`/candidates/${candidate._id}`)}
                                            className="inline-flex items-center text-gray-600 hover:text-gray-900 bg-gray-100 hover:bg-gray-200 px-3 py-1.5 rounded-lg transition-colors"
                                        >
                                            <FileText className="h-4 w-4 mr-1.5" /> Details
                                        </button>
                                    </td>
                                </tr>
                            ))}
                            {!loading && filteredCandidates.length === 0 && (
                                <tr>
                                    <td colSpan="5" className="px-6 py-8 text-center text-sm text-gray-500">No candidates found</td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}

function StatusBadge({ status }) {
    const styles = {
        pending: 'bg-yellow-100 text-yellow-800 border bg-yellow-50 border-yellow-200',
        'in-progress': 'bg-blue-100 text-blue-800 border bg-blue-50 border-blue-200 block animate-pulse',
        completed: 'bg-green-100 text-green-800 border bg-green-50 border-green-200',
        failed: 'bg-red-100 text-red-800 border bg-red-50 border-red-200'
    };

    return (
        <span className={`px-2.5 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${styles[status] || styles.pending}`}>
            {status.replace('-', ' ').toUpperCase()}
        </span>
    );
}

function ResultBadge({ result }) {
    const styles = {
        pending: 'text-gray-500',
        passed: 'text-green-600 font-medium',
        failed: 'text-red-600 font-medium'
    };

    return (
        <span className={`text-sm ${styles[result] || styles.pending}`}>
            {result ? result.charAt(0).toUpperCase() + result.slice(1) : 'Pending'}
        </span>
    );
}
