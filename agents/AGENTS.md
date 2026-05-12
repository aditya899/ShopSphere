# ShopSphere Agents

## Available Agents

### 1. ShopSphere Builder Agent
**Purpose**: Build and enhance ShopSphere features  
**Expertise**: Backend development, API design, agent architecture  
**Tools**: Code generation, testing, documentation  
**Mode**: Autonomous implementation

```
Capabilities:
- Implement new features in Python/FastAPI
- Design and modify LangGraph workflows
- Create and enhance tools
- Write comprehensive tests
- Generate documentation
```

### 2. ShopSphere UI Agent
**Purpose**: Develop frontend components and user experience  
**Expertise**: React, CSS, UX/UI design  
**Tools**: Component creation, styling, integration  
**Mode**: Implementation with validation

```
Capabilities:
- Create React components
- Design responsive layouts
- Implement interactive features
- Style with CSS/Tailwind
- Ensure accessibility
```

### 3. ShopSphere Security Agent
**Purpose**: Implement guardrails and security measures  
**Expertise**: Input/output validation, injection detection, PII handling  
**Tools**: Security validation, testing, audit  
**Mode**: Safety-first implementation

```
Capabilities:
- Design security guardrails
- Detect injection patterns
- Scan for PII/sensitive data
- Validate tool responses
- Create security tests
```

### 4. ShopSphere Integration Agent
**Purpose**: Connect components and manage workflows  
**Expertise**: API integration, session management, data flow  
**Tools**: Integration testing, workflow design, monitoring  
**Mode**: System-level orchestration

```
Capabilities:
- Wire components together
- Manage API contracts
- Design session flows
- Handle error scenarios
- Implement monitoring
```

## Agent Selection Logic

```
User Request → Intent Analysis → Agent Selection
                                 ├─ Feature request → Builder Agent
                                 ├─ UI/UX request → UI Agent
                                 ├─ Security request → Security Agent
                                 └─ Integration request → Integration Agent
```

## Communication Protocol

Agents communicate via:
1. **Task Queue**: Priority-ordered implementation tasks
2. **Memory System**: Shared knowledge and decisions
3. **Documentation**: Specs and requirements
4. **Code Reviews**: Peer validation before merge

## Agent Collaboration Rules

- ✅ Agents can call other agents for help
- ✅ Must document decisions in MEMORY.md
- ✅ Share test results and metrics
- ✅ Follow coding standards (PEP 8, ESLint)
- ⚠️ Critical changes require documentation
- 🔒 Security agent must review sensitive operations

## Recent Agent Actions

- [x] Created guardrails module (Security Agent)
- [x] Built UI components (UI Agent)
- [x] Designed API models (Integration Agent)
- [x] Wrote comprehensive docs (All Agents)

---

**Status**: ✅ Rosetta Initialized  
**Created**: May 12, 2026  
**Last Updated**: May 12, 2026
