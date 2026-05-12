import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { FiSend, FiMenu, FiX } from 'react-icons/fi';
import './App.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      content: 'Welcome to ShopSphere! I\'m your intelligent retail assistant. How can I help you today?',
      timestamp: new Date(),
      agent: 'system',
    },
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [agentMode, setAgentMode] = useState('orchestrator');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);

    try {
      // Call appropriate agent endpoint
      const endpoint = `/query/${agentMode}`;
      const response = await axios.post(`${API_BASE_URL}${endpoint}`, {
        query: inputValue,
        use_web_search: agentMode === 'deep',
      });

      // Add bot response
      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: response.data.response,
        timestamp: new Date(),
        agent: response.data.agent_type,
        metadata: response.data.metadata,
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      // Add error message
      const errorMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: `Error: ${error.response?.data?.detail || error.message}`,
        timestamp: new Date(),
        agent: 'error',
      };

      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const AgentButton = ({ mode, label, description }) => (
    <button
      onClick={() => setAgentMode(mode)}
      className={`w-full text-left p-3 rounded-lg transition-all ${
        agentMode === mode
          ? 'bg-blue-600 text-white shadow-lg'
          : 'bg-gray-100 hover:bg-gray-200 text-gray-800'
      }`}
    >
      <div className="font-semibold text-sm">{label}</div>
      <div className="text-xs opacity-70 mt-1">{description}</div>
    </button>
  );

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <div
        className={`${
          sidebarOpen ? 'w-64' : 'w-0'
        } bg-white border-r border-gray-200 overflow-hidden transition-all duration-300 shadow-lg`}
      >
        <div className="p-4">
          <h1 className="text-2xl font-bold text-blue-600 mb-6">ShopSphere</h1>

          <div className="space-y-2 mb-6">
            <h3 className="font-semibold text-gray-700 text-sm">Agent Mode</h3>
            <AgentButton
              mode="basic"
              label="Basic"
              description="Local tools only"
            />
            <AgentButton
              mode="deep"
              label="Deep"
              description="With web search"
            />
            <AgentButton
              mode="orchestrator"
              label="Orchestrator"
              description="Auto-routing"
            />
          </div>

          <div className="border-t pt-4">
            <h3 className="font-semibold text-gray-700 text-sm mb-3">
              Quick Actions
            </h3>
            <div className="space-y-2 text-xs">
              <div
                onClick={() => setInputValue('Search for running shoes under $150')}
                className="p-2 bg-gray-100 rounded hover:bg-gray-200 cursor-pointer"
              >
                🛍️ Find shoes
              </div>
              <div
                onClick={() =>
                  setInputValue(
                    'Track order CC-4821 with email john@example.com'
                  )
                }
                className="p-2 bg-gray-100 rounded hover:bg-gray-200 cursor-pointer"
              >
                📦 Track order
              </div>
              <div
                onClick={() => setInputValue('Apply coupon SUMMER20 to $200 cart')}
                className="p-2 bg-gray-100 rounded hover:bg-gray-200 cursor-pointer"
              >
                🎟️ Apply coupon
              </div>
              <div
                onClick={() => setInputValue('What are trending sneakers?')}
                className="p-2 bg-gray-100 rounded hover:bg-gray-200 cursor-pointer"
              >
                📈 Trending items
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 p-4 flex items-center justify-between shadow">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="text-gray-600 hover:text-gray-900"
            >
              {sidebarOpen ? <FiX size={24} /> : <FiMenu size={24} />}
            </button>
            <div>
              <h2 className="text-xl font-bold text-gray-800">ShopSphere</h2>
              <p className="text-xs text-gray-500">
                Agent Mode: <span className="font-semibold capitalize">{agentMode}</span>
              </p>
            </div>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-md lg:max-w-2xl rounded-lg p-4 ${
                  message.type === 'user'
                    ? 'bg-blue-600 text-white'
                    : message.agent === 'error'
                    ? 'bg-red-100 text-red-800'
                    : 'bg-gray-200 text-gray-800'
                }`}
              >
                <p className="text-sm">{message.content}</p>
                {message.agent && message.type === 'bot' && (
                  <div className="text-xs opacity-70 mt-2">
                    Agent: <span className="font-semibold">{message.agent}</span>
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-200 text-gray-800 rounded-lg p-4">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce delay-100"></div>
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce delay-200"></div>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-white border-t border-gray-200 p-4">
          <form onSubmit={sendMessage} className="flex gap-3">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Ask me anything... (search, orders, coupons, trends)"
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading}
              className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition-colors flex items-center gap-2"
            >
              <FiSend size={20} />
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default App;
