import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';

export const api = createApi({
  reducerPath: 'api',
  baseQuery: fetchBaseQuery({
    baseUrl: 'http://localhost:8000',
    prepareHeaders: (headers) => {
      headers.set('Content-Type', 'application/json');
      return headers;
    },
  }),
  endpoints: (builder) => ({
    sendMessage: builder.mutation({
      query: ({ message, sessionId, formState }) => ({
        url: '/api/chat',
        method: 'POST',
        body: { message, session_id: sessionId, form_state: formState },
      }),
    }),
  }),
});

export const { useSendMessageMutation } = api;
