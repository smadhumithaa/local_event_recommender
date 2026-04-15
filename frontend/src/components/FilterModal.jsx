import React, { useState } from 'react';
import './FilterModal.css';
import { XIcon, FilterIcon } from './Icons';

export default function FilterModal({ isOpen, onClose, filters, onApply }) {
    if (!isOpen) return null;

    const [localFilters, setLocalFilters] = useState(filters);

    const handleFilterChange = (key, value) => {
        setLocalFilters(prev => ({ ...prev, [key]: value }));
    };

    const clearAll = () => {
        const clearedFilters = {
            genre: '',
            category: '',
            language: '',
            date: 'all'
        };
        setLocalFilters(clearedFilters);
        // FIX: Apply cleared filters immediately
        onApply(clearedFilters);
        onClose();
    };

    const handleApply = () => {
        onApply(localFilters);
        onClose();
    };

    return (
        <div className="filter-modal-overlay" onClick={onClose}>
            <div className="filter-modal-content" onClick={e => e.stopPropagation()}>
                <div className="filter-modal-header">
                    <h2><FilterIcon size={20} /> Filters</h2>
                    <button className="close-btn" onClick={onClose}>
                        <XIcon size={24} />
                    </button>
                </div>

                <div className="filter-modal-body">
                    {/* Date Filter */}
                    <div className="filter-group">
                        <label>Date</label>
                        <select
                            value={localFilters.date}
                            onChange={(e) => handleFilterChange('date', e.target.value)}
                        >
                            <option value="all">Any Date</option>
                            <option value="today">Today</option>
                            <option value="tomorrow">Tomorrow</option>
                            <option value="weekend">This Weekend</option>
                            <option value="week">This Week</option>
                            <option value="month">This Month</option>
                        </select>
                    </div>

                    {/* Genre Filter */}
                    <div className="filter-group">
                        <label>Genre</label>
                        <select
                            value={localFilters.genre}
                            onChange={(e) => handleFilterChange('genre', e.target.value)}
                        >
                            <option value="">All Genres</option>
                            <option value="Music">Music</option>
                            <option value="Tech">Tech</option>
                            <option value="Sports">Sports</option>
                            <option value="Arts">Arts</option>
                            <option value="Comedy">Comedy</option>
                            <option value="Education">Education</option>
                            <option value="Business">Business</option>
                        </select>
                    </div>

                    {/* Category Filter */}
                    <div className="filter-group">
                        <label>Category</label>
                        <select
                            value={localFilters.category}
                            onChange={(e) => handleFilterChange('category', e.target.value)}
                        >
                            <option value="">All Categories</option>
                            <option value="Workshop">Workshop</option>
                            <option value="Concert">Concert</option>
                            <option value="Meetup">Meetup</option>
                            <option value="Festival">Festival</option>
                        </select>
                    </div>
                </div>

                <div className="filter-modal-footer">
                    <button className="btn-secondary" onClick={clearAll}>Clear All</button>
                    <button className="btn-primary" onClick={handleApply}>Apply Filters</button>
                </div>
            </div>
        </div>
    );
}
