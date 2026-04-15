import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, Link } from 'react-router-dom';
import './Auth.css';

export default function Signup() {
    const [formData, setFormData] = useState({
        email: '',
        name: '',
        password: '',
        mobile: '',
        role: 'user'
    });
    const [error, setError] = useState('');
    const { signup } = useAuth();
    const navigate = useNavigate();

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        try {
            await signup(formData.email, formData.password, formData.role, formData.mobile, formData.name);
            navigate('/login');
        } catch (err) {
            setError('Signup failed. Email might be already in use.');
        }
    };

    return (
        <div className="auth-container">
            <div className="auth-card">
                <h2>Create Account</h2>
                <p className="auth-subtitle">Join the community.</p>
                {error && <div className="error-msg">{error}</div>}
                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label>Email Address</label>
                        <input
                            name="email"
                            type="email"
                            value={formData.email}
                            onChange={handleChange}
                            required
                        />
                    </div>
                    <div className="form-group">
                        <label>Full Name</label>
                        <input
                            name="name"
                            type="text"
                            value={formData.name}
                            onChange={handleChange}
                            placeholder="Enter your full name"
                        />
                    </div>
                    <div className="form-group">
                        <label>Password</label>
                        <input
                            name="password"
                            type="password"
                            value={formData.password}
                            onChange={handleChange}
                            required
                        />
                    </div>
                    <div className="form-group">
                        <label>Mobile (Optional)</label>
                        <input
                            name="mobile"
                            type="tel"
                            value={formData.mobile}
                            onChange={handleChange}
                        />
                    </div>
                    <div className="form-group">
                        <label>I am a:</label>
                        <div className="role-selector">
                            <label className={`role-option ${formData.role === 'user' ? 'selected' : ''}`}>
                                <input
                                    type="radio"
                                    name="role"
                                    value="user"
                                    checked={formData.role === 'user'}
                                    onChange={handleChange}
                                />
                                User
                            </label>
                            <label className={`role-option ${formData.role === 'organizer' ? 'selected' : ''}`}>
                                <input
                                    type="radio"
                                    name="role"
                                    value="organizer"
                                    checked={formData.role === 'organizer'}
                                    onChange={handleChange}
                                />
                                Organizer
                            </label>
                        </div>
                    </div>
                    <button type="submit" className="btn-primary">Sign Up</button>
                </form>
                <p className="auth-footer">
                    Already have an account? <Link to="/login">Sign In</Link>
                </p>
            </div>
        </div>
    );
}
