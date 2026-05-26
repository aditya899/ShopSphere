# ShopSphere — Assumptions

Assumptions that are **not explicitly validated** but influence design and implementation decisions.

## API & Infrastructure

| # | Assumption | Risk if Wrong | Mitigation |
|---|-----------|---------------|------------|
| 1 | Groq API remains available and pricing stays stable (free tier sufficient for dev/demo) | Breaks all agent functionality | Abstract LLM provider behind factory; swap to OpenAI/Anthropic |
| 2 | Tavily API remains available for web search | Deep Agent loses internet capability | Degrade gracefully to local-only tools |
| 3 | `llama-3.1-8b-instant` model is adequate for shopping assistance quality | Poor response quality, hallucinations | Model is configurable; upgrade to larger model if needed |

## Architecture & Scale

| # | Assumption | Risk if Wrong | Mitigation |
|---|-----------|---------------|------------|
| 4 | Single-user / demo mode — no authentication needed for MVP | Unauthorized access, data leakage | Add auth middleware in Phase 3 |
| 5 | In-memory sessions are acceptable (no persistence required yet) | Data loss on restart, no continuity | PostgreSQL migration planned for Phase 3 |
| 6 | No concurrent multi-user load testing has been done | Unknown failure modes under load | Plan load testing in Phase 4 |
| 7 | 1000 concurrent sessions fits in memory | OOM on constrained hosts | Monitor memory; add eviction or persistence |

## Input & Output

| # | Assumption | Risk if Wrong | Mitigation |
|---|-----------|---------------|------------|
| 8 | 500-character input limit is sufficient for e-commerce queries | Truncates legitimate complex queries | Make limit configurable; raise after usage analysis |
| 9 | 15+ regex injection patterns cover the primary attack surface | Novel injection bypasses detection | Layer with LLM-based classification; update patterns |
| 10 | PII filter (email, phone, SSN, CC) covers the relevant PII types for retail | Other PII types leak (addresses, names) | Expand filter categories as needed |
| 11 | Hallucination scoring threshold is correctly calibrated | False positives block good answers, or hallucinations pass through | Requires test dataset for calibration |

## Deployment & Operations

| # | Assumption | Risk if Wrong | Mitigation |
|---|-----------|---------------|------------|
| 12 | Frontend served separately from backend (CORS enabled) | Cross-origin issues in some environments | Can reverse-proxy through nginx if needed |
| 13 | Docker Compose is sufficient for deployment | Won't scale for production traffic | Migrate to K8s or managed containers when needed |
| 14 | Environment variables (`.env`) are the only config mechanism needed | Config sprawl, secrets management gaps | Move to vault/secrets manager for production |

## Development

| # | Assumption | Risk if Wrong | Mitigation |
|---|-----------|---------------|------------|
| 15 | No tests is acceptable for Phase 1 | Regressions go undetected | Test suite is Phase 2 priority |
| 16 | LangChain/LangGraph APIs are stable across minor versions | Breaking changes on upgrade | Pin dependency versions in `requirements.txt` |

---

*Last Updated: May 2026*
