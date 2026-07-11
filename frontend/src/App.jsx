import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { v4 as uuidv4 } from 'uuid';
import Layout from './components/Layout';
import InteractionForm from './components/InteractionForm';
import ChatPanel from './components/ChatPanel';
import { setSessionId, addUserMessage, addAgentMessage, setLoading } from './features/chat/chatSlice';
import { updateFormState, selectFormFields } from './features/form/formSlice';
import { useSendMessageMutation } from './services/api';
import './App.css';

function App() {
  const dispatch = useDispatch();
  const { messages, isLoading, sessionId } = useSelector((state) => state.chat);
  const currentFormState = useSelector(selectFormFields);
  const [sendMessageMutation] = useSendMessageMutation();

  useEffect(() => {
    // Generate unique session ID on mount if not exists
    if (!sessionId) {
      dispatch(setSessionId(uuidv4()));
    }
  }, [sessionId, dispatch]);

  const handleSendMessage = async (messageText) => {
    // 1. Add user message
    dispatch(addUserMessage(messageText));
    dispatch(setLoading(true));

    try {
      // 2. Call API
      const result = await sendMessageMutation({
        message: messageText,
        sessionId: sessionId,
        formState: currentFormState
      }).unwrap();

      // 3. On success, update form state and add agent reply
      dispatch(updateFormState(result.form_state));
      dispatch(addAgentMessage({
        reply: result.reply,
        toolsCalled: result.tools_called
      }));

    } catch (error) {
      console.error("API Error:", error);
      dispatch(addAgentMessage({
        reply: "Sorry, I encountered an error communicating with the server. Please try again.",
        toolsCalled: []
      }));
    } finally {
      dispatch(setLoading(false));
    }
  };

  return (
    <div className="app-root">
      <Layout 
        formPanel={<InteractionForm />}
        chatPanel={
          <ChatPanel 
            messages={messages} 
            isLoading={isLoading} 
            onSendMessage={handleSendMessage} 
          />
        }
      />
    </div>
  );
}

export default App;
