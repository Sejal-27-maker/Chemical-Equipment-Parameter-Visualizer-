function History({ sessions, currentSessionId, onSelect, onDelete, compact }) {
    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    if (!sessions || sessions.length === 0) {
        return (
            <div style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--text-muted)',
                flexDirection: 'column',
                gap: '0.5rem'
            }}>
                <span style={{ fontSize: '2rem' }}>📜</span>
                <span>No upload history</span>
            </div>
        );
    }

    if (compact) {
        return (
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0, overflow: 'auto' }}>
                {sessions.map((session) => (
                    <div
                        key={session.id}
                        onClick={() => onSelect(session)}
                        style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            padding: '0.5rem 0.75rem',
                            background: currentSessionId === session.id ? 'rgba(13, 148, 136, 0.15)' : 'var(--bg-card)',
                            border: '1px solid',
                            borderColor: currentSessionId === session.id ? 'var(--accent-500)' : 'var(--border-color)',
                            borderRadius: 'var(--radius-sm)',
                            marginBottom: '0.5rem',
                            cursor: 'pointer',
                            transition: 'all 0.15s ease',
                        }}
                    >
                        <div>
                            <div style={{ fontSize: '0.8rem', fontWeight: 500, color: 'var(--text-primary)' }}>
                                📄 {session.filename}
                            </div>
                            <div style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }}>
                                {formatDate(session.uploaded_at)} • {session.total_count} records
                            </div>
                        </div>
                        <button
                            onClick={(e) => {
                                e.stopPropagation();
                                onDelete(session.id);
                            }}
                            style={{
                                background: 'rgba(239, 68, 68, 0.1)',
                                border: '1px solid var(--error-500)',
                                borderRadius: 'var(--radius-sm)',
                                padding: '0.25rem 0.5rem',
                                color: 'var(--error-500)',
                                cursor: 'pointer',
                                fontSize: '0.7rem',
                            }}
                        >
                            🗑️
                        </button>
                    </div>
                ))}
            </div>
        );
    }

    // Full version
    return (
        <div className="card">
            <div className="card-header">
                <h2 className="card-title">Upload History</h2>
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
                            <p>{formatDate(session.uploaded_at)} • {session.total_count} records</p>
                        </div>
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
                ))}
            </div>
        </div>
    );
}

export default History;
