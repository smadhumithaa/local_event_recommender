import React, { useState, useEffect } from 'react';
import './InterestsModal.css';
import { XIcon } from './Icons';

export default function InterestsModal({ isOpen, onClose, selectedInterests, onSave, categories, isSaving }) {
    const [localInterests, setLocalInterests] = useState(selectedInterests || []);

    useEffect(() => {
        if (isOpen) {
            setLocalInterests(selectedInterests || []);
        }
    }, [isOpen, selectedInterests]);

    const toggleInterest = (interest) => {
        setLocalInterests(prev =>
            prev.includes(interest)
                ? prev.filter(i => i !== interest)
                : [...prev, interest]
        );
    };

    if (!isOpen) return null;

    return (
        <div className="interests-modal-overlay" onClick={onClose}>
            <div className="interests-modal-content" onClick={e => e.stopPropagation()}>
                <div className="interests-modal-header">
                    <h2>Edit Interests</h2>
                    <button className="close-btn" onClick={onClose} disabled={isSaving}>
                        <XIcon size={24} />
                    </button>
                </div>

                <div className="interests-modal-body">
                    <p className="modal-subtitle">Select interests to personalize your recommendations</p>
                    {Object.entries(categories).map(([category, items]) => (
                        <div key={category} className="modal-category-section">
                            <h3>{category}</h3>
                            <div className="modal-chips-grid">
                                {items.map(item => (
                                    <button
                                        key={item}
                                        className={`modal-interest-chip ${localInterests.includes(item) ? 'selected' : ''}`}
                                        onClick={() => toggleInterest(item)}
                                    >
                                        {item}
                                    </button>
                                ))}
                            </div>
                        </div>
                    ))}
                </div>

                <div className="interests-modal-footer">
                    <button className="btn-secondary" onClick={onClose} disabled={isSaving}>Cancel</button>
                    <button
                        className="btn-primary"
                        onClick={() => onSave(localInterests)}
                        disabled={isSaving}
                    >
                        {isSaving ? "Saving..." : "Save Changes"}
                    </button>
                </div>
            </div>
        </div>
    );
}
