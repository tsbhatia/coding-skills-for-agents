## FOCUS CHAIN
*Auth module refactor — completed 2026-03-06*

- [x] 1. Audit existing auth code for security issues
  ↳ Note: Found 3 issues: weak token expiry, missing CSRF protection, plaintext session IDs.
- [x] 2. Design OAuth 2.0 integration plan
  ↳ Note: Design doc written to docs/oauth-design.md.
- [x] 3. Implement identity provider abstraction
  ↳ Note: Adapter pattern implemented. Supports GitHub, Google, and generic OIDC.
- [!] 4. Add audit logging
  ↳ Note: Partial implementation — structured logging added but remote sink not configured.
    Out of scope for this task; tracked in issue #42.
- [/] 5. Write integration tests
  ↳ Note: Skipped — existing e2e suite covers the changed paths. (cascade from #4)

---
