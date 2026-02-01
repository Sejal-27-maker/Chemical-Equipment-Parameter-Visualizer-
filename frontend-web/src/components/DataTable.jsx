import { useState, useMemo } from 'react';

function DataTable({ data }) {
    const [sortField, setSortField] = useState('equipment_name');
    const [sortDirection, setSortDirection] = useState('asc');
    const [currentPage, setCurrentPage] = useState(1);
    const [searchTerm, setSearchTerm] = useState('');
    const itemsPerPage = 10;

    // Filter and sort data
    const processedData = useMemo(() => {
        let filtered = data;

        // Search filter
        if (searchTerm) {
            const term = searchTerm.toLowerCase();
            filtered = data.filter(item =>
                item.equipment_name.toLowerCase().includes(term) ||
                item.equipment_type.toLowerCase().includes(term)
            );
        }

        // Sort
        const sorted = [...filtered].sort((a, b) => {
            let aVal = a[sortField];
            let bVal = b[sortField];

            if (typeof aVal === 'string') {
                aVal = aVal.toLowerCase();
                bVal = bVal.toLowerCase();
            }

            if (sortDirection === 'asc') {
                return aVal > bVal ? 1 : -1;
            } else {
                return aVal < bVal ? 1 : -1;
            }
        });

        return sorted;
    }, [data, sortField, sortDirection, searchTerm]);

    // Pagination
    const totalPages = Math.ceil(processedData.length / itemsPerPage);
    const startIndex = (currentPage - 1) * itemsPerPage;
    const paginatedData = processedData.slice(startIndex, startIndex + itemsPerPage);

    const handleSort = (field) => {
        if (sortField === field) {
            setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
        } else {
            setSortField(field);
            setSortDirection('asc');
        }
    };

    const getSortIcon = (field) => {
        if (sortField !== field) return '↕️';
        return sortDirection === 'asc' ? '↑' : '↓';
    };

    if (!data || data.length === 0) {
        return (
            <div className="card">
                <div className="empty-state">
                    <div className="empty-state-icon">📋</div>
                    <h3>No Data Available</h3>
                    <p>Upload a CSV file to see equipment data</p>
                </div>
            </div>
        );
    }

    return (
        <div className="card">
            <div className="card-header">
                <div>
                    <h2 className="card-title">Equipment Data</h2>
                    <p className="card-subtitle">
                        Showing {processedData.length} of {data.length} records
                    </p>
                </div>
                <div className="flex gap-md items-center">
                    <input
                        type="text"
                        className="form-input"
                        placeholder="Search equipment..."
                        value={searchTerm}
                        onChange={(e) => {
                            setSearchTerm(e.target.value);
                            setCurrentPage(1);
                        }}
                        style={{ width: '200px' }}
                    />
                </div>
            </div>

            <div className="data-table-container">
                <table className="data-table">
                    <thead>
                        <tr>
                            <th onClick={() => handleSort('equipment_name')} style={{ cursor: 'pointer' }}>
                                Equipment Name {getSortIcon('equipment_name')}
                            </th>
                            <th onClick={() => handleSort('equipment_type')} style={{ cursor: 'pointer' }}>
                                Type {getSortIcon('equipment_type')}
                            </th>
                            <th onClick={() => handleSort('flowrate')} style={{ cursor: 'pointer' }}>
                                Flowrate {getSortIcon('flowrate')}
                            </th>
                            <th onClick={() => handleSort('pressure')} style={{ cursor: 'pointer' }}>
                                Pressure {getSortIcon('pressure')}
                            </th>
                            <th onClick={() => handleSort('temperature')} style={{ cursor: 'pointer' }}>
                                Temperature {getSortIcon('temperature')}
                            </th>
                        </tr>
                    </thead>
                    <tbody>
                        {paginatedData.map((item, index) => (
                            <tr key={item.id || index}>
                                <td style={{ fontWeight: 500, color: 'var(--text-primary)' }}>
                                    {item.equipment_name}
                                </td>
                                <td>
                                    <span className="badge badge-primary">{item.equipment_type}</span>
                                </td>
                                <td>{item.flowrate?.toFixed(1)}</td>
                                <td>{item.pressure?.toFixed(1)}</td>
                                <td>{item.temperature?.toFixed(1)}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
                <div className="flex justify-between items-center mt-lg">
                    <span className="text-muted" style={{ fontSize: '0.875rem' }}>
                        Page {currentPage} of {totalPages}
                    </span>
                    <div className="flex gap-sm">
                        <button
                            className="btn btn-secondary btn-sm"
                            onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                            disabled={currentPage === 1}
                        >
                            ← Previous
                        </button>
                        <button
                            className="btn btn-secondary btn-sm"
                            onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                            disabled={currentPage === totalPages}
                        >
                            Next →
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}

export default DataTable;
