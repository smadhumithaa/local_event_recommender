import { useState } from 'react';
import './SearchBar.css';

export default function SearchBar({ onSearch }) {
    const [searchQuery, setSearchQuery] = useState('');

    const handleSearch = (e) => {
        const value = e.target.value;
        setSearchQuery(value);

        // Debounce search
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

    return (
        <div className="search-bar">
            <div className="search-input-wrapper">
                <span className="search-icon">🔍</span>
                <input
                    type="text"
                    className="search-input"
                    placeholder="Search events by name or description..."
                    value={searchQuery}
                    onChange={handleSearch}
                />
                {searchQuery && (
                    <button className="clear-btn" onClick={handleClear}>
                        ✕
                    </button>
                )}
            </div>
        </div>
    );
}
