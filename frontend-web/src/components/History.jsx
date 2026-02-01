function History({ sessions, currentSessionId, onSelect, onDelete }) {
    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    if (!sessions || sessions.length === 0) {
        return (
            <div className="card">
                <div className="empty-state">
                    <div className="empty-state-icon">📜</div>
                    <h3>No Upload History</h3>
                    <p>Your uploaded sessions will appear here (up to 5 most recent)</p>
                </div>
            </div>
        );
    }

    return (
        <div className="card">
            <div className="card-header">
                <div>
                    <h2 className="card-title">Upload History</h2>
                    <p className="card-subtitle">
                        Your last {sessions.length} uploaded dataset{sessions.length !== 1 ? 's' : ''}
                    </p>
                </div>
            </div>

            <div className="history-list">
                {sessions.map((session) => (
                    <div
                        key={session.id}
                        className={`history-item ${currentSessionId === session.id ? 'active' : ''}`}
                        onClick={() => onSelect(session)}
                    >
                        <div className="history-item-info">
                            <h4>📄 {session.filename}</h4>
                            <p>
                                {formatDate(session.uploaded_at)} • {session.total_count} records
                            </p>
                            <div className="flex gap-md mt-sm" style={{ flexWrap: 'wrap' }}>
                                <span className="badge badge-primary">
                                    Flowrate: {session.avg_flowrate?.toFixed(1)}
                                </span>
                                <span className="badge badge-primary">
                                    Pressure: {session.avg_pressure?.toFixed(1)}
                                </span>
                                <span className="badge badge-primary">
                                    Temp: {session.avg_temperature?.toFixed(1)}
                                </span>
                            </div>
                        </div>
                        <div className="history-item-actions">
                            <button
                                className="btn btn-danger btn-sm"
                                onClick={(e) => {
                                    e.stopPropagation();
                                    onDelete(session.id);
                                }}
                            >
                                🗑️
                            </button>
                        </div>
                    </div>
                ))}
            </div>

            <div className="mt-lg" style={{
                padding: 'var(--spacing-md)',
                background: 'var(--bg-primary)',
                borderRadius: 'var(--radius-md)',
                textAlign: 'center',
                color: 'var(--text-muted)',
                fontSize: '0.875rem'
            }}>
                💡 Only the last 5 uploads are stored. Older sessions are automatically removed.
            </div>
        </div>
    );
}

export default History;
