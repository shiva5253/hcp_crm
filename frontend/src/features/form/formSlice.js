import { createSlice } from '@reduxjs/toolkit';

const initialFormState = {
  hcp_name: '',
  date: '',
  product: '',
  sentiment: '',
  brochures_shared: false,
  transcript: '',
};

const formSlice = createSlice({
  name: 'form',
  initialState: {
    fields: { ...initialFormState },
    previousFields: { ...initialFormState },
    changedFields: [],
  },
  reducers: {
    updateFormState: (state, action) => {
      const newFields = action.payload;
      const changed = [];
      
      Object.keys(newFields).forEach(key => {
        if (state.fields[key] !== newFields[key]) {
          changed.push(key);
        }
      });
      
      state.previousFields = { ...state.fields };
      state.fields = { ...state.fields, ...newFields };
      state.changedFields = changed;
    },
    clearChangedFields: (state) => {
      state.changedFields = [];
    },
    resetForm: (state) => {
      state.fields = { ...initialFormState };
      state.previousFields = { ...initialFormState };
      state.changedFields = [];
    },
  },
});

export const { updateFormState, clearChangedFields, resetForm } = formSlice.actions;

export const selectFormFields = (state) => state.form.fields;
export const selectChangedFields = (state) => state.form.changedFields;

export default formSlice.reducer;
