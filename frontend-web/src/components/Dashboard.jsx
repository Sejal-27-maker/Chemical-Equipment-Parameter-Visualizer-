import { useState, useEffect } from 'react';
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
        setSuccess(`Uploaded ${session.total_count} records!`);
        setCurrentSession(session);
        await fetchHistory();
        await loadSessionData(session.id);
        setActiveTab('data');
        setTimeout(() => setSuccess(''), 3000);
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
            link.setAttribute('download', `report_${currentSession.id}.pdf`);
            document.body.appendChild(link);
            link.click();
            link.remove();
        } catch (err) {
            setError('Failed to download report');
        }
    };

    const handleDeleteSession = async (sessionId) => {
        if (!confirm('Delete this session?')) return;
        try {
            await dataAPI.deleteSession(sessionId);
            await fetchHistory();
            if (currentSession?.id === sessionId) {
                setCurrentSession(null);
                setSessionData(null);
                setActiveTab('upload');
            }
        } catch (err) {
            setError('Failed to delete session');
        }
    };

    return (
        <main className="dashboard">
            {/* Header Row */}
            <div className="dashboard-header">
                <div>
                    <h1 className="dashboard-title">Dashboard</h1>
                </div>
                <div className="tabs-inline">
                    <button
                        className={`tab-btn ${activeTab === 'upload' ? 'active' : ''}`}
                        onClick={() => setActiveTab('upload')}
                    >
                        📤 Upload
                    </button>
                    <button
                        className={`tab-btn ${activeTab === 'data' ? 'active' : ''}`}
                        onClick={() => setActiveTab('data')}
                        disabled={!sessionData}
                    >
                        📊 Data
                    </button>
                    <button
                        className={`tab-btn ${activeTab === 'history' ? 'active' : ''}`}
                        onClick={() => setActiveTab('history')}
                    >
                        📜 History
                    </button>
                </div>
            </div>

            {/* Alerts */}
            {error && <div className="alert-inline error">{error}</div>}
            {success && <div className="alert-inline success">{success}</div>}

            {/* Content Area */}
            <div className="dashboard-content">
                {activeTab === 'upload' && (
                    <div className="content-center">
                        <FileUpload onUploadSuccess={handleUploadSuccess} />
                    </div>
                )}

                {activeTab === 'data' && (
                    <>
                        {loading ? (
                            <div className="content-center">
                                <div className="spinner"></div>
                                <p>Loading...</p>
                            </div>
                        ) : sessionData ? (
                            <div className="data-layout">
                                {/* Stats Row */}
                                <div className="stats-row">
                                    <div className="stat-mini">
                                        <span className="stat-num">{sessionData.total_count}</span>
                                        <span className="stat-lbl">Equipment</span>
                                    </div>
                                    <div className="stat-mini">
                                        <span className="stat-num">{sessionData.avg_flowrate?.toFixed(1)}</span>
                                        <span className="stat-lbl">Avg Flow</span>
                                    </div>
                                    <div className="stat-mini">
                                        <span className="stat-num">{sessionData.avg_pressure?.toFixed(1)}</span>
                                        <span className="stat-lbl">Avg Pressure</span>
                                    </div>
                                    <div className="stat-mini">
                                        <span className="stat-num">{sessionData.avg_temperature?.toFixed(1)}</span>
                                        <span className="stat-lbl">Avg Temp</span>
                                    </div>
                                    <button className="btn-mini" onClick={handleDownloadReport}>
                                        📄 PDF
                                    </button>
                                </div>

                                {/* Charts & Table Grid */}
                                <div className="data-grid">
                                    <div className="data-panel">
                                        <Charts data={sessionData} compact />
                                    </div>
                                    <div className="data-panel">
                                        <DataTable data={sessionData.equipment_data || []} compact />
                                    </div>
                                </div>
                            </div>
                        ) : (
                            <div className="content-center">
                                <p>No data selected. Upload a file or select from history.</p>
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
                        compact
                    />
                )}
            </div>
        </main>
    );
}

export default Dashboard;
