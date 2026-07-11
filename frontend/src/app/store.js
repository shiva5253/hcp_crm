import { configureStore } from '@reduxjs/toolkit';
import formReducer from '../features/form/formSlice';
import chatReducer from '../features/chat/chatSlice';
import { api } from '../services/api';

export const store = configureStore({
  reducer: {
    form: formReducer,
    chat: chatReducer,
    [api.reducerPath]: api.reducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(api.middleware),
});
