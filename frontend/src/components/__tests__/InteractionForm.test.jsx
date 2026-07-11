import { render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import InteractionForm from '../InteractionForm';
import formReducer from '../../features/form/formSlice';
import { vi } from 'vitest';

const createTestStore = (initialState) =>
  configureStore({
    reducer: { form: formReducer },
    preloadedState: {
      form: {
        fields: initialState || {},
        changedFields: [],
        previousFields: {}
      }
    }
  });

describe('InteractionForm', () => {
  it('renders all form fields as disabled', () => {
    const store = createTestStore({
      hcp_name: 'Dr. Test',
      date: '2023-10-25',
      product: 'TestProduct',
      sentiment: 'positive',
      brochures_shared: true,
      transcript: 'Test transcript'
    });
    
    render(
      <Provider store={store}>
        <InteractionForm />
      </Provider>
    );
    
    const textInputs = screen.getAllByRole('textbox');
    textInputs.forEach(input => {
      expect(input).toBeDisabled();
    });
    
    const checkbox = screen.getByRole('checkbox');
    expect(checkbox).toBeDisabled();
    
    const select = screen.getByRole('combobox');
    expect(select).toBeDisabled();
  });

  it('displays values from Redux store', () => {
    const store = createTestStore({
      hcp_name: 'Dr. Testing',
    });
    
    render(
      <Provider store={store}>
        <InteractionForm />
      </Provider>
    );
    
    expect(screen.getByDisplayValue('Dr. Testing')).toBeInTheDocument();
  });
});
