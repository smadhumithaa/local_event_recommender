import { useState, useEffect } from 'react';
import axios from 'axios';
import './OrganizerInsights.css';

export default function OrganizerInsights() {
    const [insights, setInsights] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetchInsights();
    }, []);

    const fetchInsights = async () => {
        setLoading(true);
        setError('');
        try {
            const response = await axios.get('/analytics/organizer/insights');
            setInsights(response.data);
        } catch (err) {
            console.error('Failed to fetch insights:', err);
            setError('Failed to load insights');
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="insights-loading">
                <div className="spinner"></div>
                <p>Loading insights...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="insights-error">
                <p>{error}</p>
            </div>
        );
    }

    if (!insights) return null;

    return (
        <div className="insights-container">
            <h2 className="insights-title">📊 Insights & Recommendations</h2>

            <div className="insights-grid">
                {/* Trending Genres */}
                <div className="insight-card">
                    <h3>🔥 Top Trending Genres</h3>
                    <p className="card-subtitle">Based on user saves in the last 30 days</p>
                    <div className="trending-list">
                        {insights.trending.genres.slice(0, 5).map((genre, idx) => (
                            <div key={idx} className="trending-item">
                                <div className="trend-header">
                                    <span className="genre-name">{genre.genre}</span>
                                    <span className="trend-percentage">{genre.percentage}%</span>
                                </div>
                                <div className="trend-bar">
                                    <div
                                        className="trend-fill"
                                        style={{ width: `${genre.percentage}%` }}
                                    />
                                </div>
                                <span className="trend-count">{genre.count} saves</span>
                            </div>
                        ))}
                    </div>
                </div>


            </div>

            {/* Suggestions */}
            {insights.suggestions && insights.suggestions.length > 0 && (
                <div className="insight-card suggestions-card">
                    <h3>💡 Suggestions for You</h3>
                    <p className="card-subtitle">Opportunities based on trending data</p>
                    <div className="suggestions-list">
                        {insights.suggestions.map((suggestion, idx) => (
                            <div key={idx} className="suggestion-item">
                                <span className="suggestion-icon">💡</span>
                                <p className="suggestion-message">{suggestion.message}</p>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Your Event Distribution */}
            <div className="insight-card distribution-card">
                <h3>📋 Your Event Distribution</h3>
                <p className="card-subtitle">Total events: {insights.organizer_distribution.total_events}</p>
                <div className="distribution-grid">
                    <div>
                        <h4>Genres</h4>
                        {Object.entries(insights.organizer_distribution.genres).length > 0 ? (
                            <ul className="distribution-list">
                                {Object.entries(insights.organizer_distribution.genres).map(([genre, count]) => (
                                    <li key={genre}>
                                        <span className="dist-label">{genre}</span>
                                        <span className="dist-count">{count}</span>
                                    </li>
                                ))}
                            </ul>
                        ) : (
                            <p className="empty-text">No events yet</p>
                        )}
                    </div>
                    <div>
                        <h4>Categories</h4>
                        {Object.entries(insights.organizer_distribution.categories).length > 0 ? (
                            <ul className="distribution-list">
                                {Object.entries(insights.organizer_distribution.categories).map(([category, count]) => (
                                    <li key={category}>
                                        <span className="dist-label">{category}</span>
                                        <span className="dist-count">{count}</span>
                                    </li>
                                ))}
                            </ul>
                        ) : (
                            <p className="empty-text">No events yet</p>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
