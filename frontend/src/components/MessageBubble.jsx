import React from 'react';
import './MessageBubble.css';

function MessageBubble({ message, showTools = true }) {
  const isUser = message.type === 'user';

  return (
    <div className={`message-container ${isUser ? 'user-message' : 'bot-message'}`}>
      {!isUser && <div className="message-avatar">🤖</div>}
      
      <div className="message-content">
        {/* Main message text */}
        <div className={`message-text ${isUser ? 'user-text' : 'bot-text'}`}>
          {message.content}
        </div>

        {/* Tools used (for bot messages) */}
        {!isUser && showTools && message.tools_used && message.tools_used.length > 0 && (
          <div className="tools-used-section">
            <div className="tools-label">🔧 Tools Used:</div>
            <div className="tools-badges">
              {message.tools_used.map((tool, idx) => (
                <span key={idx} className="tool-badge">
                  {tool}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Metadata if available */}
        {message.metadata && Object.keys(message.metadata).length > 0 && (
          <div className="message-metadata">
            {message.metadata.execution_time && (
              <span className="metadata-item">
                ⏱️ {message.metadata.execution_time}ms
              </span>
            )}
            {message.metadata.model && (
              <span className="metadata-item">
                🧠 {message.metadata.model}
              </span>
            )}
          </div>
        )}
      </div>

      {isUser && <div className="message-avatar user-avatar">👤</div>}

      {/* Timestamp */}
      {message.timestamp && (
        <div className="message-timestamp">
          {new Date(message.timestamp).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </div>
      )}
    </div>
  );
}

export default MessageBubble;
