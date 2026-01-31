import React, { useEffect, useState } from 'react';
import { getHistory, deleteDataset } from '../api';

const History = ({ onSelect }) => {
    const [history, setHistory] = useState([]);
    const [activeIndex, setActiveIndex] = useState(null);
    const [menuOpenId, setMenuOpenId] = useState(null);

    useEffect(() => {
        fetchHistory();
    }, []);

    // Close menu when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (!event.target.closest('.menu-trigger') && !event.target.closest('.popup-menu')) {
                setMenuOpenId(null);
            }
        };
        document.addEventListener('click', handleClickOutside);
        return () => document.removeEventListener('click', handleClickOutside);
    }, []);

    const fetchHistory = async () => {
        try {
            const res = await getHistory();
            setHistory(res.data);
            if (res.data.length > 0 && !activeIndex) setActiveIndex(res.data[0].id)
        } catch (error) {
            console.error("Failed to fetch history");
        }
    };

    const handleSelect = (id) => {
        setActiveIndex(id);
        onSelect(id);
    };

    const toggleMenu = (e, id) => {
        e.stopPropagation(); // Prevent item selection
        setMenuOpenId(menuOpenId === id ? null : id);
    };

    const handleDelete = async (e, id) => {
        e.stopPropagation();
        if (window.confirm("Are you sure you want to delete this dataset?")) {
            try {
                await deleteDataset(id);
                setMenuOpenId(null);
                fetchHistory(); // Refresh list
                if (activeIndex === id) {
                    onSelect(null); // Clear selection if deleted
                    setActiveIndex(null);
                }
            } catch (error) {
                alert("Failed to delete dataset");
            }
        }
    };

    return (
        <aside className="history-sidebar">
            <h3>Recent Datasets</h3>
            {history.length === 0 ? (
                <p style={{ color: 'var(--text-secondary)' }}>No datasets found.</p>
            ) : (
                history.map(ds => (
                    <div
                        key={ds.id}
                        className={`history-item ${activeIndex === ds.id ? 'active' : ''}`}
                        onClick={() => handleSelect(ds.id)}
                        style={{ position: 'relative' }}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                            <div style={{ overflow: 'hidden', paddingRight: '10px' }}>
                                <strong>{ds.filename}</strong>
                                <small>{new Date(ds.uploaded_at).toLocaleDateString()} {new Date(ds.uploaded_at).toLocaleTimeString()}</small>
                            </div>

                            <div className="menu-trigger" onClick={(e) => toggleMenu(e, ds.id)}
                                style={{
                                    cursor: 'pointer',
                                    padding: '0 5px',
                                    color: 'var(--text-secondary)',
                                    fontWeight: 'bold',
                                    fontSize: '1.2rem'
                                }}>
                                &#8942; {/* Vertical Ellipsis */}
                            </div>
                        </div>

                        {/* Popup Menu */}
                        {menuOpenId === ds.id && (
                            <div className="popup-menu" style={{
                                position: 'absolute',
                                right: '10px',
                                top: '30px',
                                background: 'var(--bg-secondary)',
                                border: '1px solid var(--border-glass)',
                                borderRadius: '6px',
                                boxShadow: '0 5px 15px rgba(0,0,0,0.5)',
                                zIndex: 10,
                                overflow: 'hidden'
                            }}>
                                <button onClick={(e) => handleDelete(e, ds.id)} style={{
                                    display: 'block',
                                    width: '100%',
                                    padding: '8px 15px',
                                    background: 'transparent',
                                    border: 'none',
                                    color: '#ef4444', // Red color
                                    textAlign: 'left',
                                    cursor: 'pointer',
                                    fontSize: '0.9rem'
                                }}>
                                    Delete
                                </button>
                            </div>
                        )}
                    </div>
                ))
            )}
        </aside>
    );
};

export default History;
