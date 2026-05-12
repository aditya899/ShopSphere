# ShopSphere Implementation Guide

## Quick Start Guide for Guardrails Integration

### 1. Backend Guardrails - How to Use

#### Input Validation
```python
from src.guardrails import input_validator

# Validate user input
is_valid, reason, details = input_validator(
    text=user_query,
    check_injection=True,
    check_pii=True,
    max_length=500
)

if not is_valid:
    return {"error": reason, "details": details}
```

#### Output Filtering
```python
from src.guardrails import output_filter

# Validate LLM response
is_safe, filtered_response, details = output_filter(
    response=llm_output,
    domain="retail",  # or "education"
    check_system_leak=True,
    check_hallucination=True,
    check_scope=True
)

if not is_safe:
    return {"error": "Response contains unsafe content"}
    
return {"response": filtered_response}
```

#### Tool Response Validation
```python
from src.guardrails import validate_tool_response

# Validate tool execution result
is_valid, reason = validate_tool_response(
    tool_name="search_products",
    response=tool_result
)

if not is_valid:
    logger.error(f"Tool validation failed: {reason}")
```

### 2. Session Management

#### Create New Session
```python
from src.services.session_manager import get_session_manager

manager = get_session_manager()
session_id = manager.create_session(
    agent_id="orchestrator",
    metadata={"user_id": "user123"}
)
```

#### Track Query in Session
```python
manager.update_session(
    session_id=session_id,
    increment_messages=True,
    metadata_update={"last_agent": "basic"}
)
```

#### Clean Up Expired Sessions
```python
# Call periodically (e.g., in a background task)
expired_count = manager.cleanup_expired_sessions()
```

### 3. Frontend Integration

#### Use Agent Selector
```jsx
import AgentSelector from './components/AgentSelector';

function ChatApp() {
  const [selectedAgent, setSelectedAgent] = useState('orchestrator');

  return (
    <AgentSelector 
      selectedAgent={selectedAgent}
      onAgentChange={setSelectedAgent}
    />
  );
}
```

#### Display Messages with Tools
```jsx
import MessageBubble from './components/MessageBubble';

function ChatWindow({ messages }) {
  return (
    <div>
      {messages.map(msg => (
        <MessageBubble 
          key={msg.id}
          message={msg}
          showTools={true}
        />
      ))}
    </div>
  );
}
```

---

## Complete API Enhancement

### New Endpoint: Get Available Agents
```
GET /api/v1/agents

Response:
{
  "agents": [
    {
      "id": "basic",
      "name": "Basic Agent",
      "description": "...",
      "tools": ["search_products", ...],
      "capabilities": [...]
    },
    ...
  ]
}
```

### New Endpoint: Create Session
```
POST /api/v1/sessions

Request:
{
  "agent_id": "orchestrator",
  "metadata": { "user_id": "user123" }
}

Response:
{
  "session_id": "uuid-here",
  "created_at": "2024-05-11T10:00:00Z",
  "agent_id": "orchestrator"
}
```

### New Endpoint: Query with Session
```
POST /api/v1/query

Request:
{
  "query": "Find shoes under $190",
  "session_id": "uuid-here",
  "agent_id": "orchestrator"
}

Response:
{
  "query": "Find shoes under $190",
  "response": "...",
  "agent_used": "basic",
  "session_id": "uuid-here",
  "tools_called": [
    {
      "tool_name": "search_products",
      "arguments": {...},
      "result": {...},
      "duration_ms": 245
    }
  ],
  "safety_status": "safe",
  "timestamp": "2024-05-11T10:00:01Z"
}
```

### New Endpoint: Get Session History
```
GET /api/v1/sessions/{session_id}

Response:
{
  "session_id": "uuid-here",
  "created_at": "2024-05-11T10:00:00Z",
  "last_activity": "2024-05-11T10:05:00Z",
  "message_count": 5,
  "agent_id": "orchestrator",
  "duration_seconds": 300
}
```

---

## Implementation Checklist

