import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';
import './Profile.css';

export default function Profile() {
    const { user, updateUser } = useAuth();
    const navigate = useNavigate();
    const [isEditing, setIsEditing] = useState(false);
    const [editedUser, setEditedUser] = useState({
        name: user?.name || '',
        mobile: user?.mobile || ''
    });
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState('');

    const handleEditClick = () => {
        setIsEditing(true);
        setEditedUser({
            name: user?.name || '',
            mobile: user?.mobile || ''
        });
    };

    const handleCancel = () => {
        setIsEditing(false);
        setEditedUser({
            name: user?.name || '',
            mobile: user?.mobile || ''
        });
        setMessage('');
    };

    const handleSaveProfile = async () => {
        setSaving(true);
        setMessage('');
        try {
            const payload = {
                name: editedUser.name,
                mobile: editedUser.mobile
            };

            await axios.patch('/users/me', payload);
            updateUser(payload);
            setMessage('Profile updated successfully!');
            setIsEditing(false);
        } catch (error) {
            console.error("Failed to save profile", error);
            setMessage('Failed to save profile. Please try again.');
        } finally {
            setSaving(false);
        }
    };




    return (
        <>
            <Navbar />
            <div className="profile-container">
                <div className="profile-card">
                    <div className="profile-header">
                        <h1>Your Profile</h1>
                        <p className="profile-subtitle">Manage your personal details and interests</p>
                    </div>

                    <div className="profile-info">
                        <div className="form-group">
                            <label className="info-label">Name:</label>
                            {isEditing ? (
                                <input
                                    type="text"
                                    className="info-input"
                                    value={editedUser.name || ''}
                                    onChange={(e) => setEditedUser({ ...editedUser, name: e.target.value })}
                                    placeholder="Enter your name"
                                />
                            ) : (
                                <span className="info-value">{user?.name || 'Not set'}</span>
                            )}
                        </div>
                        <div className="info-item">
                            <span className="info-label">Email:</span>
                            <span className="info-value">{user?.sub || user?.email}</span>
                        </div>
                        <div className="form-group">
                            <label className="info-label">Mobile:</label>
                            {isEditing ? (
                                <input
                                    type="tel"
                                    className="info-input"
                                    value={editedUser.mobile || ''}
                                    onChange={(e) => setEditedUser({ ...editedUser, mobile: e.target.value })}
                                    placeholder="Enter mobile number"
                                />
                            ) : (
                                <span className="info-value">{user?.mobile || 'Not set'}</span>
                            )}
                        </div>
                        <div className="info-item">
                            <span className="info-label">Location:</span>
                            <span className="info-value">{user?.location || 'Not set'}</span>
                        </div>
                    </div>

                    <div className="profile-actions" style={{ marginBottom: '2rem', borderBottom: '1px solid var(--bms-border)', paddingBottom: '1.5rem' }}>
                        {!isEditing ? (
                            <button className="btn-primary" onClick={handleEditClick}>Edit Profile Details</button>
                        ) : (
                            <div className="edit-actions">
                                <button className="btn-secondary" onClick={handleCancel}>Cancel</button>
                                <button className="btn-primary" onClick={handleSaveProfile} disabled={saving}>
                                    {saving ? "Saving..." : "Save Details"}
                                </button>
                            </div>
                        )}
                    </div>



                    {message && (
                        <div className={`message ${message.includes('success') ? 'success' : 'error'}`}>
                            {message}
                        </div>
                    )}

                    <div className="profile-footer">
                        <button className="btn-secondary" onClick={() => navigate('/')}>Back to Home</button>
                    </div>
                </div>
            </div>


        </>
    );
}
