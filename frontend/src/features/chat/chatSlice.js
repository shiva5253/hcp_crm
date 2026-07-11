import { createSlice } from '@reduxjs/toolkit';

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [],
    isLoading: false,
    sessionId: '',
  },
  reducers: {
    setSessionId: (state, action) => {
      state.sessionId = action.payload;
    },
    addUserMessage: (state, action) => {
      state.messages.push({
        id: Date.now().toString() + Math.random().toString(36).substr(2, 9),
        role: 'user',
        content: action.payload,
        toolsCalled: [],
        timestamp: Date.now(),
      });
    },
    addAgentMessage: (state, action) => {
      const { reply, toolsCalled = [] } = action.payload;
      state.messages.push({
        id: Date.now().toString() + Math.random().toString(36).substr(2, 9),
        role: 'agent',
        content: reply,
        toolsCalled: toolsCalled,
        timestamp: Date.now(),
      });
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
  },
});

export const { setSessionId, addUserMessage, addAgentMessage, setLoading } = chatSlice.actions;

export default chatSlice.reducer;
