import React, { useEffect, useState } from 'react';
import { getSummary, getReportUrl } from '../api';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend
);

const Dashboard = ({ datasetId }) => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        if (datasetId) {
            fetchSummary(datasetId);
        } else {
            // Try to fetch latest even if no ID passed initially
            fetchSummary();
        }
    }, [datasetId]);

    const fetchSummary = async (id) => {
        setLoading(true);
        try {
            const res = await getSummary(id);
            setData(res.data);
        } catch (error) {
            console.error("Failed to fetch summary", error);
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <div style={{ textAlign: 'center', marginTop: '50px' }}>Loading Cosmic Data...</div>;
    if (!data) return <div style={{ textAlign: 'center', marginTop: '50px', color: 'var(--text-secondary)' }}>No data available. Upload a CSV to begin.</div>;

    const { total_count, avg_pressure, avg_temperature, type_distribution, filename, dataset_id } = data;

    // Chart Configuration
    const chartOptions = {
        responsive: true,
        plugins: {
            legend: {
                labels: { color: '#e2e8f0' }
            },
            title: {
                display: false,
            },
        },
        scales: {
            x: {
                ticks: { color: '#94a3b8' },
                grid: { color: 'rgba(255, 255, 255, 0.1)' }
            },
            y: {
                ticks: { color: '#94a3b8' },
                grid: { color: 'rgba(255, 255, 255, 0.1)' }
            }
        }
    };

    // Chart 1: Distribution
    const distChartData = {
        labels: Object.keys(type_distribution),
        datasets: [
            {
                label: 'Count',
                data: Object.values(type_distribution),
                backgroundColor: 'rgba(59, 130, 246, 0.6)',
                borderColor: '#60a5fa',
                borderWidth: 1,
            },
        ],
    };

    // Chart 2: Averages
    const avgChartData = {
        labels: ['Pressure (Avg)', 'Temperature (Avg)'],
        datasets: [
            {
                label: 'Value',
                data: [avg_pressure, avg_temperature],
                backgroundColor: ['rgba(248, 113, 113, 0.6)', 'rgba(52, 211, 153, 0.6)'],
                borderColor: ['#fca5a5', '#6ee7b7'],
                borderWidth: 1,
            },
        ],
    };

    return (
        <div>
            <div className="stats-bar">
                <div className="stat-card">
                    <span className="value">{total_count}</span>
                    <span className="label">Total Equipment</span>
                </div>
                <div className="stat-card">
                    <span className="value">{avg_pressure?.toFixed(2)}</span>
                    <span className="label">Avg Pressure</span>
                </div>
                <div className="stat-card">
                    <span className="value">{avg_temperature?.toFixed(2)}</span>
                    <span className="label">Avg Temperature</span>
                </div>
            </div>

            <br />

            <section className="charts-grid">
                <div className="chart-card">
                    <h3>Distribution by Type</h3>
                    <Bar options={chartOptions} data={distChartData} />
                </div>
                <div className="chart-card">
                    <h3>Average Parameters</h3>
                    <Bar options={chartOptions} data={avgChartData} />
                </div>
            </section>

            <div style={{ textAlign: 'center' }}>
                <a href={getReportUrl(dataset_id)} target="_blank" rel="noreferrer" className="download-btn">
                    Download PDF Report
                </a>
            </div>

            <section className="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Type</th>
                            <th>Flowrate</th>
                            <th>Pressure</th>
                            <th>Temp</th>
                        </tr>
                    </thead>
                    <tbody>
                        {data.raw_data.slice(0, 50).map((row, idx) => (
                            <tr key={idx}>
                                <td>{row.name}</td>
                                <td>{row.type}</td>
                                <td>{row.flowrate}</td>
                                <td>{row.pressure}</td>
                                <td>{row.temperature}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
                {data.raw_data.length > 50 && (
                    <div style={{ padding: '1rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
                        ... {data.raw_data.length - 50} more rows
                    </div>
                )}
            </section>
        </div>
    );
};

export default Dashboard;
