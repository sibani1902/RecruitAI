import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, User, Bot, Clock, Briefcase, Code, Calendar } from 'lucide-react';
import { format } from 'date-fns';

export default function CallTranscript() {
    const { id } = useParams();
    const [candidate, setCandidate] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        axios.get(`http://localhost:8000/api/candidates/${id}`)
            .then(res => {
                setCandidate(res.data);
                setLoading(false);
            })
            .catch(err => {
                console.error(err);
                setLoading(false);
            });
    }, [id]);

    if (loading) return <div className="text-gray-500 text-center py-10">Loading Transcript...</div>;
    if (!candidate) return <div className="text-red-500 text-center py-10">Candidate not found</div>;

    return (
        <div className="max-w-4xl mx-auto space-y-6">
            <div className="flex items-center space-x-4 mb-8">
                <Link to="/candidates" className="p-2 bg-white border border-gray-200 rounded-xl hover:bg-gray-50 transition-colors">
                    <ArrowLeft className="h-5 w-5 text-gray-600" />
                </Link>
                <div>
                    <h2 className="text-2xl font-bold text-gray-900">{candidate.name}'s Screening</h2>
                    <p className="text-gray-500 text-sm">Status: {candidate.call_status} | Result: {candidate.screening_result}</p>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {/* Extracted Info Panel */}
                <div className="md:col-span-1 space-y-6">
                    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                        <h3 className="text-lg font-semibold text-gray-800 mb-4 border-b pb-2">Extracted Info</h3>

                        <div className="space-y-4">
                            <InfoRow icon={<Briefcase className="h-4 w-4 text-primary-500" />} label="Domain" value={candidate.last_domain || 'Not detected'} />
                            <InfoRow icon={<Briefcase className="h-4 w-4 text-blue-500" />} label="Experience" value={candidate.extracted_info?.experience ? `${candidate.extracted_info.experience} years` : 'Not detected'} />
                            <InfoRow icon={<Code className="h-4 w-4 text-indigo-500" />} label="Skills" value={candidate.extracted_info?.skills || 'Not detected'} />
                            <InfoRow icon={<Calendar className="h-4 w-4 text-green-500" />} label="Availability" value={candidate.extracted_info?.availability || 'Not detected'} />
                            <InfoRow icon={<Clock className="h-4 w-4 text-orange-500" />} label="Interview Time" value={candidate.interview_scheduled_time || 'Not scheduled'} />
                        </div>
                    </div>

                    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                        <h3 className="text-lg font-semibold text-gray-800 mb-4 border-b pb-2">Call Details</h3>
                        <div className="space-y-2 text-sm">
                            <div className="flex justify-between"><span className="text-gray-500">Duration:</span> <span className="font-medium text-gray-900">{candidate.call_duration_seconds || 0}s</span></div>
                            <div className="flex justify-between"><span className="text-gray-500">Recent Call:</span> <span className="font-medium text-gray-900">{candidate.last_call_timestamp ? format(new Date(candidate.last_call_timestamp), 'PPp') : 'N/A'}</span></div>
                            <div className="flex justify-between"><span className="text-gray-500">Phone:</span> <span className="font-medium text-gray-900">{candidate.phone}</span></div>
                        </div>
                    </div>
                </div>

                {/* Transcript Panel */}
                <div className="md:col-span-2">
                    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 flex flex-col h-[600px]">
                        <div className="px-6 py-4 border-b border-gray-100 bg-gray-50/50 rounded-t-2xl">
                            <h3 className="text-lg font-semibold text-gray-800 flex items-center">
                                <Bot className="h-5 w-5 mr-2 text-primary-500" />
                                Conversation Log
                            </h3>
                        </div>

                        <div className="flex-1 overflow-y-auto p-6 space-y-6">
                            {candidate.call_transcript?.length === 0 ? (
                                <div className="text-center text-gray-500 italic py-10">No conversation recorded yet.</div>
                            ) : (
                                candidate.call_transcript?.map((msg, idx) => (
                                    <MessageBubble key={idx} role={msg.role} message={msg.message} time={msg.timestamp} />
                                ))
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}

function InfoRow({ icon, label, value }) {
    return (
        <div className="flex items-start space-x-3">
            <div className="mt-1">{icon}</div>
            <div>
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">{label}</p>
                <p className="text-sm text-gray-900 mt-0.5">{value}</p>
            </div>
        </div>
    );
}

function MessageBubble({ role, message, time }) {
    const isAI = role === 'ai';
    return (
        <div className={`flex ${isAI ? 'justify-start' : 'justify-end'}`}>
            <div className={`flex max-w-[80%] ${isAI ? 'flex-row' : 'flex-row-reverse'}`}>
                <div className={`flex-shrink-0 h-8 w-8 rounded-full flex items-center justify-center ${isAI ? 'bg-primary-100 mr-3' : 'bg-gray-200 ml-3'}`}>
                    {isAI ? <Bot className="h-4 w-4 text-primary-600" /> : <User className="h-4 w-4 text-gray-600" />}
                </div>
                <div className={`flex flex-col ${isAI ? 'items-start' : 'items-end'}`}>
                    <div className={`px-4 py-2.5 rounded-2xl ${isAI ? 'bg-gray-100 text-gray-800 rounded-tl-none' : 'bg-primary-600 text-white rounded-tr-none'}`}>
                        <p className="text-sm leading-relaxed">{message}</p>
                    </div>
                    <span className="text-xs text-gray-400 mt-1 px-1">
                        {time ? format(new Date(time), 'HH:mm') : ''}
                    </span>
                </div>
            </div>
        </div>
    );
}
