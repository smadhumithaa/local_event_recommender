import { useState } from 'react';
import { SearchIcon, FilterIcon, XIcon } from './Icons';
import './SearchFilterBar.css';

const GENRES = ["Music", "Tech", "Sports", "Arts", "Comedy", "Education", "Business"];
const LANGUAGES = ["English", "Tamil", "Hindi", "Malayalam", "Telugu", "Kannada"];
const CATEGORIES = ["Workshop", "Concert", "Meetup", "Festival"];

export default function SearchFilterBar({ onSearch, onFilterChange, filters }) {
    const [searchQuery, setSearchQuery] = useState('');

    const handleSearch = (e) => {
        const value = e.target.value;
        setSearchQuery(value);

        if (handleSearch.timeout) {
            clearTimeout(handleSearch.timeout);
        }

        handleSearch.timeout = setTimeout(() => {
            onSearch(value);
        }, 500);
    };

    const handleClear = () => {
        setSearchQuery('');
        onSearch('');
    };

    const hasActiveFilters = Object.values(filters).some(value => value !== null && value !== undefined && value !== 'all' && value !== '');

    return (
        <div className="search-filter-bar">
            <div className="search-filter-container">
                {/* Search Input */}
                <div className="search-input-wrapper">
                    <SearchIcon className="search-icon" size={18} />
                    <input
                        type="text"
                        className="search-input-compact"
                        placeholder="Search events..."
                        value={searchQuery}
                        onChange={handleSearch}
                    />
                    {searchQuery && (
                        <button className="clear-btn" onClick={handleClear}>
                            <XIcon size={16} />
                        </button>
                    )}
                </div>

                {/* Filter Trigger */}
                <button
                    className={`filter-toggle-btn ${hasActiveFilters ? 'active' : ''}`}
                    onClick={() => onFilterChange()}
                >
                    <FilterIcon size={16} />
                    <span>Filters</span>
                    {hasActiveFilters && <span className="filter-count">
                        {Object.values(filters).filter(v => v !== null && v !== undefined && v !== 'all' && v !== '').length}
                    </span>}
                </button>
            </div>
        </div>
    );
}
