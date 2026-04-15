import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, useParams } from 'react-router-dom';
import Navbar from '../components/Navbar';
import axios from 'axios';
import './CreateEvent.css';

const GENRES = ["Music", "Tech", "Sports", "Arts", "Comedy", "Education", "Business"];
const LANGUAGES = ["English", "Tamil", "Hindi", "Malayalam", "Telugu", "Kannada"];
const CATEGORIES = ["Workshop", "Concert", "Meetup", "Festival"];
const CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune", "Ahmedabad"];

export default function CreateEvent() {
    const { user } = useAuth();
    const navigate = useNavigate();
    const { id } = useParams(); // For edit mode
    const isEditMode = !!id;

    const [formData, setFormData] = useState({
        name: '',
        description: '',
        date: '',
        city: '',
        venue: '',
        language: 'English',
        genre: 'Music',
        category: 'Meetup',
        is_free: true,
        price: '',
        is_online: false,
        organizer_name: user?.sub?.split('@')[0] || '',
        poster_url: ''
    });

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        // Redirect if not organizer
        if (user?.role !== 'organizer' && user?.role !== 'admin') {
            navigate('/');
            return;
        }

        // Fetch event data if editing
        if (isEditMode) {
            fetchEvent();
        }
    }, [user, navigate, isEditMode, id]);

    const fetchEvent = async () => {
        try {
            const response = await axios.get(`/events/${id}`);
            const event = response.data;
            setFormData({
                name: event.name,
                description: event.description,
                date: new Date(event.date).toISOString().slice(0, 16),
                city: event.city,
                venue: event.venue,
                language: event.language,
                genre: event.genre,
                category: event.category,
                is_free: event.is_free,
                price: event.price || '',
                is_online: event.is_online,
                organizer_name: event.organizer_name,
                poster_url: event.poster_url || ''
            });
        } catch (err) {
            console.error('Failed to fetch event:', err);
            setError('Failed to load event details');
        }
    };

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: type === 'checkbox' ? checked : value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            const eventData = {
                ...formData,
                date: new Date(formData.date).toISOString(),
                price: formData.is_free ? null : parseFloat(formData.price)
            };

            if (isEditMode) {
                await axios.put(`/events/${id}`, eventData);
            } else {
                await axios.post('/events/', eventData);
            }

            navigate('/organizer/dashboard');
        } catch (err) {
            console.error('Failed to save event:', err);
            setError(err.response?.data?.message || 'Failed to save event. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <>
            <Navbar />
            <div className="create-event-container">
                <div className="create-event-card">
                    <h1>{isEditMode ? 'Edit Event' : 'Create New Event'}</h1>
                    <p className="create-event-subtitle">
                        {isEditMode ? 'Update your event details' : 'Fill in the details to create your event'}
                    </p>

                    {error && <div className="error-msg">{error}</div>}

                    <form onSubmit={handleSubmit}>
                        {/* Event Name */}
                        <div className="form-group">
                            <label>Event Name *</label>
                            <input
                                type="text"
                                name="name"
                                value={formData.name}
                                onChange={handleChange}
                                required
                                placeholder="Enter event name"
                            />
                        </div>

                        {/* Description */}
                        <div className="form-group">
                            <label>Description *</label>
                            <textarea
                                name="description"
                                value={formData.description}
                                onChange={handleChange}
                                required
                                rows="5"
                                placeholder="Describe your event..."
                            />
                        </div>

                        {/* Date & Time */}
                        <div className="form-row">
                            <div className="form-group">
                                <label>Date & Time *</label>
                                <input
                                    type="datetime-local"
                                    name="date"
                                    value={formData.date}
                                    onChange={handleChange}
                                    required
                                />
                            </div>

                            <div className="form-group">
                                <label>City *</label>
                                <select
                                    name="city"
                                    value={formData.city}
                                    onChange={handleChange}
                                    required
                                >
                                    <option value="">Select City</option>
                                    {CITIES.map(city => (
                                        <option key={city} value={city}>{city}</option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        {/* Venue */}
                        <div className="form-group">
                            <label>Venue *</label>
                            <input
                                type="text"
                                name="venue"
                                value={formData.venue}
                                onChange={handleChange}
                                required
                                placeholder="Enter venue name"
                            />
                        </div>

                        {/* Language, Genre, Category */}
                        <div className="form-row three-col">
                            <div className="form-group">
                                <label>Language *</label>
                                <select
                                    name="language"
                                    value={formData.language}
                                    onChange={handleChange}
                                    required
                                >
                                    {LANGUAGES.map(lang => (
                                        <option key={lang} value={lang}>{lang}</option>
                                    ))}
                                </select>
                            </div>

                            <div className="form-group">
                                <label>Genre *</label>
                                <select
                                    name="genre"
                                    value={formData.genre}
                                    onChange={handleChange}
                                    required
                                >
                                    {GENRES.map(genre => (
                                        <option key={genre} value={genre}>{genre}</option>
                                    ))}
                                </select>
                            </div>

                            <div className="form-group">
                                <label>Category *</label>
                                <select
                                    name="category"
                                    value={formData.category}
                                    onChange={handleChange}
                                    required
                                >
                                    {CATEGORIES.map(cat => (
                                        <option key={cat} value={cat}>{cat}</option>
                                    ))}
                                </select>
                            </div>
                        </div>

                        {/* Price */}
                        <div className="form-group">
                            <label className="checkbox-label">
                                <input
                                    type="checkbox"
                                    name="is_free"
                                    checked={formData.is_free}
                                    onChange={handleChange}
                                />
                                <span>This is a free event</span>
                            </label>
                        </div>

                        {!formData.is_free && (
                            <div className="form-group">
                                <label>Price (₹) *</label>
                                <input
                                    type="number"
                                    name="price"
                                    value={formData.price}
                                    onChange={handleChange}
                                    required={!formData.is_free}
                                    min="0"
                                    step="0.01"
                                    placeholder="Enter price"
                                />
                            </div>
                        )}

                        {/* Online Event */}
                        <div className="form-group">
                            <label className="checkbox-label">
                                <input
                                    type="checkbox"
                                    name="is_online"
                                    checked={formData.is_online}
                                    onChange={handleChange}
                                />
                                <span>This is an online event</span>
                            </label>
                        </div>

                        {/* Organizer Name */}
                        <div className="form-group">
                            <label>Organizer Name *</label>
                            <input
                                type="text"
                                name="organizer_name"
                                value={formData.organizer_name}
                                onChange={handleChange}
                                required
                                placeholder="Your name or organization"
                            />
                        </div>

                        {/* Poster URL */}
                        <div className="form-group">
                            <label>Poster Image URL</label>
                            <input
                                type="url"
                                name="poster_url"
                                value={formData.poster_url}
                                onChange={handleChange}
                                placeholder="https://example.com/poster.jpg"
                            />
                            {formData.poster_url && (
                                <div className="poster-preview">
                                    <img src={formData.poster_url} alt="Poster preview" />
                                </div>
                            )}
                        </div>

                        {/* Actions */}
                        <div className="form-actions">
                            <button
                                type="button"
                                className="btn-secondary"
                                onClick={() => navigate('/organizer/dashboard')}
                            >
                                Cancel
                            </button>
                            <button
                                type="submit"
                                className="btn-primary"
                                disabled={loading}
                            >
                                {loading ? 'Saving...' : (isEditMode ? 'Update Event' : 'Create Event')}
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </>
    );
}
