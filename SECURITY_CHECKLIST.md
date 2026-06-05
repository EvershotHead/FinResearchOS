# Security Checklist

## Secret Management

- [x] .env not committed to repository
- [x] .env.example contains only variable names
- [x] API keys not hardcoded in source
- [x] Secret masking in all outputs
- [x] Logs do not contain API keys

## Authentication & Authorization

- [x] Single-user mode by default
- [x] Role-based permission model (admin/researcher/viewer)
- [x] API key management (masked display)

## Data Safety

- [x] SQL read-only for AI tools
- [x] No arbitrary code execution
- [x] File upload size limits
- [x] File extension allowlist
- [x] No path traversal

## Network Security

- [x] CORS configured (not wildcard in production)
- [x] Security headers (X-Content-Type-Options, X-Frame-Options)
- [x] Rate limiting (configurable)
- [x] Request ID tracking

## AI Safety

- [x] Prompt injection defense
- [x] RAG content treated as untrusted
- [x] No investment advice in AI output
- [x] Risk disclaimer in all analysis
- [x] Tool calling audit trail

## Backup & Recovery

- [x] Backup system implemented
- [x] Backup verification
- [x] Config backup
- [x] Workspace backup

## Production Hardening

- [x] DEBUG=false in production
- [x] Health checks (liveness/readiness)
- [x] Structured logging
- [x] Error tracking
- [x] Audit logs
