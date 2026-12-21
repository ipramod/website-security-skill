---
name: secure-auth
description: Implement or review login, registration, logout, password reset, email verification, MFA, social login, user roles, invitations and session cookies. Use when adding accounts, changing permissions or integrating a hosted identity provider in a website or web app.
---

# Sign-in, recovery and permissions

Find where the app signs the user in, creates the session and checks permissions. For an invitation, check that the person sending it still has permission to invite members to that workspace.

## Follow the requested flow

- **New login** — Reuse the site's maintained auth library or provider. Use its password storage, MFA and session APIs. Keep privileged identity operations on the server. Limit repeated attempts at the service layer with recovery paths that avoid permanently locking out other users.
- **Sign-in and role changes** — Renew the session on authentication or elevated privilege. Set Secure and HttpOnly for session cookies over HTTPS. Use the narrowest workable cookie domain, path and SameSite setting. Test external sign-in and embedded flows before tightening defaults. Keep framework CSRF checks for cookie-authorized writes.
- **Password reset** — Return consistent status, body and timing behavior for known and unknown accounts. Generate links using a configured trusted origin and the provider's expiring, single-use reset mechanism. Consume the grant atomically with the password change. Avoid logging reset URLs. Apply the session revocation policy and send a separate notification.
- **OAuth or OIDC** — Use the maintained client library. Register exact callbacks, preserve the initiating session, apply state, PKCE and nonce as appropriate, and verify the expected issuer and audience. Link an identity only after proving ownership of the target account. Restrict return destinations.
- **Invitations and account changes** — Bind the invite to the intended organization, recipient and allowed role. Check the inviting user's current authority at the required points. For sensitive account changes, require recent verification. Preserve account recovery during a provider migration.
- **Logout and removal** — End the application session, clear private caches and distinguish local logout from provider logout. Recheck active membership before future private reads and writes, including queued deliveries.

## Test what changes after a reset or role change

For password reset, use a test mailbox and a fake clock. Check that an existing user can complete one reset. A reused, expired or superseded link must not modify credentials. Check that a nonexistent account receives the same public response. Include an existing session to verify the project's revocation policy.

For role changes, test an owner, a member and a former member. Check the resulting database records. The server must refuse a disallowed action even when the UI hides its button.

Implement only requested local work. For reviews, propose changes for approval. Use test identities, keep tokens out of output and never contact a live identity provider. Report what was tested and any provider policies still requiring confirmation.

See [OWASP account recovery guidance](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html).
