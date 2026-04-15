import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import Navbar from '../components/Navbar';
import EventCard from '../components/EventCard';
import axios from 'axios';
import './Dashboard.css';

export default function SavedEvents() {
    const { user } = useAuth();
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetchSavedEvents();
    }, []);

    const fetchSavedEvents = async () => {
        setLoading(true);
        setError('');
        try {
            const response = await axios.get('/events/saved/list');
            setEvents(response.data);
        } catch (err) {
            console.error('Failed to fetch saved events:', err);
            setError('Failed to load saved events.');
        } finally {
            setLoading(false);
        }
    };

    const isRecommended = (event) => {
        if (!user?.interests || user.interests.length === 0) return false;
        return user.interests.some(interest =>
            event.genre === interest ||
            event.category === interest ||
            event.language === interest
        );
    };

    return (
        <>
            <Navbar />
            <div className="dashboard-container">
                <div className="dashboard-header">
                    <h1>⭐ Saved Events</h1>
                    <p className="dashboard-subtitle">Your bookmarked events</p>
                </div>

                {loading && (
                    <div className="loading-container">
                        <div className="spinner"></div>
                        <p>Loading saved events...</p>
                    </div>
                )}

                {error && (
                    <div className="error-container">
                        <p>{error}</p>
                        <button className="btn-primary" onClick={fetchSavedEvents}>
                            Retry
                        </button>
                    </div>
                )}

                {!loading && !error && events.length === 0 && (
                    <div className="empty-state">
                        <div className="empty-icon">⭐</div>
                        <h2>No Saved Events</h2>
                        <p>You haven't saved any events yet.</p>
                        <p className="empty-hint">Browse events and click the star icon to save them!</p>
                    </div>
                )}

                {!loading && !error && events.length > 0 && (
                    <>
                        <div className="results-count">
                            {events.length} saved event{events.length !== 1 ? 's' : ''}
                        </div>
                        <div className="events-grid">
                            {events.map(event => (
                                <EventCard
                                    key={event.id}
                                    event={event}
                                    isRecommended={isRecommended(event)}
                                />
                            ))}
                        </div>
                    </>
                )}
            </div>
        </>
    );
}
