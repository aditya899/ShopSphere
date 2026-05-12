# ShopSphere Assignment - Gap Analysis & Enhancement Plan

## 📋 Current Status

### ✅ Completed
- **Part A - Basic Agent**: Fully implemented with 4 tools (search_products, get_order_status, apply_coupon, get_store_hours)
- **API Structure**: FastAPI with CORS middleware configured
- **Frontend**: React chat interface with agent mode selector

### ⚠️ In Progress / Incomplete
- **Part B - Deep Agent**: File exists but needs Tavily integration & testing
- **Part C - Multi-Agent Orchestration**: File exists but needs keyword routing & testing

---

## 🚨 CRITICAL GUARDRAILS & MISSING FEATURES

### Backend Guardrails Needed

#### 1. **Input Validation & Injection Prevention**
```python
# MISSING: Input validation layer
- Detect prompt injection patterns
- Validate email format for order queries
- Sanitize product search queries (max 500 chars)
- Block suspicious patterns (delimiters, role-switching)
```

#### 2. **Output Safety Filters**
```python
# MISSING: Output validation
- Prevent hallucinated product data
- Check for leaked system prompts in responses
- Validate tool call results before returning
- Ensure responses stay within scope
```

#### 3. **Rate Limiting & Throttling**
```python
# MISSING: Request rate limiting
- Per-IP rate limiting
- Per-session throttling
- Groq API quota management
- Cost tracking per agent call
```

#### 4. **Session Management**
```python
# MISSING: Session tracking
- Unique session IDs
- Conversation history persistence
- Session timeout (15 min default)
- User context preservation
```

#### 5. **Error Handling & Graceful Degradation**
```python
# MISSING: Comprehensive error handling
- Tool failure recovery
- LLM API failure handling
- Timeout management
- Meaningful error messages to users
```

#### 6. **Logging & Monitoring**
```python
# MISSING: Production logging
- Structured logging (JSON)
- Tool call tracing
- Performance metrics
- Error aggregation
- Audit trail for sensitive operations
```

#### 7. **Tool Configuration & Constraints**
```python
# MISSING: Tool safety bounds
- Max iterations limit per query
- Tool call timeout (30s default)
- Recursive call prevention
- Budget limits for web search
```

---

## 🔧 API Enhancements Required

### New Endpoints Needed

#### 1. **Agent Management**
```
GET /agents
  → List all available agents with metadata

GET /agents/{agent_id}
  → Get agent capabilities and tools

GET /agents/{agent_id}/tools
  → List tools available to specific agent
```

#### 2. **Session Management**
```
POST /sessions
  → Create new chat session
  → Returns: session_id, agent_list, metadata

GET /sessions/{session_id}
  → Get session history and metadata

DELETE /sessions/{session_id}
  → End session and cleanup
```

#### 3. **Query with Enhanced Metadata**
```
POST /query
  → Universal query endpoint with agent selection
  → Input: { query, agent_id, session_id, metadata }
  → Output: { response, agent_used, tools_called, metrics }
```

#### 4. **Tool Inspection**
```
GET /tools
  → List all tools with schemas and descriptions

GET /tools/{tool_name}
  → Get tool details, parameters, constraints
```

#### 5. **Health & Diagnostics**
```
GET /health/detailed
  → Agent health status, Groq API status, etc.

GET /metrics
  → Usage statistics, performance metrics
```

---

## 🎨 Frontend Enhancement - Agent Selector

### Current State
- Single agent selector (dropdown: orchestrator/basic/deep)
- No agent information display
- No tool visibility

### Proposed Enhancement

#### 1. **Agent Selection Panel**
```jsx
Components needed:
- AgentSelector.jsx (sidebar component)
- AgentCard.jsx (display agent info)
- ToolsList.jsx (show available tools)
- AgentCapabilities.jsx (metadata display)
```

#### 2. **Features to Add**
```jsx
✓ Visual agent selection with descriptions
✓ Show available tools per agent
✓ Display agent capabilities
✓ Show execution time & token usage
✓ Tool call visibility in chat
✓ Agent switching within conversation
✓ Session management UI
✓ Chat history sidebar
```

#### 3. **UI Layout**
```
┌─────────────────────────────────────────────────┐
│ Sessions | Agents | Settings                     │
├──────────────┬──────────────────────────────────┤
│              │  ShopSphere Chat                  │
│  Agent List  │  ┌──────────────────────────────┐ │
│  ┌────────┐  │  │ Bot: Welcome to ShopSphere   │ │
│  │Basic   │  │  │ [Tool: search_products]      │ │
│  │Deep    │  │  │ ┌──────────────────────────┐ │ │
│  │Multi   │  │  │ User: Find shoes under $190│ │ │
│  └────────┘  │  │ Bot: Searching...           │ │
│              │  │ [Tool: apply_coupon]        │ │
│  Session     │  │                             │ │
│  ┌────────┐  │  │ Input: ___________________  │ │
│  │Chat 1  │  │  │          [Send]             │ │
│  │Chat 2  │  │  └──────────────────────────┘ │ │
│  └────────┘  │                                │ │
└──────────────┴──────────────────────────────────┘
```

