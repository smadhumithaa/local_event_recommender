import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { MapPinIcon, UserIcon, LogOutIcon, LogoIcon, ChevronDownIcon, SearchIcon, StarIcon, CheckIcon, SettingsIcon } from './Icons';
import './Navbar.css';

export default function Navbar() {
    const { user, logout, updateUser, location, setLocation } = useAuth();
    const [showLocationDropdown, setShowLocationDropdown] = useState(false);
    const [showUserMenu, setShowUserMenu] = useState(false);
    const [locationSearch, setLocationSearch] = useState('');

    const cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Pune", "Ahmedabad"];

    const filteredCities = cities.filter(city =>
        city.toLowerCase().includes(locationSearch.toLowerCase())
    );

    const handleLocationChange = async (city) => {
        try {
            if (user) {
                await axios.patch('/users/me', { location: city });
                updateUser({ location: city });
            } else {
                setLocation(city);
                localStorage.setItem('user_location', city);
            }
            setShowLocationDropdown(false);
            setLocationSearch('');
        } catch (error) {
            console.error("Failed to update location", error);
            alert("Failed to update location");
        }
    };

    return (
        <nav className="navbar">
            <div className="navbar-container">
                <div className="navbar-left">
                    <Link to="/" className="navbar-logo">
                        <LogoIcon className="logo-icon" size={32} color="var(--bms-red)" />
                        <span className="logo-text">EventHub</span>
                    </Link>

                    {/* Location Selector */}
                    {location && (
                        <div className="location-selector">
                            <button
                                className="location-btn"
                                onClick={() => setShowLocationDropdown(!showLocationDropdown)}
                            >
                                <MapPinIcon className="location-icon" size={18} color="var(--bms-red)" />
                                <span className="location-text">{location}</span>
                                <ChevronDownIcon className="dropdown-arrow" size={14} />
                            </button>

                            {showLocationDropdown && (
                                <div className="location-dropdown">
                                    <div className="dropdown-header">
                                        <div className="search-input-wrapper-small">
                                            <SearchIcon size={14} className="search-icon-small" />
                                            <input
                                                type="text"
                                                className="location-search"
                                                placeholder="Search city..."
                                                value={locationSearch}
                                                onChange={(e) => setLocationSearch(e.target.value)}
                                                onClick={(e) => e.stopPropagation()}
                                            />
                                        </div>
                                    </div>
                                    {filteredCities.map(city => (
                                        <button
                                            key={city}
                                            className={`dropdown-item ${location === city ? 'active' : ''}`}
                                            onClick={() => handleLocationChange(city)}
                                        >
                                            {city}
                                            {location === city && <CheckIcon size={16} />}
                                        </button>
                                    ))}
                                    {filteredCities.length === 0 && (
                                        <div className="dropdown-empty">No cities found</div>
                                    )}
                                </div>
                            )}
                        </div>
                    )}
                </div>

                <div className="navbar-right">
                    {user?.role === 'organizer' || user?.role === 'admin' ? (
                        <Link to="/organizer/dashboard" className="nav-link">My Events</Link>
                    ) : (
                        <>
                            <Link to="/" className="nav-link">Discover</Link>
                            <Link to="/saved" className="nav-link">
                                <StarIcon size={16} style={{ marginRight: '6px', marginBottom: '-2px' }} />
                                Saved
                            </Link>
                        </>
                    )}

                    {/* User Menu */}
                    {user ? (
                        <div className="user-menu">
                            <button
                                className="user-menu-btn"
                                onClick={() => setShowUserMenu(!showUserMenu)}
                            >
                                <UserIcon className="user-icon" size={20} />
                                <span className="user-name">{user.name || user.sub?.split('@')[0]}</span>
                                <ChevronDownIcon className="dropdown-arrow" size={14} />
                            </button>

                            {showUserMenu && (
                                <div className="user-dropdown">
                                    <div className="dropdown-user-info">
                                        <div className="user-email">{user?.sub}</div>
                                        <div className="user-role">{user?.role}</div>
                                    </div>
                                    <div className="dropdown-divider"></div>
                                    <Link to="/profile" className="dropdown-item" onClick={() => setShowUserMenu(false)}>
                                        <SettingsIcon size={16} /> Profile
                                    </Link>
                                    <button className="dropdown-item logout-btn" onClick={logout}>
                                        <LogOutIcon size={16} /> Logout
                                    </button>
                                </div>
                            )}
                        </div>
                    ) : (
                        <Link to="/login" className="btn-primary" style={{ marginLeft: '1rem', textDecoration: 'none', padding: '0.5rem 1rem' }}>
                            Sign In
                        </Link>
                    )}
                </div>
            </div>
        </nav>
    );
}
