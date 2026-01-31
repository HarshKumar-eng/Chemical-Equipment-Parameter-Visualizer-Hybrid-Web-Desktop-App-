import React, { useState } from 'react';
import UploadForm from './components/UploadForm';
import Dashboard from './components/Dashboard';
import History from './components/History';
import './App.css'; // This is empty now
import './index.css'; // This has the themes

function App() {
    const [selectedDatasetId, setSelectedDatasetId] = useState(null);
    const [refreshKey, setRefreshKey] = useState(0);

    const handleUploadSuccess = (id) => {
        setSelectedDatasetId(id);
        setRefreshKey(prev => prev + 1); // Refresh history
    };

    return (
        <>
            {/* Moving Stars Background */}
            <div className="stars"></div>
            <div className="stars2"></div>
            <div className="stars3"></div>

            <div className="dashboard-container">

                {/* Sidebar */}
                <History key={refreshKey} onSelect={setSelectedDatasetId} />

                {/* Main Content */}
                <main className="main-content">
                    <header className="app-header">
                        <h1>Chemical Equipment Parameter Visualizer</h1>
                    </header>

                    <UploadForm onUploadSuccess={handleUploadSuccess} />

                    <Dashboard datasetId={selectedDatasetId} key={selectedDatasetId} />
                </main>

            </div>
        </>
    );
}

export default App;
