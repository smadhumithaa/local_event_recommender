import { useNavigate } from 'react-router-dom';
import './EventCard.css';

export default function EventCard({ event, isRecommended = false }) {
    const navigate = useNavigate();

    const formatDate = (dateString, hasTime = false) => {
        const date = new Date(dateString);

        // FIX: Only show time if has_time is true
        if (hasTime) {
            const options = {
                weekday: 'short',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            };
            return date.toLocaleDateString('en-US', options);
        } else {
            // Date only
            const options = {
                weekday: 'short',
                month: 'short',
                day: 'numeric'
            };
            return date.toLocaleDateString('en-US', options);
        }
    };

    const handleClick = () => {
        navigate(`/events/${event.id}`);
    };

    return (
        <div className={`event-card ${isRecommended ? 'recommended' : ''}`} onClick={handleClick}>
            <div className="event-image">
                {event.poster_url ? (
                    <img src={event.poster_url} alt={event.name} />
                ) : (
                    <div className="event-image-placeholder">
                        <span className="placeholder-icon">🎭</span>
                    </div>
                )}

                {event.is_free && (
                    <div className="price-badge free">FREE</div>
                )}
                {!event.is_free && event.price && (
                    <div className="price-badge paid">₹{event.price}</div>
                )}
            </div>

            <div className="event-content">
                <h3 className="event-name">{event.name}</h3>

                <div className="event-meta">
                    <div className="meta-item">
                        <span className="meta-icon">📅</span>
                        <span className="meta-text">
                            {formatDate(event.date, event.has_time)}
                            {!event.has_time && <span className="time-not-specified"> • Time not specified</span>}
                        </span>
                    </div>

                    <div className="meta-item">
                        <span className="meta-icon">📍</span>
                        <span className="meta-text">{event.venue}, {event.city}</span>
                    </div>
                </div>

                <div className="event-tags">
                    <span className="tag genre-tag">{event.genre}</span>
                </div>
            </div>
        </div>
    );
}
