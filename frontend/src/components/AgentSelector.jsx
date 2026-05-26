import React from 'react';
import { FiTrash2 } from 'react-icons/fi';
import './AgentSelector.css';

const AGENTS = [
  {
    id: 'basic',
    name: 'Basic',
    description: 'Fast, 4 local tools',
    icon: '⚡',
  },
  {
    id: 'deep',
    name: 'Deep Search',
    description: 'Local + web search',
    icon: '🔍',
  },
  {
    id: 'orchestrator',
    name: 'Smart Router',
    description: 'Auto-routes to best agent',
    icon: '🤖',
    recommended: true,
  },
];

function AgentSelector({ onAgentChange, selectedAgent, messageCounts = {}, onClearChat }) {
  return (
    <div className="agent-selector">
      <h3 className="agent-selector-title">Agent Mode</h3>
      <div className="agent-options">
        {AGENTS.map((agent) => {
          const count = messageCounts[agent.id] || 0;
          const isActive = selectedAgent === agent.id;

          return (
            <div key={agent.id} className={`agent-card ${isActive ? 'selected' : ''}`}>
              <button
                className="agent-card-main"
                onClick={() => onAgentChange(agent.id)}
              >
                <span className="agent-option-icon">{agent.icon}</span>
                <div className="agent-option-info">
                  <span className="agent-option-name">
                    {agent.name}
                    {agent.recommended && <span className="rec-dot" />}
                  </span>
                  <span className="agent-option-desc">{agent.description}</span>
                </div>
                <div className="agent-card-right">
                  {isActive && <span className="agent-check">✓</span>}
                  {count > 0 && (
                    <span className="msg-count">{count}</span>
                  )}
                </div>
              </button>

              {/* Per-agent clear button, only if has messages */}
              {count > 0 && (
                <button
                  className="agent-clear-btn"
                  onClick={(e) => {
                    e.stopPropagation();
                    onClearChat(agent.id);
                  }}
                  title={`Clear ${agent.name} chat`}
                >
                  <FiTrash2 size={12} />
                </button>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default AgentSelector;
