# ShopSphere — Project Context

## What It Is

ShopSphere is an AI-powered e-commerce retail assistant that answers product queries, tracks orders, applies coupons, and performs market research using a multi-agent architecture backed by LLMs.

## Problem It Solves

Retail customer support is repetitive and expensive. ShopSphere automates common shopping interactions (product discovery, order tracking, coupon application) while adding intelligent capabilities like web-sourced market research and trend analysis — without requiring a human agent.

## Target Users

| User | Need |
|------|------|
| Online shoppers | Quick product search, order tracking, coupon help |
| Retail operators | Reduced support costs, 24/7 availability |
| Developers (demo) | Reference implementation of multi-agent guardrailed LLM system |

## Current State

| Phase | Status | Scope |
|-------|--------|-------|
| Phase 1 — Core agents + guardrails | **Complete** | 3 agents, 5 tools, input/output guardrails, session manager, frontend |
| Phase 2 — API integration + hardening | **In progress** | Wiring guardrails into endpoints, `/api/v1/` routes, rate limiting |
| Phase 3 — Enhancement | Planned | Analytics, chat history, admin dashboard, monitoring |
| Phase 4 — Production | Planned | Load testing, security audit, deployment pipeline |

## Key Constraints

| Constraint | Value | Rationale |
|------------|-------|-----------|
| Max input length | 500 characters | Groq context limits + abuse prevention |
| Query timeout | 30 seconds | User experience ceiling |
| Session TTL | 15 minutes | In-memory resource management |
| Max agent iterations | 10 | Prevent infinite tool-calling loops |
| Groq rate limits | Model-dependent | Free tier has RPM/TPM caps |
| Tavily API | Credit-based | Each web search costs API credits |

## Development Environment

| Component | Requirement |
|-----------|-------------|
| Python | 3.10+ |
| Node.js | 18+ |
| Package manager | pip (backend), npm (frontend) |
| Containerization | Docker Compose (backend:8000, frontend:3000) |
| Deployment target | Docker Compose on a cloud VM |
| Database (planned) | PostgreSQL |
| API keys required | `GROQ_API_KEY`, `TAVILY_API_KEY` |
| Team | Solo developer |
| IDE | Cursor |

---

*Last Updated: May 2026*
