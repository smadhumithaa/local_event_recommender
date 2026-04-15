import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, Link } from 'react-router-dom';
import './Auth.css';

export default function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const { login, user } = useAuth(); // Get user from context
    const navigate = useNavigate();

    // Redirect if already logged in
    if (user) {
        navigate('/');
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        try {
            await login(email, password);
            // Navigation is handled by the component re-render/redirect or here
            navigate('/');
        } catch (err) {
            setError('Invalid credentials. Please try again.');
        }
    };

    return (
        <div className="auth-container">
            <div className="auth-card">
                <h2>Welcome Back</h2>
                <p className="auth-subtitle">Discover local events tailored for you.</p>
                {error && <div className="error-msg">{error}</div>}
                <form onSubmit={handleSubmit} autoComplete="off">
                    <div className="form-group">
                        <label>Email Address</label>
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                            placeholder="Enter email"
                            autoComplete="off"
                            name="email_off"
                        />
                    </div>
                    <div className="form-group">
                        <label>Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                            placeholder="Enter password"
                            autoComplete="new-password"
                            name="password_off"
                        />
                    </div>
                    <button type="submit" className="btn-primary">Sign In</button>
                </form>
                <p className="auth-footer">
                    New here? <Link to="/signup">Create an account</Link>
                </p>
            </div>
        </div>
    );
}
