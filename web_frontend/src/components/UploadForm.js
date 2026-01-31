import React, { useState } from 'react';
import { uploadFile } from '../api';

const UploadForm = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [message, setMessage] = useState('');
    const [loading, setLoading] = useState(false);

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setMessage('');
    };

    const handleUpload = async (e) => {
        e.preventDefault(); // Prevent double submit if triggered by button
        if (!file) return;

        setLoading(true);
        try {
            const res = await uploadFile(file);
            setMessage('Upload Successful!');
            setFile(null); // Clear file
            if (onUploadSuccess) onUploadSuccess(res.data.id);
        } catch (error) {
            setMessage('Upload Failed: ' + (error.response?.data?.error || error.message));
        } finally {
            setLoading(false);
        }
    };

    // Use label as trigger for file input
    const handleDrop = (e) => {
        e.preventDefault();
        // Simple drag drop support could be added here
    };

    return (
        <section className="upload-section">
            <h2>Upload CSV Dataset</h2>
            <form onSubmit={handleUpload}>
                <div className="upload-area" onClick={() => document.getElementById('csvInput').click()}>
                    <p>{file ? `Selected: ${file.name}` : 'Drag & drop your CSV file here or click to browse'}</p>
                    <input
                        id="csvInput"
                        type="file"
                        accept=".csv"
                        className="file-input"
                        onChange={handleFileChange}
                    />
                </div>
                {file && (
                    <button type="submit" className="upload-btn" disabled={loading}>
                        {loading ? 'Uploading...' : 'Upload Now'}
                    </button>
                )}
            </form>
            {message && <p className={message.includes('Failed') ? 'error-message' : 'success-message'}>{message}</p>}
        </section>
    );
};

export default UploadForm;
