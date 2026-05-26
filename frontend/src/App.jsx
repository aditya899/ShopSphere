import React, { useState, useRef, useEffect, useCallback, useMemo } from 'react';
import axios from 'axios';
import { FiSend, FiMenu, FiX, FiRefreshCw } from 'react-icons/fi';
import AgentSelector from './components/AgentSelector';
import MessageBubble from './components/MessageBubble';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const AGENT_LABELS = {
  basic: 'Basic',
  deep: 'Deep Search',
  orchestrator: 'Smart Router',
};

function makeWelcome(agentId) {
  const name = AGENT_LABELS[agentId] || agentId;
  return {
    id: `welcome-${agentId}`,
    type: 'bot',
    content: `Welcome to ShopSphere. How can I help you today?`,
    timestamp: new Date(),
    agent: 'system',
  };
}

const QUICK_ACTIONS = [
  { label: 'Find shoes', query: 'Search for running shoes under $150', icon: '👟' },
  { label: 'Track order', query: 'Track order CC-4821 with email john@example.com', icon: '📦' },
  { label: 'Apply coupon', query: 'Apply coupon SUMMER20 to $200 cart', icon: '🎟️' },
  { label: 'Store hours', query: 'What are the store hours for New York?', icon: '🕐' },
];

const INITIAL_HISTORIES = {
  basic: [makeWelcome('basic')],
  deep: [makeWelcome('deep')],
  orchestrator: [makeWelcome('orchestrator')],
};

function App() {
  const [chatHistories, setChatHistories] = useState(INITIAL_HISTORIES);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [agentMode, setAgentMode] = useState('orchestrator');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [lastFailedQuery, setLastFailedQuery] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const messages = chatHistories[agentMode] || [makeWelcome(agentMode)];

  const messageCounts = useMemo(() => {
    const counts = {};
    for (const [id, msgs] of Object.entries(chatHistories)) {
      counts[id] = msgs.filter((m) => m.type === 'user').length;
    }
    return counts;
  }, [chatHistories]);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  useEffect(() => {
    inputRef.current?.focus();
  }, [agentMode]);

  const setMessages = useCallback(
    (updater) => {
      setChatHistories((prev) => ({
        ...prev,
        [agentMode]: typeof updater === 'function' ? updater(prev[agentMode] || []) : updater,
      }));
    },
    [agentMode]
  );

  const handleAgentChange = (newAgent) => {
    if (newAgent === agentMode) return;
    setLastFailedQuery(null);
    setAgentMode(newAgent);

    setChatHistories((prev) => {
      if (!prev[newAgent] || prev[newAgent].length === 0) {
        return { ...prev, [newAgent]: [makeWelcome(newAgent)] };
      }
      return prev;
    });
  };

  const clearChat = (targetAgent) => {
    const agent = targetAgent || agentMode;
    setChatHistories((prev) => ({
      ...prev,
      [agent]: [makeWelcome(agent)],
    }));
    if (agent === agentMode) {
      setLastFailedQuery(null);
    }
  };

  const sendMessage = async (queryOverride) => {
    const query = queryOverride || inputValue.trim();
    if (!query) return;

    const userMessage = {
      id: `user-${Date.now()}`,
      type: 'user',
      content: query,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);
    setLastFailedQuery(null);

    try {
      const response = await axios.post(
        `${API_BASE_URL}/query/${agentMode}`,
        { query },
        { timeout: 30000 }
      );

      const botMessage = {
        id: `bot-${Date.now()}`,
        type: 'bot',
        content: response.data.response,
        timestamp: new Date(),
        agent: response.data.agent_used,
        metadata: response.data.metadata,
        safety_status: response.data.safety_status,
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      const detail = error.response?.data?.detail || error.message;
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          type: 'bot',
          content: `Something went wrong: ${detail}`,
          timestamp: new Date(),
          agent: 'error',
        },
      ]);
      setLastFailedQuery(query);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage();
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside
        className={`${
          sidebarOpen ? 'w-72' : 'w-0'
        } bg-white border-r border-gray-200 overflow-hidden transition-all duration-300 flex flex-col`}
      >
        <div className="p-5 flex-1 overflow-y-auto">
          <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-6">
            ShopSphere
          </h1>

          <AgentSelector
            selectedAgent={agentMode}
            onAgentChange={handleAgentChange}
            messageCounts={messageCounts}
            onClearChat={clearChat}
          />

          {/* Quick Actions */}
          <div className="mt-6">
            <h3 className="font-semibold text-gray-500 text-xs uppercase tracking-wider mb-3">
              Quick Actions
            </h3>
            <div className="space-y-2">
              {QUICK_ACTIONS.map((action) => (
                <button
                  key={action.label}
                  onClick={() => sendMessage(action.query)}
                  disabled={loading}
                  className="w-full text-left p-2.5 bg-gray-50 rounded-lg hover:bg-blue-50 hover:text-blue-700 cursor-pointer text-sm transition-colors disabled:opacity-50 flex items-center gap-2"
                >
                  <span>{action.icon}</span>
                  <span>{action.label}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between shrink-0">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="text-gray-500 hover:text-gray-800 p-1 rounded"
            >
              {sidebarOpen ? <FiX size={20} /> : <FiMenu size={20} />}
            </button>
            <div>
              <h2 className="text-lg font-bold text-gray-800">
                {AGENT_LABELS[agentMode] || agentMode}
              </h2>
              <p className="text-xs text-gray-400">
                {messageCounts[agentMode] || 0} messages
                {loading && <span className="ml-2 text-blue-500">thinking...</span>}
              </p>
            </div>
          </div>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-1">
          {messages.map((message) => (
            <MessageBubble key={message.id} message={message} />
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 rounded-2xl px-5 py-3 shadow-sm">
                <div className="flex items-center gap-1.5">
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" />
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-100" />
                  <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-200" />
                </div>
              </div>
            </div>
          )}

          {lastFailedQuery && !loading && (
            <div className="flex justify-center">
              <button
                onClick={() => sendMessage(lastFailedQuery)}
                className="flex items-center gap-2 text-sm text-blue-600 hover:text-blue-800 bg-blue-50 hover:bg-blue-100 px-4 py-2 rounded-full transition-colors"
              >
                <FiRefreshCw size={14} />
                Retry last message
              </button>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-white border-t border-gray-200 p-3 md:p-4 shrink-0">
          <form onSubmit={handleSubmit} className="flex gap-2 max-w-4xl mx-auto">
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Ask about products, orders, coupons..."
              className="flex-1 px-4 py-3 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm bg-gray-50"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !inputValue.trim()}
              className="bg-blue-600 text-white px-5 py-3 rounded-xl hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2 shrink-0"
            >
              <FiSend size={16} />
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}

export default App;
