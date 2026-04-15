import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import './InterestSelection.css';

const INTEREST_CATEGORIES = {
    "Languages": ["English", "Tamil", "Hindi", "Malayalam", "Telugu", "Kannada"],
    "Genres": ["Music", "Tech", "Sports", "Arts", "Comedy", "Education", "Business"],
    "Event Types": ["Workshop", "Concert", "Meetup", "Festival"]
};

export default function InterestSelection() {
    const { user, updateUser } = useAuth();
    const navigate = useNavigate();
    const [selectedInterests, setSelectedInterests] = useState(user?.interests || []);
    const [saving, setSaving] = useState(false);

    const toggleInterest = (interest) => {
        setSelectedInterests(prev =>
            prev.includes(interest)
                ? prev.filter(i => i !== interest)
                : [...prev, interest]
        );
    };

    const handleSave = async () => {
        setSaving(true);
        try {
            await axios.patch('/users/me', { interests: selectedInterests });
            updateUser({ interests: selectedInterests });
            navigate('/');
        } catch (error) {
            console.error("Failed to save interests", error);
            alert("Failed to save interests");
        } finally {
            setSaving(false);
        }
    };

    return (
        <div className="interest-container">
            <div className="interest-card">
                <h1>What are you into?</h1>
                <p className="subtitle">Pick at least 3 interests to get personalized recommendations.</p>

                {Object.entries(INTEREST_CATEGORIES).map(([category, items]) => (
                    <div key={category} className="category-section">
                        <h3>{category}</h3>
                        <div className="chips-grid">
                            {items.map(item => (
                                <button
                                    key={item}
                                    className={`interest-chip ${selectedInterests.includes(item) ? 'selected' : ''}`}
                                    onClick={() => toggleInterest(item)}
                                >
                                    {item}
                                </button>
                            ))}
                        </div>
                    </div>
                ))}

                <button
                    className="btn-primary"
                    onClick={handleSave}
                    disabled={selectedInterests.length < 3 || saving}
                    style={{ marginTop: '2rem' }}
                >
                    {saving ? "Saving..." : "Continue to Dashboard"}
                </button>
            </div>
        </div>
    );
}
