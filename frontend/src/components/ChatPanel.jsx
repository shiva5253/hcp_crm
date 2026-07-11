import React, { useRef, useEffect, useState } from 'react';
import './ChatPanel.css';

const ChatPanel = ({ messages, isLoading, onSendMessage }) => {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = () => {
    if (input.trim() && !isLoading) {
      onSendMessage(input);
      setInput('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handlePromptClick = (prompt) => {
    setInput(prompt);
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>AI Assistant</h2>
        <div className={`status-indicator ${isLoading ? 'thinking' : 'idle'}`}>
          <span className="status-dot"></span>
          <span className="status-text">{isLoading ? 'Thinking...' : 'Online'}</span>
        </div>
      </div>

      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">👋</div>
            <h3>How can I help you today?</h3>
            <p>Try logging an interaction by describing it naturally.</p>
            <div className="prompt-suggestions">
              <button 
                className="prompt-btn"
                onClick={() => handlePromptClick("I met with Dr. Smith today to discuss CardioFlow. The sentiment was positive and I shared some brochures.")}
              >
                "I met with Dr. Smith today to discuss CardioFlow..."
              </button>
              <button 
                className="prompt-btn"
                onClick={() => handlePromptClick("Please validate the form.")}
              >
                "Check if the form is valid."
              </button>
              <button 
                className="prompt-btn"
                onClick={() => handlePromptClick("Generate a summary of this interaction.")}
              >
                "Generate a summary."
              </button>
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <div key={msg.id} className={`message-wrapper ${msg.role}`}>
              <div className="message-bubble">
                <p>{msg.content}</p>
              </div>
              {msg.role === 'agent' && msg.toolsCalled && msg.toolsCalled.length > 0 && (
                <div className="tool-badges">
                  {msg.toolsCalled.map((tool, idx) => (
                    <span key={idx} className="tool-badge">
                      🛠 {tool}
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))
        )}
        
        {isLoading && (
          <div className="message-wrapper agent loading-wrapper">
            <div className="message-bubble loading-bubble">
              <span className="loading-dot"></span>
              <span className="loading-dot"></span>
              <span className="loading-dot"></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Describe your interaction..."
          disabled={isLoading}
          rows={1}
        />
        <button 
          className="send-btn" 
          onClick={handleSend} 
          disabled={!input.trim() || isLoading}
          aria-label="Send message"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="22" y1="2" x2="11" y2="13"></line>
            <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
          </svg>
        </button>
      </div>
    </div>
  );
};

export default ChatPanel;
