import React from 'react';
import ReactMarkdown from 'react-markdown';
import './MessageBubble.css';

function formatTime(ts) {
  if (!ts) return null;
  const d = new Date(ts);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function MessageBubble({ message }) {
  const isUser = message.type === 'user';
  const isError = message.agent === 'error';
  const time = formatTime(message.timestamp);

  return (
    <div className={`message-container ${isUser ? 'user-message' : 'bot-message'}`}>
      {!isUser && (
        <div className={`message-avatar ${isError ? 'error-avatar' : ''}`}>
          {isError ? '!' : '✦'}
        </div>
      )}

      <div className="message-content">
        <div
          className={`message-text ${
            isUser ? 'user-text' : isError ? 'error-text' : 'bot-text'
          }`}
        >
          {isUser ? (
            message.content
          ) : (
            <ReactMarkdown
              components={{
                p: ({ children }) => <p className="mb-1 last:mb-0">{children}</p>,
                ul: ({ children }) => <ul className="list-disc ml-4 mb-1">{children}</ul>,
                ol: ({ children }) => <ol className="list-decimal ml-4 mb-1">{children}</ol>,
                li: ({ children }) => <li className="mb-0.5">{children}</li>,
                strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
                code: ({ children }) => (
                  <code className="bg-gray-100 text-gray-800 px-1 py-0.5 rounded text-xs font-mono">
                    {children}
                  </code>
                ),
              }}
            >
              {message.content}
            </ReactMarkdown>
          )}
        </div>

        {/* Footer: timestamp + metadata */}
        <div className={`message-footer ${isUser ? 'user-footer' : ''}`}>
          {time && <span className="message-time">{time}</span>}
          {!isUser && message.agent && message.agent !== 'system' && (
            <>
              <span className="agent-badge-dot" />
              {message.metadata?.cached && (
                <span className="metadata-item cached-badge">cached</span>
              )}
              {message.safety_status === 'filtered' && (
                <span className="metadata-item filtered-badge">filtered</span>
              )}
            </>
          )}
        </div>
      </div>

      {isUser && <div className="message-avatar user-avatar">You</div>}
    </div>
  );
}

export default MessageBubble;
