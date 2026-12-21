# Start with what the developer controls

Choose the row that describes the feature. A site can have a static marketing page, a hosted checkout and a custom API. Treat these as three separate responsibilities.

| Website or feature | Where to make the change | First useful check |
|---|---|---|
| Plain HTML, landing page, documentation or static export | Source templates, generated public files, build inputs and host rules | Build with synthetic private values. Verify no marker reaches the output. Confirm the form has a real receiving service before claiming it works. |
| WordPress or another CMS | Theme templates for display, plugin or server handlers for permission checks, host settings for delivery | In a local test installation, confirm an editor may save the intended record and a subscriber cannot. A CSRF nonce alone cannot decide who can edit. |
| Hosted builder, Webflow or a managed form | Custom code, provider settings and connected services | Review the exported template and a redacted provider configuration. Distinguish delivery acceptance from email delivery. No secret belongs in a custom script field. |
| Hosted commerce or custom storefront | Theme or UI, provider checkout, webhook handler and order store | Reconcile one synthetic paid order after a duplicate event. State which policy belongs to the provider. |
| Client-side app in Vue, React, Svelte or Angular | UI for safe display, separate API or managed database policy for access | Test the data policy independently of hidden UI controls. Switch accounts and confirm cached private results disappear. |
| Server-rendered site or full-stack app | Server route, controller, action, template and response cache | Check permissions before returning data. Inspect the response DTO and serialized page data for fields outside the display contract. |
| API in any language, including Go, Java, Ruby and .NET | Request schema, service policy, data layer and worker | Verify list, detail, write and export use the same account boundary. Assert side effects on rejected requests. |
| Serverless function or managed data service | Invocation rules, execution identity, database or storage policy and environment bindings | Use a local emulator or policy test with two synthetic identities. Verify the public client has no administrative access. |
| SaaS dashboard, multi-tenant portal or admin panel | Membership service, object access, queue, audit log and cache | Revoke membership between scheduling and retrieving an export. The former member must not receive the file. |
| AI assistant, retrieval or content generation | Permission filter before retrieval, server-side tool policy, output rendering and spend limits | Stub a model response requesting an unauthorized action. Verify no external call is made and private context remains scoped. |

## When the stack is unfamiliar

Find the project's existing implementation of a comparable operation and how its tests establish identity. Locate the layer that can refuse the operation before it has an effect. State the rule as a test in the project's own language. Prefer its standard API over translating unrelated framework code.

If you only have a snippet, identify the part that can be changed there and the exact guarantee that must be made elsewhere. For an external form, a useful handoff is “The page sends only name, email and message. I need the receiver's validation rules and a redacted test delivery result to confirm the rest.”

If only a URL is available, avoid claims about source, infrastructure or account isolation. Ask for the relevant project files, an exported template or sanitized response evidence. Do not require a whole repository when a single template and a test would answer the question.

For WordPress, see [the distinction between nonces and permissions](https://developer.wordpress.org/apis/security/nonces/).
