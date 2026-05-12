import React, { useState, useEffect } from 'react';
import './AgentSelector.css';

const AGENTS = [
  {
    id: 'basic',
    name: 'Basic Agent',
    description: 'Fast & reliable with 4 core tools',
    tools: ['search_products', 'get_order_status', 'apply_coupon', 'get_store_hours'],
    icon: '⚡',
    speed: 'fast',
    recommended: false,
  },
  {
    id: 'deep',
    name: 'Deep Agent',
    description: 'Includes web search for trending products',
    tools: ['search_products', 'get_order_status', 'apply_coupon', 'get_store_hours', 'tavily_search'],
    icon: '🔍',
    speed: 'medium',
    recommended: false,
  },
  {
    id: 'orchestrator',
    name: 'Smart Orchestrator',
    description: 'Automatically routes to best agent',
    tools: ['product_agent', 'order_agent'],
    icon: '🤖',
    speed: 'adaptive',
    recommended: true,
  },
];

function AgentSelector({ onAgentChange, selectedAgent }) {
  const [expanded, setExpanded] = useState(false);
  const [agentDetails, setAgentDetails] = useState(null);

  const handleSelectAgent = (agentId) => {
    onAgentChange(agentId);
    setExpanded(false);
  };

  const selectedAgentObj = AGENTS.find(a => a.id === selectedAgent);

  useEffect(() => {
    setAgentDetails(selectedAgentObj);
  }, [selectedAgent, selectedAgentObj]);

  return (
    <div className="agent-selector-container">
      {/* Current Agent Badge */}
      <div 
        className="agent-badge"
        onClick={() => setExpanded(!expanded)}
      >
        <span className="agent-icon">{selectedAgentObj?.icon}</span>
        <div className="agent-info">
          <div className="agent-name">{selectedAgentObj?.name}</div>
          <div className="agent-speed">
            {selectedAgentObj?.speed === 'fast' && '⚡ Fast'}
            {selectedAgentObj?.speed === 'medium' && '🔄 Medium'}
            {selectedAgentObj?.speed === 'adaptive' && '🎯 Adaptive'}
          </div>
        </div>
        <span className={`expand-icon ${expanded ? 'rotated' : ''}`}>▼</span>
      </div>

      {/* Agent Dropdown */}
      {expanded && (
        <div className="agent-dropdown">
          <div className="dropdown-header">Choose an Agent</div>
          
          {AGENTS.map((agent) => (
            <div
              key={agent.id}
              className={`agent-option ${selectedAgent === agent.id ? 'selected' : ''}`}
              onClick={() => handleSelectAgent(agent.id)}
            >
              <div className="agent-option-header">
                <span className="option-icon">{agent.icon}</span>
                <div className="option-title">
                  <span className="option-name">{agent.name}</span>
                  {agent.recommended && <span className="recommended-badge">Recommended</span>}
                </div>
                {selectedAgent === agent.id && <span className="checkmark">✓</span>}
              </div>
              <p className="option-description">{agent.description}</p>
              
              {/* Tools List */}
              <div className="tools-list">
                {agent.tools.map((tool, idx) => (
                  <span key={idx} className="tool-tag">{tool}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Agent Details Panel */}
      {agentDetails && (
        <div className="agent-details-panel">
          <div className="details-header">Current Agent</div>
          
          <div className="detail-item">
            <span className="detail-label">Tools Available:</span>
            <div className="tools-grid">
              {agentDetails.tools.map((tool, idx) => (
                <div key={idx} className="tool-detail-card">
                  <span className="tool-name">{tool}</span>
                  <span className="tool-usage">Ready</span>
                </div>
              ))}
            </div>
          </div>

          <div className="detail-item">
            <span className="detail-label">Capabilities:</span>
            <ul className="capabilities-list">
              <li>✓ Product Search & Filtering</li>
              <li>✓ Order Tracking</li>
              <li>✓ Discount Application</li>
              <li>✓ Store Information</li>
              {agentDetails.id === 'deep' && <li>✓ Web Search for Trends</li>}
              {agentDetails.id === 'orchestrator' && <li>✓ Intelligent Routing</li>}
            </ul>
          </div>

          {/* Agent Stats */}
          <div className="agent-stats">
            <div className="stat-box">
              <span className="stat-value">{agentDetails.tools.length}</span>
              <span className="stat-label">Tools</span>
            </div>
            <div className="stat-box">
              <span className="stat-value">{agentDetails.speed}</span>
              <span className="stat-label">Speed</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AgentSelector;