---

## 📊 Implementation Priority

### Phase 1 (Critical - Week 1)
- [ ] Input validation layer with injection detection
- [ ] Output safety filters
- [ ] Session management API
- [ ] Enhanced error handling
- [ ] Basic logging

### Phase 2 (High - Week 2)
- [ ] Rate limiting
- [ ] Agent inspection endpoints
- [ ] Frontend agent selector UI
- [ ] Tool visibility in chat
- [ ] Session persistence

### Phase 3 (Medium - Week 3)
- [ ] Monitoring & metrics
- [ ] Performance optimization
- [ ] Chat history persistence
- [ ] Advanced filtering
- [ ] Analytics dashboard

### Phase 4 (Nice-to-have)
- [ ] A/B testing framework
- [ ] Custom agent creation UI
- [ ] Model selection switcher
- [ ] Cost analytics

---

## 🛡️ Security Considerations

### Threats to Mitigate
1. **Prompt Injection** → Structured templates + input validation
2. **Data Exfiltration** → Output filtering + scope enforcement
3. **Tool Abuse** → Rate limiting + iteration caps
4. **Model Jailbreaking** → System prompt hardening + monitoring
5. **Session Hijacking** → Secure session tokens + timeout

### Guardrail Implementation Pattern
```python
# BEFORE: Vulnerable
result = agent.invoke({"messages": [HumanMessage(content=user_input)]})

# AFTER: Hardened
1. Validate input (injection check, PII scan, length limit)
2. Create isolated session context
3. Invoke agent with safety constraints
4. Validate output (hallucination check, scope verification)
5. Log and audit the operation
6. Return sanitized response
```

---

## 📦 File Structure to Create

```
backend/src/
├── agents/
│   ├── basic_agent.py ✓
│   ├── deep_agent.py (needs completion)
│   ├── multi_agent_orchestrator.py (needs completion)
│   └── agent_registry.py (NEW - agent metadata)
├── guardrails/
│   ├── __init__.py (NEW)
│   ├── input_validator.py (NEW)
│   ├── output_filter.py (NEW)
│   ├── injection_detector.py (NEW)
│   └── constraints.py (NEW)
├── api/
│   ├── main.py (needs enhancement)
│   ├── routes/
│   │   ├── __init__.py (NEW)
│   │   ├── agents.py (NEW)
│   │   ├── sessions.py (NEW)
│   │   ├── queries.py (NEW)
│   │   └── tools.py (NEW)
│   └── models.py (NEW - request/response models)
├── services/
│   ├── __init__.py (NEW)
│   ├── session_manager.py (NEW)
│   ├── rate_limiter.py (NEW)
│   └── logger.py (NEW)
└── config.py (NEW - configuration)

frontend/src/
├── components/
│   ├── Chat.jsx (refactored)
│   ├── AgentSelector.jsx (NEW)
│   ├── AgentCard.jsx (NEW)
│   ├── ToolsList.jsx (NEW)
│   ├── SessionManager.jsx (NEW)
│   └── MessageBubble.jsx (NEW - show tools used)
├── pages/
│   └── ChatPage.jsx (NEW)
├── hooks/
│   ├── useAgent.js (NEW)
│   ├── useSession.js (NEW)
│   └── useChat.js (NEW)
├── services/
│   ├── api.js (NEW)
│   └── sessionService.js (NEW)
├── App.jsx (refactored)
└── App.css (enhanced)
```

---

## 🎯 Key Metrics to Track

1. **Performance**: Query latency, tool execution time
2. **Reliability**: Error rate, timeout rate, hallucination detection
3. **Usage**: Queries per session, agent selection distribution
4. **Safety**: Injection attempts blocked, filtered outputs
5. **Cost**: Tokens used, Groq API calls, agent-wise breakdown

---

## ✅ Testing Strategy

### Unit Tests
- Input validators with injection patterns
- Output filters with hallucination samples
- Tool constraint enforcement

### Integration Tests
- Full query flow per agent
- Session persistence
- Rate limiting
- Error recovery

### E2E Tests
- Complete chat workflows
- Agent switching
- Session management
- Frontend interaction

---

## 📝 Summary of Missing Features

| Feature | Impact | Effort | Status |
|---------|--------|--------|--------|
| Input validation | Critical | Medium | ❌ Missing |
| Output filtering | Critical | Medium | ❌ Missing |
| Session management | High | High | ❌ Missing |
| Rate limiting | High | Low | ❌ Missing |
| Logging/Monitoring | High | Medium | ❌ Missing |
| Agent selector UI | Medium | Medium | ⚠️ Basic |
| Tool visibility | Medium | Low | ❌ Missing |
| Error handling | High | Medium | ⚠️ Partial |
| Performance metrics | Medium | Medium | ❌ Missing |

