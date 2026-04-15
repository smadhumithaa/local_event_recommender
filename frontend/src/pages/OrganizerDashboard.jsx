import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import OrganizerInsights from '../components/OrganizerInsights';  // NEW
import axios from 'axios';
import { PlusIcon, CalendarIcon, EditIcon, ExternalLinkIcon, TrashIcon } from '../components/Icons';
import './OrganizerDashboard.css';

export default function OrganizerDashboard() {
    const { user } = useAuth();
    const navigate = useNavigate();
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        // Redirect if not organizer
        if (user?.role !== 'organizer' && user?.role !== 'admin') {
            navigate('/');
            return;
        }
        fetchMyEvents();
    }, [user, navigate]);

    const fetchMyEvents = async () => {
        setLoading(true);
        setError('');
        try {
            const response = await axios.get('/events/my-events');
            setEvents(response.data);
        } catch (err) {
            console.error('Failed to fetch events:', err);
            setError(err.response?.data?.detail || 'Failed to load your events.');
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (eventId) => {
        if (!confirm('Are you sure you want to delete this event?')) {
            return;
        }

        try {
            await axios.delete(`/events/${eventId}`);
            setEvents(events.filter(e => e.id !== eventId));
        } catch (err) {
            console.error('Failed to delete event:', err);
            alert('Failed to delete event');
        }
    };

    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    return (
        <>
            <Navbar />
            <div className="organizer-container">
                <div className="organizer-header">
                    <div>
                        <h1>My Events</h1>
                        <p className="organizer-subtitle">Manage your events and track performance</p>
                    </div>
                    <button
                        className="btn-primary create-event-btn"
                        onClick={() => navigate('/organizer/create-event')}
                    >
                        <PlusIcon size={18} style={{ marginRight: '8px' }} /> Create New Event
                    </button>
                </div>

                {/* NEW: Insights Panel */}
                <OrganizerInsights />

                {loading && (
                    <div className="loading-container">
                        <div className="spinner"></div>
                        <p>Loading your events...</p>
                    </div>
                )}

                {error && (
                    <div className="error-container">
                        <p>{error}</p>
                        <button className="btn-primary" onClick={fetchMyEvents}>
                            Retry
                        </button>
                    </div>
                )}

                {!loading && !error && events.length === 0 && (
                    <div className="empty-state">
                        <div className="empty-icon">
                            <CalendarIcon size={48} color="var(--bms-text-muted)" />
                        </div>
                        <h2>No Events Yet</h2>
                        <p>You haven't created any events yet.</p>
                        <button
                            className="btn-primary"
                            onClick={() => navigate('/organizer/create-event')}
                        >
                            Create Your First Event
                        </button>
                    </div>
                )}

                {!loading && !error && events.length > 0 && (
                    <div className="events-table">
                        <table>
                            <thead>
                                <tr>
                                    <th>Event Name</th>
                                    <th>Date</th>
                                    <th>Location</th>
                                    <th>Category</th>
                                    <th>Price</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {events.map(event => (
                                    <tr key={event.id}>
                                        <td className="event-name-cell">
                                            <div className="event-name">{event.name}</div>
                                            <div className="event-genre">{event.genre}</div>
                                        </td>
                                        <td>{formatDate(event.date)}</td>
                                        <td>
                                            <div>{event.city}</div>
                                            <div className="venue-text">{event.venue}</div>
                                        </td>
                                        <td>
                                            <span className="category-badge">{event.category}</span>
                                        </td>
                                        <td>
                                            {event.is_free ? (
                                                <span className="price-free">FREE</span>
                                            ) : (
                                                <span className="price-paid">₹{event.price}</span>
                                            )}
                                        </td>
                                        <td className="actions-cell">
                                            <button
                                                className="action-btn edit-btn"
                                                onClick={() => navigate(`/organizer/edit-event/${event.id}`)}
                                                title="Edit Event"
                                            >
                                                <EditIcon size={16} />
                                            </button>
                                            <button
                                                className="action-btn view-btn"
                                                onClick={() => navigate(`/events/${event.id}`)}
                                                title="View Event"
                                            >
                                                <ExternalLinkIcon size={16} />
                                            </button>
                                            <button
                                                className="action-btn delete-btn"
                                                onClick={() => handleDelete(event.id)}
                                                title="Delete Event"
                                            >
                                                <TrashIcon size={16} />
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>
        </>
    );
}
