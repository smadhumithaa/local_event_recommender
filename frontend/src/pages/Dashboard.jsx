import { useState, useEffect, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import LocationModal from '../components/LocationModal';
import Navbar from '../components/Navbar';
import EventCard from '../components/EventCard';
import SearchFilterBar from '../components/SearchFilterBar';
import FilterModal from '../components/FilterModal';
import axios from 'axios';
import './Dashboard.css';

export default function Dashboard() {
    const { user, location } = useAuth();
    const [searchParams, setSearchParams] = useSearchParams();
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const lastFetchedParams = useRef(null); // Cache last fetched params/url-string

    // Initialize state from URL params
    // Initialize state from URL params directly to preserve state on back navigation
    const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '');
    const [isFilterModalOpen, setIsFilterModalOpen] = useState(false);
    const [filters, setFilters] = useState({
        genre: searchParams.get('genre') || '',
        language: searchParams.get('language') || '',
        category: searchParams.get('category') || '',
        type: searchParams.get('type') || '', // Ensure type is handled
        price: searchParams.get('price') || '', // Ensure price is handled
        date: searchParams.get('date') || 'all'
    });

    const showLocationModal = !location;

    // Sync state from URL params when they change (e.g. browser back/forward)
    useEffect(() => {
        setSearchQuery(searchParams.get('search') || '');
        setFilters({
            genre: searchParams.get('genre') || '',
            language: searchParams.get('language') || '',
            category: searchParams.get('category') || '',
            type: searchParams.get('type') || '',
            price: searchParams.get('price') || '',
            date: searchParams.get('date') || 'all'
        });
    }, [searchParams]);

    // Use useRef to track if we should fetch (deduplication)
    // We only fetch if params have CHANGED or if it's the first load
    useEffect(() => {
        if (location) {
            // Construct check params
            const currentParamsKey = JSON.stringify({
                location,
                searchQuery,
                filters
            });

            // If identical to last fetch, SKIP
            if (lastFetchedParams.current === currentParamsKey) {
                console.log("Skipping redundant fetch (params identical)");
                return;
            }

            // Update cache and fetch
            lastFetchedParams.current = currentParamsKey;
            fetchEvents();
        }
    }, [location, searchQuery, filters]);

    const fetchEvents = async () => {
        setLoading(true);
        setError('');
        try {
            const params = {
                city: location,
                limit: 50
            };

            if (searchQuery) params.search = searchQuery;
            if (filters.genre) params.genre = filters.genre;
            if (filters.language) params.language = filters.language;
            if (filters.category) params.category = filters.category;
            // Handle Type (Online/Offline) - overrides is_online?
            // "Type" filter in Modal has "online", "offline", "all".
            // Map consistent with backend params
            if (filters.type === 'online') params.is_online = true;
            if (filters.type === 'offline') params.is_online = false;

            // Handle Price
            if (filters.price === 'free') params.is_free = true;
            if (filters.price === 'paid') params.is_free = false; // logic: is_free=false -> paid

            // Handle Dates
            // Backend expects date_from / date_to
            // Map "today", "tomorrow", etc. to dates
            const now = new Date();
            if (filters.date === 'today') {
                params.date_from = now.toISOString();
                const tomorrow = new Date(now); tomorrow.setDate(tomorrow.getDate() + 1); tomorrow.setHours(0, 0, 0, 0);
                params.date_to = tomorrow.toISOString();
            } else if (filters.date === 'tomorrow') {
                const start = new Date(now); start.setDate(start.getDate() + 1); start.setHours(0, 0, 0, 0);
                const end = new Date(start); end.setDate(end.getDate() + 1);
                params.date_from = start.toISOString();
                params.date_to = end.toISOString();
            } else if (filters.date === 'weekend') {
                // simple logic for next weekend
                const day = now.getDay();
                const diff = day === 0 ? 0 : 6 - day; // SATURDAY
                const start = new Date(now); start.setDate(start.getDate() + diff); start.setHours(0, 0, 0, 0);
                const end = new Date(start); end.setDate(end.getDate() + 2); // Monday
                params.date_from = start.toISOString();
                params.date_to = end.toISOString();
            }
            // else 'all' -> backend handles 10-day limit or strict future

            const response = await axios.get('/events/', { params });
            setEvents(response.data);
        } catch (err) {
            console.error('Failed to fetch events:', err);
            setError('Failed to load events. Please try again later.');
        } finally {
            setLoading(false);
        }
    };

    const handleSearch = (query) => {
        setSearchQuery(query);
        // FIX #5: Update URL params
        const newParams = new URLSearchParams(searchParams);
        if (query) {
            newParams.set('search', query);
        } else {
            newParams.delete('search');
        }
        setSearchParams(newParams);
    };

    const applyFilters = (newFilters) => {
        setFilters(newFilters);
        // FIX #5: Update URL params for filter persistence
        const newParams = new URLSearchParams(searchParams);

        // Update all filter params
        Object.entries(newFilters).forEach(([key, value]) => {
            if (value && value !== 'all' && value !== null && value !== '') {
                newParams.set(key, value.toString());
            } else {
                newParams.delete(key);
            }
        });

        setSearchParams(newParams);
        // fetchEvents will trigger via useEffect
    };

    const isRecommended = (event) => {
        if (!user?.interests || user.interests.length === 0) return false;
        // Don't recommend based on language as it's too broad (e.g. English)
        return user.interests.some(interest =>
            event.genre === interest ||
            event.category === interest
        );
    };

    // FIX #2: Remove sorting logic - events are already sorted by date from backend
    const sortedEvents = events;

    return (
        <>
            {!showLocationModal && <Navbar />}

            <div className="dashboard-container">
                {!showLocationModal && (
                    <>
                        <div className="dashboard-header">
                            <h1>Discover Events in {location}</h1>
                            <p className="dashboard-subtitle">Find amazing events happening around you</p>
                        </div>

                        {/* Compact Search/Filter Bar */}
                        <SearchFilterBar
                            onSearch={handleSearch}
                            onFilterChange={() => setIsFilterModalOpen(true)}
                            filters={filters}
                        />

                        {loading && (
                            <div className="loading-container">
                                <div className="spinner"></div>
                                <p>Loading events...</p>
                            </div>
                        )}

                        {error && (
                            <div className="error-container">
                                <p>{error}</p>
                                <button className="btn-primary" onClick={fetchEvents}>
                                    Retry
                                </button>
                            </div>
                        )}

                        {!loading && !error && sortedEvents.length === 0 && (
                            <div className="empty-state">
                                <div className="empty-icon">🎪</div>
                                <h2>No Events Found</h2>
                                <p>We couldn't find any events matching your criteria.</p>
                                <p className="empty-hint">Try adjusting your filters or search query!</p>
                            </div>
                        )}


                        {!loading && !error && sortedEvents.length > 0 && (
                            <>
                                {/* Dynamic Headings Section */}
                                {(() => {
                                    // Check if any filter is applied
                                    const isAnyFilterActive =
                                        searchQuery ||
                                        filters.genre ||
                                        filters.category;

                                    return (
                                        <>
                                            <div className="section-header">
                                                {isAnyFilterActive ? (
                                                    <>
                                                        <h2>🌟 Recommended for You</h2>
                                                        <p>Events matching your interests</p>
                                                    </>
                                                ) : (
                                                    <h2>Events</h2>
                                                )}
                                            </div>

                                            <div className="results-count">
                                                Found {sortedEvents.length} event{sortedEvents.length !== 1 ? 's' : ''}
                                            </div>

                                            <div className="events-grid">
                                                {sortedEvents.map(event => (
                                                    <EventCard
                                                        key={event.id}
                                                        event={event}
                                                        isRecommended={false}
                                                    />
                                                ))}
                                            </div>
                                        </>
                                    );
                                })()}
                            </>
                        )}
                    </>
                )}

                <LocationModal isOpen={showLocationModal} />
                <FilterModal
                    isOpen={isFilterModalOpen}
                    onClose={() => setIsFilterModalOpen(false)}
                    filters={filters}
                    onApply={applyFilters}
                />
            </div>
        </>
    );
}
