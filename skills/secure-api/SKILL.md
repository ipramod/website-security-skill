---
name: secure-api
description: Add or change a REST endpoint, GraphQL resolver, Server Action, database query, customer dashboard, private export or multi-tenant API. Use for server validation, account isolation, SQL parameter binding, API authorization, rate limits and response privacy.
---

# API access and data handling

For an invoice export, check both which invoices a billing member can export and which fields the file contains.

## Check the request, query and response

1. Follow the request from the route to the query. Use the existing authentication middleware to identify the caller. Verify current membership and permissions before reading or changing private data.
2. Define which fields callers can submit and which fields they can see. Validate types, limits, allowed states, nested objects and body size. Assign ownership and protected fields on the server. Return only the fields the client needs.
3. Scope collection, detail, count, mutation and export queries to the same permission rule. Bind values using ORM filters or prepared parameters. Map permitted sort keys to fixed database identifiers. Bound page sizes. Treat totals, cursors and links as public response fields too. Use the project's opaque cursor mechanism if internal IDs must stay private. Reapply authorization on every page.
4. For a write, apply the scope and allowed state to the mutation itself. Check its result. Use a transaction and database constraints for invariants that must survive concurrent calls. Couple retries to the original authorized operation.
5. Keep user-specific responses out of shared caches. Limit expensive work by authenticated account and operation. Use a controlled origin policy for browser clients and CSRF protection for cookie-backed writes. Neither CORS nor a public client identifier proves ownership.
6. For GraphQL, preserve field and object permissions in resolvers, scope loader caches to a request and bound batch size and query cost. For queues, pass identifiers and re-evaluate permission before producing or releasing private output.

## Example acceptance test

Create two workspaces in the local test database. Use the project's usual response for denied requests.

```text
Workspace Amber has two invoices. Workspace Blue has one.
An Amber billing member sees two rows and a total of two.
With one row per page, both pages contain only Amber data and omit internal identifiers.
An Amber viewer without billing access receives no invoice data.
A denied update leaves the invoice and outbound job count unchanged.
Removing billing access before export delivery prevents release of the file.
```

For a public API, replace the membership assumptions with the documented public field set and verify that no private columns or identifiers appear. Confirm legitimate calls still work after a quota window resets.

For a build request, implement the rule and regression test locally. For review, give the affected operation, evidence, a small change for approval and its expected result. Use isolated synthetic data. Never probe external endpoints, use real credentials or paste private response bodies into a report.
