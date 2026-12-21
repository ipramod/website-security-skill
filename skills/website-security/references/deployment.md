# Apache, Nginx and AWS

Draw the actual request path from the supplied configuration. Record which layer terminates TLS, rewrites the host, sets headers, authenticates the request and owns caching. Mark each live setting unknown unless current evidence is available. Never access a cloud account or apply a plan during this review.

## Web servers

Choose one owner per response header. Verify the final result after all layers. These fragments are examples for an existing site. Keep the rest of its policy in place.

```apache
# Inside the applicable Apache Directory block
Options -Indexes

# In a virtual host with mod_headers, if Apache owns these headers
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
```

Check both Apache header tables when the upstream application already sends a header. Duplicate or conflicting policies need reconciliation. Confirm the intended virtual host, document root, permitted overrides, directory permissions and PHP handler. Only serve the public entry directory. Keep private uploads outside it.

```nginx
# Inside the serving block, alongside the complete inherited header policy
autoindex off;
add_header X-Content-Type-Options nosniff always;
add_header Referrer-Policy strict-origin-when-cross-origin always;
```

On Nginx, child locations defining their own `add_header` directives may stop inheriting parent headers. Inspect the installed version and inheritance settings. Check static files, proxied responses, redirects and errors. Review file handling rules and make sure an upload directory cannot execute scripts.

- **Transport** — Prefer TLS 1.2 and 1.3 where supported. Define one canonical HTTPS redirect. Only trust scheme and client address information from approved proxies that replace incoming forwarding headers. Verify upstream certificate checks and certificate renewal ownership.
- **Browser policy** — Inventory scripts, frames, form destinations and required third-party services. Start CSP changes with a monitored report-only policy if needed. Confirm enforcement afterward. Decide which sites may frame the page. Introduce HSTS gradually after verifying HTTPS. Do not add preload or subdomains without checking their readiness.
- **Limits** — Set finite request size, concurrency and timeout limits for each endpoint. Account for multipart overhead. Align CDN, reverse proxy, PHP or Python worker and application limits. Avoid double charging application quotas for proxy retries.
- **Verify** — In a trusted disposable server image with safe includes and dummy credentials, run `apachectl configtest` or `nginx -t` on the intended configuration. Do not reload a service. Run local integration tests for HTML, static content, API errors, redirects and a permitted upload. Check one effective policy per header, correct content type, no shared caching of user data and consistent safe errors for excessive requests.

## AWS deployment review

Read infrastructure code, approved redacted plans and existing policy tests. Distinguish a template default from a resolved value and from deployed state. Do not generate plans with live providers, fetch state or print stack outputs.

| Layer | Change to consider | Verification evidence |
|---|---|---|
| IAM and CI | Separate build, deployment and runtime roles. Scope permissions to required resources and actions. Restrict OIDC trust to the intended audience, repository and release environment. | Review a sanitized policy diff. Confirm release and preview roles differ. Check expiry and that PR jobs have no deployment permissions. |
| S3 and uploads | Keep private buckets behind all four public access blocks. Use a private origin for CloudFront where appropriate. Restrict signed links by object, operation and lifetime. | Review effective account, bucket and access point policies together. A disabled block alone cannot establish public access. Test link issuance with a stubbed SDK and two tenants. |
| CloudFront and ALB | Enforce viewer HTTPS and protected origin traffic. Separate public and personalized cache behaviors. Restrict origin reachability. | Review the default and every matching path behavior. Use cached-response fixtures for two users. Check forwarding of required cookies and headers. |
| RDS and networks | Prefer private database addressing, allow only application security groups and necessary ports, separate migration users, enable encryption, backups and verified TLS. | Check subnet routes and group rules as well as public addressing. Record a restore drill and migration plan. Some storage changes require replacement. Never apply one as a quick fix. |
| Compute and secrets | Use workload roles, scoped runtime secret injection and separate production, staging and preview settings. Keep private values out of build output, images, user data and logs. | Review task definitions, Lambda settings, Amplify build steps or EC2 metadata policies without opening private values. Test log redaction and dummy credential rotation in isolation. |
| Operations | Set log retention, audit sensitive changes, cap expensive work, monitor errors and assign an incident owner. | Require evidence for alerts and backup recovery. Record missing runtime evidence as pending. |

See [Apache response headers](https://httpd.apache.org/docs/2.4/mod/mod_headers.html), [Nginx headers](https://nginx.org/en/docs/http/ngx_http_headers_module.html), [OWASP HTTP headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html), [S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) and [RDS security](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_BestPractices.Security.html).
