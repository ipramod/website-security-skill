---
name: secure-deployment
description: Prepare website hosting, production settings, HTTPS, security headers, content security policy, secrets and CI configuration for deployment. Use when publishing static sites, CMS sites, APIs, containerized services, serverless sites or cloud applications, including Apache, Nginx, CDNs and AWS.
---

# Production settings and response headers

Trace a request from the browser through the CDN and proxy to the application. Identify where TLS ends, which layer sets each header and where the response can be cached. Check whether the host overrides the local configuration.

## Check the hosting setup

- **Static site or hosted builder** — Identify the publish directory. Include only necessary assets and public configuration. Use host-supported response headers and redirect rules. When the plan or provider controls a setting, identify the exact requirement and how the owner can confirm it.
- **CMS or managed PHP** — Check the public document root, media visibility, serving runtime settings, update ownership and backup access. Keep debug output private. Distinguish CLI settings from the web worker's effective configuration.
- **Application behind a proxy** — Trust forwarding information only from the designated proxy. Use the intended host and scheme to generate links. Check redirect loops, request size limits, worker timeouts and whether child routes inherit the header policy.
- **Containers or serverless** — Separate build-time from runtime inputs. Use scoped runtime roles and secret references. Review the final public artifact, the worker identity and preview environments. Keep live data and privileged credentials out of pull-request builds.
- **Cloud storage and databases** — Default sensitive storage to private access. Limit network paths and runtime permissions, protect backups, verify encrypted transport and record recovery evidence. Treat a proposed replacement or data migration as a separate decision.

## Select a policy by response type

| Response | Confirm in a local test or a sanitized capture |
|---|---|
| Public HTML | Correct content type, nosniff, deliberate referrer and framing policy, CSP compatible with required assets and forms |
| Account page or private API | Appropriate private cache policy, intended cookie attributes and origin rules, no unrelated private fields |
| Redirect | Correct canonical destination and no redirect loop or sensitive query values |
| Upload or download | Bounded body size, authorized delivery, intended file type and disposition |
| Error | Generic public message, appropriate headers and a redacted trace for operators |

Introduce restrictive CSP changes in report-only mode when compatibility is uncertain. Confirm enforcement separately. Start HSTS only after verifying HTTPS and renewal. Treat subdomains and preload as separate deployment decisions.

For a configuration change, show the precise file or host control, affected routes, a verification step and rollback. Run trusted local syntax and response tests using fixtures. For review-only work, wait for approval to apply fixes. Never reload a live service, contact a cloud account, rotate credentials or deploy as part of this task.

Distinguish settings confirmed by local tests from those that still need verification at the host or CDN.

See [OWASP HTTP response headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html).
