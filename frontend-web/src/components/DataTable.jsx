import { useState, useMemo } from 'react';

function DataTable({ data, compact }) {
    const [sortField, setSortField] = useState('equipment_name');
    const [sortDirection, setSortDirection] = useState('asc');

    const sortedData = useMemo(() => {
        if (!data) return [];
        return [...data].sort((a, b) => {
            let aVal = a[sortField];
            let bVal = b[sortField];
            if (typeof aVal === 'string') {
                aVal = aVal.toLowerCase();
                bVal = bVal.toLowerCase();
            }
            return sortDirection === 'asc' ? (aVal > bVal ? 1 : -1) : (aVal < bVal ? 1 : -1);
        });
    }, [data, sortField, sortDirection]);

    const handleSort = (field) => {
        if (sortField === field) {
            setSortDirection(prev => prev === 'asc' ? 'desc' : 'asc');
        } else {
            setSortField(field);
            setSortDirection('asc');
        }
    };

    if (!data || data.length === 0) {
        return <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '1rem' }}>No data</div>;
    }

    if (compact) {
        return (
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0, overflow: 'hidden' }}>
                <div style={{ fontSize: '0.7rem', fontWeight: 600, marginBottom: '0.25rem', color: 'var(--text-secondary)' }}>
                    Equipment Data ({data.length})
                </div>
                <div style={{ flex: 1, overflow: 'auto', minHeight: 0 }}>
                    <table style={{ width: '100%', fontSize: '0.7rem', borderCollapse: 'collapse' }}>
                        <thead>
                            <tr style={{ background: 'var(--bg-tertiary)', position: 'sticky', top: 0 }}>
                                <th style={{ padding: '0.25rem 0.5rem', textAlign: 'left', cursor: 'pointer' }} onClick={() => handleSort('equipment_name')}>
                                    Name {sortField === 'equipment_name' && (sortDirection === 'asc' ? '↑' : '↓')}
                                </th>
                                <th style={{ padding: '0.25rem 0.5rem', textAlign: 'left', cursor: 'pointer' }} onClick={() => handleSort('equipment_type')}>
                                    Type
                                </th>
                                <th style={{ padding: '0.25rem 0.5rem', textAlign: 'right', cursor: 'pointer' }} onClick={() => handleSort('flowrate')}>
                                    Flow
                                </th>
                                <th style={{ padding: '0.25rem 0.5rem', textAlign: 'right', cursor: 'pointer' }} onClick={() => handleSort('pressure')}>
                                    Press
                                </th>
                                <th style={{ padding: '0.25rem 0.5rem', textAlign: 'right', cursor: 'pointer' }} onClick={() => handleSort('temperature')}>
                                    Temp
                                </th>
                            </tr>
                        </thead>
                        <tbody>
                            {sortedData.map((item, idx) => (
                                <tr key={item.id || idx} style={{ borderBottom: '1px solid var(--border-color)' }}>
                                    <td style={{ padding: '0.25rem 0.5rem', color: 'var(--text-primary)' }}>{item.equipment_name}</td>
                                    <td style={{ padding: '0.25rem 0.5rem', color: 'var(--text-muted)' }}>{item.equipment_type}</td>
                                    <td style={{ padding: '0.25rem 0.5rem', textAlign: 'right' }}>{item.flowrate?.toFixed(1)}</td>
                                    <td style={{ padding: '0.25rem 0.5rem', textAlign: 'right' }}>{item.pressure?.toFixed(1)}</td>
                                    <td style={{ padding: '0.25rem 0.5rem', textAlign: 'right' }}>{item.temperature?.toFixed(1)}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        );
    }

    // Full version (non-compact)
    return (
        <div className="card">
            <div className="card-header">
                <h2 className="card-title">Equipment Data</h2>
            </div>
            <div className="data-table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th onClick={() => handleSort('equipment_name')} style={{ cursor: 'pointer' }}>Name</th>
                            <th onClick={() => handleSort('equipment_type')} style={{ cursor: 'pointer' }}>Type</th>
                            <th onClick={() => handleSort('flowrate')} style={{ cursor: 'pointer' }}>Flowrate</th>
                            <th onClick={() => handleSort('pressure')} style={{ cursor: 'pointer' }}>Pressure</th>
                            <th onClick={() => handleSort('temperature')} style={{ cursor: 'pointer' }}>Temperature</th>
                        </tr>
                    </thead>
                    <tbody>
                        {sortedData.map((item, idx) => (
                            <tr key={item.id || idx}>
                                <td>{item.equipment_name}</td>
                                <td>{item.equipment_type}</td>
                                <td>{item.flowrate?.toFixed(1)}</td>
                                <td>{item.pressure?.toFixed(1)}</td>
                                <td>{item.temperature?.toFixed(1)}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

export default DataTable;
