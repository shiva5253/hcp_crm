import React from 'react';
import './Layout.css';

const Layout = ({ formPanel, chatPanel }) => {
  return (
    <div className="layout-container">
      <header className="layout-header">
        <div className="logo-container">
          <span className="logo-icon">✨</span>
          <h1 className="logo-text">HCP Interaction Logger</h1>
        </div>
      </header>
      
      <main className="layout-main">
        <section className="layout-panel form-panel">
          {formPanel}
        </section>
        
        <div className="layout-divider"></div>
        
        <section className="layout-panel chat-panel">
          {chatPanel}
        </section>
      </main>
    </div>
  );
};

export default Layout;