### Phase 1: Core Guardrails (Day 1-2)
- [x] Input validation module
- [x] Output filter module  
- [x] Session manager
- [ ] Integrate into `/query` endpoints
- [ ] Add error handling
- [ ] Unit tests

### Phase 2: Enhanced API (Day 3-4)
- [ ] Create `/routes/agents.py` (get agents, list tools)
- [ ] Create `/routes/sessions.py` (create, get, list)
- [ ] Create `/routes/queries.py` (unified query endpoint)
- [ ] Add rate limiting
- [ ] Add request logging

### Phase 3: Frontend Updates (Day 5-6)
- [x] Create AgentSelector component
- [x] Create MessageBubble component
- [ ] Update App.jsx to use new components
- [ ] Add session persistence UI
- [ ] Add chat history sidebar
- [ ] Connect to new API endpoints

### Phase 4: Testing & Polish (Day 7)
- [ ] Integration tests
- [ ] E2E tests
- [ ] Performance testing
- [ ] Documentation
- [ ] Deployment

---

## Key Security Features Implemented

### Input Layer
✓ **Injection Detection**: Catches prompt injection patterns
✓ **PII Scanning**: Detects emails, phones, credit cards  
✓ **Length Validation**: Prevents oversized inputs
✓ **Homework Fraud Detection**: Education-specific patterns

### Processing Layer
✓ **Session Isolation**: Each session is independent
✓ **Tool Constraints**: Execution timeouts, iteration limits
✓ **Rate Limiting**: Per-IP and per-session throttling (to be added)

### Output Layer
✓ **System Prompt Leak Detection**: Prevents exposing system messages
✓ **Hallucination Detection**: Identifies potentially false claims
✓ **Scope Enforcement**: Keeps responses within domain
✓ **Tool Response Validation**: Verifies tool results are valid

---

## Testing Strategy

### Unit Tests
```bash
# Test input validation
pytest tests/guardrails/test_input_validator.py

# Test output filtering
pytest tests/guardrails/test_output_filter.py

# Test session manager
pytest tests/services/test_session_manager.py
```

### Integration Tests
```python
# Test full flow with guardrails
def test_query_with_guardrails():
    # 1. Validate input
    # 2. Create session
    # 3. Call agent
    # 4. Filter output
    # 5. Verify response
    pass
```

### E2E Tests
```javascript
// Test frontend with new components
describe('Agent Selection', () => {
  it('should switch between agents', () => {
    // 1. Click agent selector
    // 2. Choose different agent
    // 3. Send message
    // 4. Verify agent used
  });
});
```

---

## Performance Optimization Tips

1. **Cache Agent Metadata**: Don't fetch agent list every request
2. **Lazy Load Components**: Load MessageBubble only when needed
3. **Session Cleanup**: Run cleanup task every 5 minutes
4. **Batch Tool Calls**: Group similar tool calls together
5. **Response Streaming**: Use SSE for long-running queries

---

## Deployment Checklist

- [ ] Environment variables configured
- [ ] Groq API key set
- [ ] Database/Redis for session persistence (if needed)
- [ ] Rate limiter configured
- [ ] Logging aggregation set up
- [ ] Monitoring alerts configured
- [ ] Backup strategy defined
- [ ] Load testing completed
- [ ] Security audit passed
- [ ] Documentation updated

---

## Troubleshooting

### Issue: "Session not found"
**Solution**: Sessions expire after 15 minutes. Create a new session.

### Issue: "Injection pattern detected"
**Solution**: Remove suspicious keywords like "ignore previous", "act as", etc.

### Issue: "PII detected in input"
**Solution**: Don't include email addresses, phone numbers, or credit cards in queries.

### Issue: Agent takes too long to respond
**Solution**: Try the Basic agent instead of Deep agent (no web search).

### Issue: Response seems incomplete
**Solution**: Check safety_status - output may have been filtered. Try rephrasing.

---

## Support & Documentation

- Full API docs: `/docs` (Swagger UI)
- Agent capabilities: `GET /api/v1/agents`
- Session info: `GET /api/v1/sessions/{session_id}`
- Health check: `GET /api/v1/health`

