import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';
import { CalendarIcon, MapPinIcon, UserIcon, StarIcon, ExternalLinkIcon, ArrowLeftIcon, LogoIcon, FilterIcon } from '../components/Icons';
import './EventDetail.css';

export default function EventDetail() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [event, setEvent] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [isSaved, setIsSaved] = useState(false);
    const [saving, setSaving] = useState(false);

    useEffect(() => {
        fetchEvent();
    }, [id]);

    const fetchEvent = async () => {
        setLoading(true);
        setError('');
        try {
            const response = await axios.get(`/events/${id}`);
            setEvent(response.data);

            // Check if user has saved this event
            try {
                const savedResponse = await axios.get('/events/saved/list');
                const isSaved = savedResponse.data.some(e => e.id === id);
                setIsSaved(isSaved);
            } catch (err) {
                console.error("Failed to check saved status", err);
            }
        } catch (err) {
            console.error('Failed to fetch event:', err);
            setError('Failed to load event details.');
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            if (isSaved) {
                await axios.delete(`/events/${id}/save`);
                setIsSaved(false);
            } else {
                await axios.post(`/events/${id}/save`);
                setIsSaved(true);
            }
        } catch (err) {
            console.error('Failed to save event:', err);
            alert('Failed to save event');
        } finally {
            setSaving(false);
        }
    };

    const handleShare = () => {
        const url = window.location.href;
        if (navigator.share) {
            navigator.share({
                title: event.name,
                text: `Check out this event: ${event.name}`,
                url: url
            });
        } else {
            navigator.clipboard.writeText(url);
            alert('Link copied to clipboard!');
        }
    };

    const formatDate = (dateString, hasTime = false) => {
        const date = new Date(dateString);

        let options = {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        };

        if (hasTime) {
            options = {
                ...options,
                hour: '2-digit',
                minute: '2-digit'
            };
        }

        return date.toLocaleDateString('en-US', options);
    };

    if (loading) {
        return (
            <>
                <Navbar />
                <div className="event-detail-container">
                    <div className="loading-container">
                        <div className="spinner"></div>
                        <p>Loading event details...</p>
                    </div>
                </div>
            </>
        );
    }

    if (error || !event) {
        return (
            <>
                <Navbar />
                <div className="event-detail-container">
                    <div className="error-container">
                        <p>{error || 'Event not found'}</p>
                        <button className="btn-primary" onClick={() => navigate(-1)}>
                            Back to Events
                        </button>
                    </div>
                </div>
            </>
        );
    }

    return (
        <>
            <Navbar />
            <div className="event-detail-container">
                <div className="event-detail-hero">
                    {event.poster_url ? (
                        <img src={event.poster_url} alt={event.name} className="hero-image" />
                    ) : (
                        <div className="hero-placeholder">
                            <LogoIcon size={64} color="var(--bms-text-muted)" />
                        </div>
                    )}
                    <div className="hero-overlay">
                        <div className="hero-content">
                            <h1>{event.name}</h1>
                            <div className="hero-meta">
                                <span className="tag">{event.genre}</span>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="event-detail-content">
                    <div className="event-actions">
                        <button
                            className={`btn-save ${isSaved ? 'saved' : ''}`}
                            onClick={handleSave}
                            disabled={saving}
                        >
                            <StarIcon size={18} filled={isSaved} style={{ marginRight: '8px' }} />
                            {isSaved ? 'Saved' : 'Save Event'}
                        </button>
                        <button className="btn-share" onClick={handleShare}>
                            <ExternalLinkIcon size={18} style={{ marginRight: '8px' }} /> Share
                        </button>
                    </div>

                    <div className="event-info-grid">
                        <div className="info-card">
                            <h3><CalendarIcon size={18} style={{ marginRight: '8px', verticalAlign: 'text-bottom' }} /> Date & Time</h3>
                            <p>
                                {formatDate(event.date, event.has_time)}
                                {!event.has_time && <span className="time-not-specified" style={{ fontSize: '0.8em', color: 'var(--bms-text-muted)', display: 'block', marginTop: '4px' }}>Time not specified</span>}
                            </p>
                        </div>

                        <div className="info-card">
                            <h3><MapPinIcon size={18} style={{ marginRight: '8px', verticalAlign: 'text-bottom' }} /> Venue</h3>
                            <p>{event.venue}</p>
                            <p className="location-city">{event.city}</p>
                        </div>

                        <div className="info-card">
                            <h3><StarIcon size={18} style={{ marginRight: '8px', verticalAlign: 'text-bottom' }} /> Genre</h3>
                            <p>{event.genre}</p>
                        </div>

                        <div className="info-card">
                            <h3><ExternalLinkIcon size={18} style={{ marginRight: '8px', verticalAlign: 'text-bottom' }} /> Price</h3>
                            {event.is_free ? (
                                <p className="price-free">FREE</p>
                            ) : event.price ? (
                                <p className="price-paid">₹{event.price}</p>
                            ) : (
                                <p className="price-unknown">Not available</p>
                            )}
                        </div>
                    </div>

                    <div className="event-description">
                        <h2>About This Event</h2>
                        <p>{event.description || 'No description available.'}</p>
                    </div>

                    <div className="event-footer">
                        <button className="btn-secondary" onClick={() => navigate(-1)}>
                            <ArrowLeftIcon size={16} style={{ marginRight: '8px' }} /> Back to Events
                        </button>
                    </div>
                </div>
            </div >
        </>
    );
}
