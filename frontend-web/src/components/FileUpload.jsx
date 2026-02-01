import { useState, useRef } from 'react';
import { dataAPI } from '../services/api';

function FileUpload({ onUploadSuccess }) {
    const [file, setFile] = useState(null);
    const [dragOver, setDragOver] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState('');
    const fileInputRef = useRef(null);

    const handleDragOver = (e) => {
        e.preventDefault();
        setDragOver(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setDragOver(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setDragOver(false);

        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile) {
            validateAndSetFile(droppedFile);
        }
    };

    const handleFileSelect = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            validateAndSetFile(selectedFile);
        }
    };

    const validateAndSetFile = (selectedFile) => {
        setError('');

        if (!selectedFile.name.endsWith('.csv')) {
            setError('Please select a CSV file');
            return;
        }

        if (selectedFile.size > 10 * 1024 * 1024) { // 10MB limit
            setError('File size must be less than 10MB');
            return;
        }

        setFile(selectedFile);
    };

    const handleUpload = async () => {
        if (!file) return;

        setUploading(true);
        setError('');

        try {
            const response = await dataAPI.uploadCSV(file);
            setFile(null);
            if (fileInputRef.current) {
                fileInputRef.current.value = '';
            }
            onUploadSuccess(response.data.session);
        } catch (err) {
            setError(err.response?.data?.error || 'Upload failed. Please try again.');
        } finally {
            setUploading(false);
        }
    };

    const handleClick = () => {
        fileInputRef.current?.click();
    };

    return (
        <div className="card">
            <div className="card-header">
                <div>
                    <h2 className="card-title">Upload CSV File</h2>
                    <p className="card-subtitle">
                        Upload a CSV file with equipment data (Equipment Name, Type, Flowrate, Pressure, Temperature)
                    </p>
                </div>
            </div>

            {error && <div className="alert alert-error mb-md">{error}</div>}

            <div
                className={`file-upload-zone ${dragOver ? 'dragover' : ''}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={handleClick}
            >
                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".csv"
                    onChange={handleFileSelect}
                    style={{ display: 'none' }}
                />

                <div className="file-upload-icon">📁</div>

                {file ? (
                    <>
                        <p className="file-upload-text" style={{ color: 'var(--success-400)' }}>
                            ✓ {file.name}
                        </p>
                        <p className="file-upload-hint">
                            {(file.size / 1024).toFixed(1)} KB
                        </p>
                    </>
                ) : (
                    <>
                        <p className="file-upload-text">
                            Drag and drop your CSV file here, or click to browse
                        </p>
                        <p className="file-upload-hint">
                            Supported format: CSV (max 10MB)
                        </p>
                    </>
                )}
            </div>

            {file && (
                <div className="mt-lg flex justify-center">
                    <button
                        className="btn btn-primary btn-lg"
                        onClick={handleUpload}
                        disabled={uploading}
                    >
                        {uploading ? (
                            <>
                                <span className="spinner" style={{ width: '20px', height: '20px' }}></span>
                                Uploading...
                            </>
                        ) : (
                            <>📤 Upload & Analyze</>
                        )}
                    </button>
                </div>
            )}

            {/* Sample Data Info */}
            <div className="mt-xl" style={{
                background: 'var(--bg-primary)',
                borderRadius: 'var(--radius-lg)',
                padding: 'var(--spacing-lg)',
                border: '1px solid var(--border-color)'
            }}>
                <h4 style={{ marginBottom: 'var(--spacing-sm)', color: 'var(--text-secondary)' }}>
                    📋 Expected CSV Format
                </h4>
                <code style={{
                    display: 'block',
                    background: 'var(--bg-tertiary)',
                    padding: 'var(--spacing-md)',
                    borderRadius: 'var(--radius-sm)',
                    fontSize: '0.813rem',
                    color: 'var(--text-muted)',
                    overflowX: 'auto'
                }}>
                    Equipment Name,Type,Flowrate,Pressure,Temperature<br />
                    Pump-001,Pump,150.5,3.2,45.0<br />
                    Reactor-001,Reactor,75.0,5.5,120.0<br />
                    Heat-Exchanger-001,Heat Exchanger,200.0,2.8,85.0
                </code>
            </div>
        </div>
    );
}

export default FileUpload;
