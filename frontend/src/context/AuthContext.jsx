import { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';
import { jwtDecode } from 'jwt-decode';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem('token'));
    const [loading, setLoading] = useState(true);
    const [location, setLocation] = useState(sessionStorage.getItem('user_location') || '');

    axios.defaults.baseURL = 'http://127.0.0.1:8000';

    const fetchUser = async (accessToken) => {
        try {
            const decoded = jwtDecode(accessToken);
            if (decoded.exp * 1000 < Date.now()) {
                logout();
                return null;
            }

            // Set header immediately for this request
            axios.defaults.headers.common['Authorization'] = `Bearer ${accessToken}`;

            try {
                const response = await axios.get('/users/me');
                const userData = response.data;
                const fullUser = { ...decoded, ...userData };
                setUser(fullUser);
                // Location is session-based now, don't auto-set from DB on every fetch if session is empty?
                // Requirement: "Ask ... on every login".
                // If we pull from DB, it's not "asking". 
                // However, for UX, if I already set it in this session, keep it.
                // If I am logging in fresh, session is empty -> Ask.
                // Does DB store location? Yes. 
                // "Store the location only for the current session" -> imply we might NOT want to persist to DB or at least not read from it to skip the modal?
                // Let's defer to session: if session has it, use it. If not, wait for modal (which triggers if location is empty).
                if (userData.location && !sessionStorage.getItem('user_location')) {
                    // Logic: If user has saved location but session is empty, do we set it?
                    // "Ask ... on every login". If we set it here, we skip the ask.
                    // So we should NOT set it here if we want to force 'ask'.
                    // BUT, if it's "Ask permission", maybe they just want the modal to show up?
                    // Let's keep location empty in state so Modal triggers.
                    console.log("Session location empty, triggering modal despite DB location");
                } else if (sessionStorage.getItem('user_location')) {
                    setLocation(sessionStorage.getItem('user_location'));
                }

                return fullUser;
            } catch (err) {
                console.error("Failed to fetch user profile", err);
                const partialUser = { ...decoded };
                setUser(partialUser);
                return partialUser;
            }
        } catch (error) {
            logout();
            return null;
        }
    };

    useEffect(() => {
        const initAuth = async () => {
            if (token) {
                // Set header before fetching
                axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
                await fetchUser(token);
            }
            setLoading(false);
        };
        initAuth();
    }, []); // Run only once on mount

    const login = async (email, password) => {
        try {
            const params = new URLSearchParams();
            params.append('username', email);
            params.append('password', password);

            const response = await axios.post('/auth/login', params, {
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded'
                }
            });
            const { access_token } = response.data;

            setToken(access_token);
            localStorage.setItem('token', access_token);

            // Wait for user fetch to complete before returning
            await fetchUser(access_token);

            return true;
        } catch (error) {
            console.error("Login failed", error);
            throw error;
        }
    };

    const signup = async (email, password, role, mobile, name) => {
        try {
            await axios.post('/auth/signup', {
                email, password, role, mobile, name
            });
            // Auto login after signup? Optional, but commonly requested.
            // For now, keep as is (return true implies success, user navigates to login)
            return true;
        } catch (error) {
            console.error("Signup failed", error);
            throw error;
        }
    }

    const logout = () => {
        // Notify backend to invalidate session cache
        if (token) {
            axios.post('/auth/logout').catch(err => console.warn("Logout API failed", err));
        }

        setUser(null);
        setToken(null);
        setLocation(''); // Clear state
        delete axios.defaults.headers.common['Authorization'];
        localStorage.removeItem('token');
        sessionStorage.removeItem('user_location'); // Clear session location
    };

    const updateUser = (userData) => {
        setUser(prev => ({ ...prev, ...userData }));
        if (userData.location) {
            setLocation(userData.location);
            sessionStorage.setItem('user_location', userData.location);
        }
    };

    return (
        <AuthContext.Provider value={{ user, location, login, signup, logout, loading, updateUser, setLocation }}>
            {!loading && children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => useContext(AuthContext);
