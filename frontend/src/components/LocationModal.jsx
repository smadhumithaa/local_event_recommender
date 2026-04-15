import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';
import './LocationModal.css';

export default function LocationModal({ isOpen, onClose }) {
    const [location, setLocalLocation] = useState('');
    const [loading, setLoading] = useState(false);
    const { user, updateUser, setLocation: setGlobalLocation, location: contextLocation } = useAuth();

    const cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune", "Ahmedabad"];

    const handleAutoDetect = () => {
        if (!navigator.geolocation) {
            alert("Geolocation is not supported by your browser");
            return;
        }
        setLoading(true);
        navigator.geolocation.getCurrentPosition(async (position) => {
            // Mocking reverse geocoding for now or just setting a generic "Current Location"
            // In real app, call an API like OpenStreetMap or Google Maps
            // For this demo, let's just pick "Bangalore" if coordinates are found to simulate
            // Or we can just store coordinates. Requirement says "City".
            // Let's mock it to "Bangalore" for demo purpose
            setLocalLocation("Bangalore");
            setLoading(false);
        }, (error) => {
            alert("Unable to retrieve your location");
            setLoading(false);
        });
    };

    const handleSave = async () => {
        if (!location) return;
        try {
            if (user) {
                await axios.patch('/users/me', { location });
                updateUser({ location });
            } else {
                setGlobalLocation(location);
                localStorage.setItem('user_location', location);
            }
            if (onClose) onClose();
        } catch (err) {
            console.error("Failed to update location", err);
            // Even if API fails, update local state for better UX?
            // For now, alert
            alert("Failed to save location");
        }
    }

    if (!isOpen) return null;

    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h2>Select Your City</h2>
                <p>To give you the best recommendations, we need to know where you are.</p>

                <div className="location-options">
                    <button className="btn-secondary" onClick={handleAutoDetect} disabled={loading}>
                        {loading ? "Detecting..." : "📍 Detect My Location"}
                    </button>
                    <div className="divider">OR</div>
                    <select value={location} onChange={(e) => setLocalLocation(e.target.value)} className="city-select">
                        <option value="">Select a City</option>
                        {cities.map(city => (
                            <option key={city} value={city}>{city}</option>
                        ))}
                    </select>
                </div>

                <button className="btn-primary" onClick={handleSave} disabled={!location}>
                    Confirm Location
                </button>
            </div>
        </div>
    );
}
