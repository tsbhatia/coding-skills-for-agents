## FOCUS CHAIN
*Auth module refactor — started 2026-03-06*

- [x] 1. Audit existing auth code for security issues
  ↳ Note: Found 3 issues: weak token expiry, missing CSRF protection, plaintext session IDs.
- [x] 2. Design OAuth 2.0 integration plan
  ↳ Note: Design doc written to docs/oauth-design.md.
- [?] 3. Implement identity provider abstraction
  ↳ Note: The IdP interface requires a decision on whether to support SAML. Cannot proceed without
    a human decision — affects items #4 and #5 which depend on the final interface shape.
- [ ] 4. Add audit logging
- [ ] 5. Write integration tests

---
