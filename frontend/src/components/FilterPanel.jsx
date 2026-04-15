import { useState } from 'react';
import './FilterPanel.css';

const GENRES = ["Music", "Tech", "Sports", "Arts", "Comedy", "Education", "Business"];
const LANGUAGES = ["English", "Tamil", "Hindi", "Malayalam", "Telugu", "Kannada"];
const CATEGORIES = ["Workshop", "Concert", "Meetup", "Festival"];

export default function FilterPanel({ filters, onFilterChange, onClearFilters }) {
    const [showFilters, setShowFilters] = useState(false);

    const handleGenreChange = (genre) => {
        onFilterChange('genre', filters.genre === genre ? null : genre);
    };

    const handleLanguageChange = (language) => {
        onFilterChange('language', filters.language === language ? null : language);
    };

    const handleCategoryChange = (category) => {
        onFilterChange('category', filters.category === category ? null : category);
    };

    const handlePriceChange = (isFree) => {
        onFilterChange('is_free', filters.is_free === isFree ? null : isFree);
    };

    const handleTypeChange = (isOnline) => {
        onFilterChange('is_online', filters.is_online === isOnline ? null : isOnline);
    };

    const hasActiveFilters = Object.values(filters).some(value => value !== null && value !== undefined);

    return (
        <div className="filter-panel">
            <div className="filter-header">
                <button
                    className="filter-toggle-btn"
                    onClick={() => setShowFilters(!showFilters)}
                >
                    <span className="filter-icon">🎛️</span>
                    <span>Filters</span>
                    {hasActiveFilters && <span className="active-indicator">●</span>}
                    <span className={`arrow ${showFilters ? 'up' : 'down'}`}>▼</span>
                </button>

                {hasActiveFilters && (
                    <button className="clear-filters-btn" onClick={onClearFilters}>
                        Clear All
                    </button>
                )}
            </div>

            {showFilters && (
                <div className="filter-content">
                    {/* Genre Filter */}
                    <div className="filter-section">
                        <h4>Genre</h4>
                        <div className="filter-chips">
                            {GENRES.map(genre => (
                                <button
                                    key={genre}
                                    className={`filter-chip ${filters.genre === genre ? 'active' : ''}`}
                                    onClick={() => handleGenreChange(genre)}
                                >
                                    {genre}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Language Filter */}
                    <div className="filter-section">
                        <h4>Language</h4>
                        <div className="filter-chips">
                            {LANGUAGES.map(language => (
                                <button
                                    key={language}
                                    className={`filter-chip ${filters.language === language ? 'active' : ''}`}
                                    onClick={() => handleLanguageChange(language)}
                                >
                                    {language}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Category Filter */}
                    <div className="filter-section">
                        <h4>Event Type</h4>
                        <div className="filter-chips">
                            {CATEGORIES.map(category => (
                                <button
                                    key={category}
                                    className={`filter-chip ${filters.category === category ? 'active' : ''}`}
                                    onClick={() => handleCategoryChange(category)}
                                >
                                    {category}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Price Filter */}
                    <div className="filter-section">
                        <h4>Price</h4>
                        <div className="filter-chips">
                            <button
                                className={`filter-chip ${filters.is_free === true ? 'active' : ''}`}
                                onClick={() => handlePriceChange(true)}
                            >
                                Free
                            </button>
                            <button
                                className={`filter-chip ${filters.is_free === false ? 'active' : ''}`}
                                onClick={() => handlePriceChange(false)}
                            >
                                Paid
                            </button>
                        </div>
                    </div>

                    {/* Online/Offline Filter */}
                    <div className="filter-section">
                        <h4>Event Mode</h4>
                        <div className="filter-chips">
                            <button
                                className={`filter-chip ${filters.is_online === true ? 'active' : ''}`}
                                onClick={() => handleTypeChange(true)}
                            >
                                Online
                            </button>
                            <button
                                className={`filter-chip ${filters.is_online === false ? 'active' : ''}`}
                                onClick={() => handleTypeChange(false)}
                            >
                                Offline
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
