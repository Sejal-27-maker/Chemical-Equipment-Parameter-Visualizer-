import { useState, useEffect, useCallback } from 'react';
import { dataAPI } from '../services/api';
import FileUpload from './FileUpload';
import DataTable from './DataTable';
import Charts from './Charts';
import History from './History';

function Dashboard() {
    const [activeTab, setActiveTab] = useState('upload');
    const [sessions, setSessions] = useState([]);
    const [currentSession, setCurrentSession] = useState(null);
    const [sessionData, setSessionData] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    // Fetch history on mount
    useEffect(() => {
        fetchHistory();
    }, []);

    const fetchHistory = async () => {
        try {
            const response = await dataAPI.getHistory();
            setSessions(response.data);
        } catch (err) {
            console.error('Error fetching history:', err);
        }
    };

    const handleUploadSuccess = async (session) => {
        setSuccess(`Successfully uploaded ${session.total_count} equipment records!`);
        setCurrentSession(session);
        await fetchHistory();
        await loadSessionData(session.id);
        setActiveTab('data');
        setTimeout(() => setSuccess(''), 5000);
    };

    const loadSessionData = async (sessionId) => {
        setLoading(true);
        setError('');
        try {
            const response = await dataAPI.getSessionDetail(sessionId);
            setSessionData(response.data);
            setCurrentSession(response.data);
        } catch (err) {
            setError('Failed to load session data');
            console.error('Error loading session:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleSessionSelect = (session) => {
        loadSessionData(session.id);
        setActiveTab('data');
    };

    const handleDownloadReport = async () => {
        if (!currentSession) return;

        try {
            const response = await dataAPI.getReport(currentSession.id);
            const url = window.URL.createObjectURL(new Blob([response.data]));
            const link = document.createElement('a');
            link.href = url;
            link.setAttribute('download', `equipment_report_${currentSession.id}.pdf`);
            document.body.appendChild(link);
            link.click();
            link.remove();
            window.URL.revokeObjectURL(url);
        } catch (err) {
            setError('Failed to download report');
            console.error('Error downloading report:', err);
        }
    };

    const handleDeleteSession = async (sessionId) => {
        if (!confirm('Are you sure you want to delete this session?')) return;

        try {
            await dataAPI.deleteSession(sessionId);
            await fetchHistory();
            if (currentSession?.id === sessionId) {
                setCurrentSession(null);
                setSessionData(null);
                setActiveTab('upload');
            }
            setSuccess('Session deleted successfully');
            setTimeout(() => setSuccess(''), 3000);
        } catch (err) {
            setError('Failed to delete session');
            console.error('Error deleting session:', err);
        }
    };

    return (
        <main className="main-content">
            <div className="page-header">
                <h1 className="page-title">Dashboard</h1>
                <p className="page-subtitle">
                    Upload CSV files to visualize and analyze chemical equipment parameters
                </p>
            </div>

            {error && <div className="alert alert-error">{error}</div>}
            {success && <div className="alert alert-success">{success}</div>}

            {/* Tabs */}
            <div className="tabs">
                <button
                    className={`tab ${activeTab === 'upload' ? 'active' : ''}`}
                    onClick={() => setActiveTab('upload')}
                >
                    📤 Upload
                </button>
                <button
                    className={`tab ${activeTab === 'data' ? 'active' : ''}`}
                    onClick={() => setActiveTab('data')}
                    disabled={!sessionData}
                >
                    📊 Data & Charts
                </button>
                <button
                    className={`tab ${activeTab === 'history' ? 'active' : ''}`}
                    onClick={() => setActiveTab('history')}
                >
                    📜 History ({sessions.length})
                </button>
            </div>

            {/* Tab Content */}
            <div className="fade-in">
                {activeTab === 'upload' && (
                    <FileUpload onUploadSuccess={handleUploadSuccess} />
                )}

                {activeTab === 'data' && (
                    <>
                        {loading ? (
                            <div className="loading-container">
                                <div className="spinner"></div>
                                <p>Loading data...</p>
                            </div>
                        ) : sessionData ? (
                            <>
                                {/* Summary Stats */}
                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-icon blue">📦</div>
                                        <div className="stat-value">{sessionData.total_count}</div>
                                        <div className="stat-label">Total Equipment</div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon purple">💨</div>
                                        <div className="stat-value">{sessionData.avg_flowrate?.toFixed(1)}</div>
                                        <div className="stat-label">Avg Flowrate</div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon green">📊</div>
                                        <div className="stat-value">{sessionData.avg_pressure?.toFixed(1)}</div>
                                        <div className="stat-label">Avg Pressure</div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-icon orange">🌡️</div>
                                        <div className="stat-value">{sessionData.avg_temperature?.toFixed(1)}</div>
                                        <div className="stat-label">Avg Temperature</div>
                                    </div>
                                </div>

                                {/* Action Buttons */}
                                <div className="flex gap-md mb-lg">
                                    <button className="btn btn-primary" onClick={handleDownloadReport}>
                                        📄 Download PDF Report
                                    </button>
                                </div>

                                {/* Charts */}
                                <Charts data={sessionData} />

                                {/* Data Table */}
                                <DataTable data={sessionData.equipment_data || []} />
                            </>
                        ) : (
                            <div className="empty-state">
                                <div className="empty-state-icon">📊</div>
                                <h3>No Data Selected</h3>
                                <p>Upload a CSV file or select a session from history</p>
                            </div>
                        )}
                    </>
                )}

                {activeTab === 'history' && (
                    <History
                        sessions={sessions}
                        currentSessionId={currentSession?.id}
                        onSelect={handleSessionSelect}
                        onDelete={handleDeleteSession}
                    />
                )}
            </div>
        </main>
    );
}

export default Dashboard;
