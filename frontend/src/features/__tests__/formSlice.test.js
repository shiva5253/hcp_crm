import formReducer, { updateFormState, clearChangedFields, resetForm } from '../formSlice';

describe('formSlice', () => {
  const initialState = {
    fields: {
      hcp_name: '',
      date: '',
      product: '',
      sentiment: '',
      brochures_shared: false,
      transcript: '',
    },
    previousFields: {
      hcp_name: '',
      date: '',
      product: '',
      sentiment: '',
      brochures_shared: false,
      transcript: '',
    },
    changedFields: [],
  };

  it('should handle initial state', () => {
    expect(formReducer(undefined, { type: 'unknown' })).toEqual(initialState);
  });

  it('should handle updateFormState and track changed fields', () => {
    const nextState = formReducer(initialState, updateFormState({
      ...initialState.fields,
      hcp_name: 'Dr. New',
      product: 'NewProd'
    }));
    
    expect(nextState.fields.hcp_name).toEqual('Dr. New');
    expect(nextState.fields.product).toEqual('NewProd');
    expect(nextState.changedFields).toContain('hcp_name');
    expect(nextState.changedFields).toContain('product');
    expect(nextState.changedFields).not.toContain('date');
  });

  it('should handle clearChangedFields', () => {
    const stateWithChanges = {
      ...initialState,
      changedFields: ['hcp_name']
    };
    
    const nextState = formReducer(stateWithChanges, clearChangedFields());
    expect(nextState.changedFields).toEqual([]);
  });

  it('should handle resetForm', () => {
    const stateWithData = {
      fields: { ...initialState.fields, hcp_name: 'Dr. Test' },
      previousFields: { ...initialState.fields },
      changedFields: ['hcp_name']
    };
    
    const nextState = formReducer(stateWithData, resetForm());
    expect(nextState).toEqual(initialState);
  });
});
