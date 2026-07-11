import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { selectFormFields, selectChangedFields, clearChangedFields } from '../features/form/formSlice';
import './InteractionForm.css';

const InteractionForm = () => {
  const dispatch = useDispatch();
  const fields = useSelector(selectFormFields);
  const changedFields = useSelector(selectChangedFields);

  useEffect(() => {
    if (changedFields.length > 0) {
      const timer = setTimeout(() => {
        dispatch(clearChangedFields());
      }, 2000); // clear highlight after 2s
      return () => clearTimeout(timer);
    }
  }, [changedFields, dispatch]);

  const isChanged = (fieldName) => changedFields.includes(fieldName);

  return (
    <div className="interaction-form-container">
      <div className="form-header">
        <h2>Interaction Details</h2>
        <p className="form-subtitle">Fields are auto-populated by the AI assistant.</p>
      </div>

      <div className="form-content">
        {/* HCP Name */}
        <div className={`form-group ${isChanged('hcp_name') ? 'field-changed' : ''}`}>
          <label htmlFor="field-hcp-name">
            <span className="lock-icon">🔒</span> HCP Name
          </label>
          <input
            id="field-hcp-name"
            type="text"
            value={fields.hcp_name || ''}
            disabled
            placeholder="e.g., Dr. Jane Smith"
          />
        </div>

        {/* Date */}
        <div className={`form-group ${isChanged('date') ? 'field-changed' : ''}`}>
          <label htmlFor="field-date">
            <span className="lock-icon">🔒</span> Date
          </label>
          <input
            id="field-date"
            type="text"
            value={fields.date || ''}
            disabled
            placeholder="YYYY-MM-DD"
          />
        </div>

        {/* Product */}
        <div className={`form-group ${isChanged('product') ? 'field-changed' : ''}`}>
          <label htmlFor="field-product">
            <span className="lock-icon">🔒</span> Product
          </label>
          <input
            id="field-product"
            type="text"
            value={fields.product || ''}
            disabled
            placeholder="Product discussed"
          />
        </div>

        {/* Sentiment */}
        <div className={`form-group ${isChanged('sentiment') ? 'field-changed' : ''}`}>
          <label htmlFor="field-sentiment">
            <span className="lock-icon">🔒</span> Sentiment
          </label>
          <select id="field-sentiment" value={fields.sentiment || ''} disabled>
            <option value="" disabled>Select sentiment</option>
            <option value="positive">Positive</option>
            <option value="neutral">Neutral</option>
            <option value="negative">Negative</option>
          </select>
        </div>

        {/* Brochures Shared */}
        <div className={`form-group checkbox-group ${isChanged('brochures_shared') ? 'field-changed' : ''}`}>
          <label htmlFor="field-brochures-shared">
            <span className="lock-icon">🔒</span> Brochures Shared
          </label>
          <div className="checkbox-wrapper">
            <input
              id="field-brochures-shared"
              type="checkbox"
              checked={!!fields.brochures_shared}
              disabled
            />
            <span className="checkbox-custom"></span>
          </div>
        </div>

        {/* Transcript */}
        <div className={`form-group full-width ${isChanged('transcript') ? 'field-changed' : ''}`}>
          <label htmlFor="field-transcript">
            <span className="lock-icon">🔒</span> Transcript Summary
          </label>
          <textarea
            id="field-transcript"
            value={fields.transcript || ''}
            disabled
            placeholder="Generated transcript will appear here..."
            rows={5}
          />
        </div>
      </div>
    </div>
  );
};

export default InteractionForm;
